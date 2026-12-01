"""tools/history-from-git.py against a throwaway git repository with explicit commit dates."""
import importlib.util
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from ackit.cli import main
from conftest import put

TOOL = Path(__file__).parent.parent / "tools" / "history-from-git.py"
pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")


def load_tool():
    spec = importlib.util.spec_from_file_location("history_from_git", TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def git(repo, *args, when=None):
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
    if when:
        env.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    env.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=env)


def task(root, status, hist, name="work/tasks/T-001-a.md"):
    put(root, name, {"type": "task", "id": "T-001", "title": "a", "status": status, "feature": "F-001", "description": "d", "history": hist}, "## Goal\n\ng\n")


def commit(repo, when, msg):
    git(repo, "add", "-A", when=when)
    git(repo, "commit", "-q", "-m", msg, when=when)


def make_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    root = repo / "ctx"
    task(root, "draft", ["draft"])
    commit(repo, "2026-11-01T08:00:00+00:00", "one")
    task(root, "ready", ["draft", "ready"])
    commit(repo, "2026-11-03T09:30:00+02:00", "two")
    git(repo, "mv", "ctx/work/tasks/T-001-a.md", "ctx/work/tasks/T-001-renamed.md", when="2026-11-04T08:00:00+00:00")
    commit(repo, "2026-11-04T08:00:00+00:00", "rename")
    task(root, "in-progress", ["draft", "ready", "in-progress"], name="work/tasks/T-001-renamed.md")
    commit(repo, "2026-11-06T10:00:00+00:00", "three")
    return repo, root


def test_dates_each_status_at_its_first_commit_through_a_rename(tmp_path):
    repo, root = make_repo(tmp_path)
    out = load_tool().run(root)
    assert list(out) == ["work/tasks/T-001-renamed.md"]
    e = out["work/tasks/T-001-renamed.md"]
    assert [x["status"] for x in e] == ["draft", "ready", "in-progress"]
    assert [x["at"] for x in e] == ["2026-11-01T08:00:00Z", "2026-11-03T07:30:00Z", "2026-11-06T10:00:00Z"]        # committer date, as UTC
    assert all(x["by"] == "process:git-history" and x["note"].startswith("dated from commit ") for x in e)
    sha = subprocess.run(["git", "-C", str(repo), "log", "--format=%h", "-1"], capture_output=True, text=True).stdout.strip()
    assert e[2]["note"] == f"dated from commit {sha}"


def test_status_git_never_showed_is_left_out_and_untracked_files_are_skipped(tmp_path):
    repo, root = make_repo(tmp_path)
    task(root, "done", ["draft", "ready", "in-progress", "in-review", "done"], name="work/tasks/T-001-renamed.md")     # not committed
    put(root, "work/tasks/T-002-new.md", {"type": "task", "id": "T-002", "title": "n", "status": "draft", "history": ["draft"]}, "## Goal\n\ng\n")
    out = load_tool().run(root)
    assert [x["status"] for x in out["work/tasks/T-001-renamed.md"]] == ["draft", "ready", "in-progress"]
    assert "work/tasks/T-002-new.md" not in out


def test_tool_output_feeds_migrate_and_the_tool_changes_nothing(tmp_path, capsys):
    repo, root = make_repo(tmp_path)
    (root / "index.md").write_text('---\nacf_version: "1.4"\n---\n# I\n')
    (root / "ackit.yaml").write_text("project: x\n")
    before = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True).stdout
    out_file = tmp_path / "dates.json"
    assert load_tool().main(["--bundle", str(root), "--out", str(out_file)]) == 0
    assert subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True).stdout == before
    assert "work/tasks/T-001-renamed.md" in json.loads(out_file.read_text())
    assert main(["migrate", "--bundle", str(root), "--history-dates", str(out_file)]) in (0, 1)
    assert "dated from the history-dates file" in capsys.readouterr().out


def test_missing_bundle_is_exit_2(tmp_path):
    assert load_tool().main(["--bundle", str(tmp_path / "nope")]) == 2


def test_non_ascii_file_names_are_dated(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    root = repo / "ctx"
    name = "work/tasks/T-001-caf\u00e9 \u00fc.md"
    task(root, "draft", ["draft"], name=name)
    commit(repo, "2026-11-01T08:00:00+00:00", "one")
    task(root, "ready", ["draft", "ready"], name=name)
    commit(repo, "2026-11-02T08:00:00+00:00", "two")
    out = load_tool().run(root)
    assert [x["status"] for x in out[name]] == ["draft", "ready"]
    assert [x["at"] for x in out[name]] == ["2026-11-01T08:00:00Z", "2026-11-02T08:00:00Z"]


def test_a_copy_of_another_file_is_not_followed(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "diff.renames", "copies")
    root = repo / "ctx"
    task(root, "done", ["draft", "done"], name="work/tasks/T-001-a.md")
    commit(repo, "2026-11-01T08:00:00+00:00", "first file")
    shutil.copy(root / "work/tasks/T-001-a.md", root / "work/tasks/T-002-b.md")        # an identical file: git reports a copy
    commit(repo, "2026-11-10T08:00:00+00:00", "copy")
    git(repo, "mv", "ctx/work/tasks/T-002-b.md", "ctx/work/tasks/T-002-c.md", when="2026-11-12T08:00:00+00:00")
    commit(repo, "2026-11-12T08:00:00+00:00", "rename")
    out = load_tool().run(root)
    assert all(x["at"] == "2026-11-10T08:00:00Z" for x in out["work/tasks/T-002-c.md"])        # the copy commit, not the first file's day
    assert out["work/tasks/T-001-a.md"][0]["at"] == "2026-11-01T08:00:00Z"
