"""F-006 / T-028: trees (ACF049), the basic task fields, tracker_refs (ACF034), `ackit new --by`, `ackit task for-branch`."""
import json

import pytest

from ackit.bundle import Bundle
from ackit.cli import main
from ackit.scaffold import split_frontmatter
from ackit.validate import validate
from conftest import NOW, feature, put

TASK_BODY = "## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nnone known\n"
MODULE_BODY = "## Scope\n\ns\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nl\n\n## Owners\n\no\n"


def task(root, n, **over):
    meta = {"type": "task", "id": f"T-{n:03d}", "title": f"t{n}", "status": "draft", "description": "d"}
    meta.update(over)
    return put(root, f"work/tasks/T-{n:03d}-t.md", meta, TASK_BODY)


def module(root, slug, **over):
    meta = {"type": "module", "id": f"M-{slug}", "title": slug, "path": f"src/{slug}"}
    meta.update(over)
    return put(root, f"modules/{slug}.md", meta, MODULE_BODY)


def found(root, *codes):
    main(["index", "--bundle", str(root), "--write"])
    return [i for i in validate(Bundle.load(root), now=NOW) if not codes or i.code in codes]


def cfg(root, text):
    (root / "ackit.yaml").write_text((root / "ackit.yaml").read_text() + text)


# ---- ACF049
def test_task_without_feature_is_valid(good):
    task(good, 1)
    assert found(good) == []


def test_parent_chain_passes(good):
    task(good, 1)
    task(good, 2, parent="T-001")
    task(good, 3, parent="T-002")
    module(good, "base")
    module(good, "sub", parent="M-base")
    assert found(good) == []


def test_parent_must_exist(good):
    task(good, 1, parent="T-404")
    assert any("does not resolve" in i.message for i in found(good, "ACF049"))


@pytest.mark.parametrize("bad", ["", 7, ["T-001"]])
def test_parent_must_be_a_string_id(good, bad):
    task(good, 1, parent=bad)
    assert found(good, "ACF049")


def test_parent_must_be_the_same_type(good):
    feature(good)
    module(good, "m")
    task(good, 1, parent="F-001")
    task(good, 2, parent="M-m")
    module(good, "n", parent="T-001")
    assert {i.path.split("/")[-1][:5] for i in found(good, "ACF049")} == {"T-001", "T-002", "n.md"}


def test_self_parent_and_loops_fire_once_per_member(good):
    task(good, 1, parent="T-001")
    task(good, 2, parent="T-003")
    task(good, 3, parent="T-002")
    got = found(good, "ACF049")
    assert len(got) == 3 and all("loops" in i.message for i in got)


def test_module_loop_fires(good):
    module(good, "a", parent="M-b")
    module(good, "b", parent="M-a")
    assert len(found(good, "ACF049")) == 2


def test_depth_limit_default_and_configured(good):
    for n in range(1, 7):
        task(good, n, **({"parent": f"T-{n - 1:03d}"} if n > 1 else {}))
    got = found(good, "ACF049")
    assert [i.path for i in got] == ["work/tasks/T-006-t.md"] and "depth 6" in got[0].message
    cfg(good, "trees: {max_depth: 6}\n")
    assert found(good, "ACF049") == []
    cfg(good, "")
    (good / "ackit.yaml").write_text((good / "ackit.yaml").read_text().replace("trees: {max_depth: 6}", "trees: {max_depth: 2}"))
    assert len(found(good, "ACF049")) == 4              # T-003 .. T-006 are deeper than 2


@pytest.mark.parametrize("block", ["trees: 3\n", "trees: {max_depth: 0}\n", "trees: {max_depth: five}\n", "trees: {max_depth: true}\n", "trees: {depth: 3}\n"])
def test_bad_trees_config_is_reported_without_a_traceback(good, block):
    cfg(good, block)
    task(good, 1)
    got = found(good, "ACF049")
    assert len(got) == 1 and got[0].path == "ackit.yaml"


def test_good_trees_config_is_silent(good):
    cfg(good, "trees: {max_depth: 3}\n")
    assert found(good, "ACF049") == []


# ---- fields
def test_new_optional_fields_are_accepted(good):
    feature(good, project="shop", tracker_refs=[{"kind": "jira", "key": "SHOP-1"}])
    task(good, 1, feature="F-001", assignee="alice", project="shop", branch="alice-shop-x", evidence_waiver={"anything": 1},
         tracker_refs=[{"kind": "jira", "key": "SHOP-2", "url": "https://x/SHOP-2"}], external_id="SHOP-2")
    put(good, "work/issues/I-001-i.md", {"type": "issue", "id": "I-001", "title": "i", "status": "draft", "severity": "low", "assignee": "bob", "project": "shop",
                                         "tracker_refs": [{"kind": "k", "key": "v"}], "evidence_waiver": {"x": 1}},
        "## Symptom\n\ns\n\n## Expected\n\ne\n\n## Reproduction\n\nr\n\n## Cause\n\nc\n\n## Fix\n\nf\n")
    assert found(good) == []


@pytest.mark.parametrize("refs", ["SHOP-1", {"kind": "a", "key": "b"}, ["SHOP-1"], [{"kind": "a"}], [{"key": "b"}], [{"kind": "", "key": "b"}], [{"kind": "a", "key": 3}]])
def test_tracker_refs_shape_acf034(good, refs):
    task(good, 1, tracker_refs=refs)
    assert found(good, "ACF034")


def test_tracker_refs_on_feature(good):
    feature(good, tracker_refs=[{"kind": "a"}])
    assert found(good, "ACF034")


@pytest.mark.parametrize("bad", ["", 3, ["x"]])
def test_branch_must_be_a_non_empty_string(good, bad):
    task(good, 1, branch=bad)
    assert found(good, "ACF029")


def test_project_on_a_module_is_checked_like_any_project(good):
    module(good, "m", project="nowhere")
    cfg(good, "projects: {shop: {repositories: [shop-api]}}\n")
    assert found(good, "ACF047")


# ---- ackit new --by
def new(good, typ, *extra):
    assert main(["new", "--bundle", str(good), typ, "A thing", "--no-guide", *extra]) == 0
    return split_frontmatter(next((good / f"work/{typ}s").glob("*.md")).read_text())[0]


@pytest.mark.parametrize("typ,extra", [("task", []), ("issue", ["--set", "severity=low"])])
def test_new_writes_assignee_from_by(good, typ, extra, monkeypatch):
    monkeypatch.delenv("ACKIT_AUTHOR", raising=False)
    assert new(good, typ, "--by", "alice", *extra)["assignee"] == "alice"


def test_new_writes_assignee_from_environment_and_by_wins(good, monkeypatch):
    monkeypatch.setenv("ACKIT_AUTHOR", "env-user")
    assert new(good, "task")["assignee"] == "env-user"
    for p in (good / "work/tasks").glob("*.md"):
        p.unlink()
    assert new(good, "task", "--by", "cli-user")["assignee"] == "cli-user"


def test_new_writes_no_assignee_when_nobody_is_known(good, monkeypatch):
    monkeypatch.delenv("ACKIT_AUTHOR", raising=False)
    assert "assignee" not in new(good, "task")


def test_new_does_not_write_assignee_on_other_types(good, monkeypatch):
    monkeypatch.delenv("ACKIT_AUTHOR", raising=False)
    assert main(["new", "--bundle", str(good), "feature", "F", "--no-guide", "--by", "alice"]) == 0
    meta = split_frontmatter(next((good / "work/features").glob("*.md")).read_text())[0]
    assert "assignee" not in meta


# ---- ackit task for-branch
def test_for_branch(good, capsys):
    task(good, 1, branch="alice-x")
    task(good, 2, branch="alice-x", status="cancelled")
    task(good, 3, branch="bob-y")
    task(good, 4)
    capsys.readouterr()
    assert main(["task", "for-branch", "--bundle", str(good), "alice-x"]) == 0
    out = capsys.readouterr().out
    assert "T-001" in out and "T-002" in out and "T-003" not in out
    assert main(["task", "for-branch", "--bundle", str(good), "bob-y", "--json"]) == 0
    assert [t["id"] for t in json.loads(capsys.readouterr().out)] == ["T-003"]
    assert main(["task", "for-branch", "--bundle", str(good), "nobody"]) == 1
    capsys.readouterr()
    assert main(["task", "for-branch", "--bundle", str(good), "nobody", "--json"]) == 1
    assert json.loads(capsys.readouterr().out) == []
    assert main(["task", "for-branch", "--bundle", "/nonexistent-dir-xyz", "x"]) == 2
