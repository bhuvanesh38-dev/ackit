"""The examples in docs/ADOPTION.md run as written (T-034): the branch-to-task pre-push check and the projects block."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from ackit.bundle import Bundle
from ackit.cli import main
from ackit.validate import validate
from conftest import NOW, put

ADOPTION = (Path(__file__).parent.parent / "docs" / "ADOPTION.md").read_text()
pytestmark = pytest.mark.skipif(shutil.which("git") is None or shutil.which("sh") is None, reason="needs git and sh")


def block(after: str) -> dict:
    section = ADOPTION.split(after, 1)[1]
    return yaml.safe_load(re.search(r"```yaml\n(.*?)```", section, re.S).group(1))


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                   env={"PATH": "/usr/bin:/bin:/usr/local/bin", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "HOME": str(repo)})


def test_branch_to_task_pre_push_check_as_documented(good, tmp_path, monkeypatch):
    repo = good.parent
    git(repo, "init", "-q")
    git(repo, "checkout", "-q", "-b", "alice-x")
    put(good, "work/tasks/T-009-x.md", {"type": "task", "id": "T-009", "title": "x", "status": "draft", "branch": "alice-x"},
        "## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n\n## Known\n\n## Unknown\n\n## Limitations\n")
    cfg = good / "ackit.yaml"
    cfg.write_text(cfg.read_text() + yaml.safe_dump(block("### Branch to task: a pre-push check")))
    assert not [i for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF041"]
    shim = tmp_path / "bin"
    shim.mkdir()
    (shim / "ackit").write_text(f'#!/bin/sh\nexec "{sys.executable}" -m ackit "$@"\n')
    (shim / "ackit").chmod(0o755)
    monkeypatch.setenv("PATH", f"{shim}:/usr/bin:/bin")                  # the `ackit` the hook finds is this checkout's
    args = ["checks", "run", "--bundle", str(good), "--when", "pre-push", "--cwd", str(repo)]
    assert main(args) == 0                                           # branch alice-x names T-009
    git(repo, "checkout", "-q", "-b", "no-task")
    assert main(args) == 1                                           # a branch with no task is refused


def test_projects_block_as_documented(good):
    cfg = good / "ackit.yaml"
    cfg.write_text(cfg.read_text() + yaml.safe_dump(block("### Projects and the status gate")))
    put(good, "work/tasks/T-009-x.md", {"type": "task", "id": "T-009", "title": "x", "status": "draft", "project": "web"},
        "## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n\n## Known\n\n## Unknown\n\n## Limitations\n")
    put(good, "work/tasks/T-010-y.md", {"type": "task", "id": "T-010", "title": "y", "status": "draft", "project": "nope"},
        "## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n\n## Known\n\n## Unknown\n\n## Limitations\n")
    issues = [(i.code, i.path) for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF047"]
    assert issues == [("ACF047", "work/tasks/T-010-y.md")]
