"""Fixes after the review of T-024..T-026: verify refuses what `status` refuses, unusable status sets and gates, ACF046/ACF047 coverage, bundle discovery."""
import yaml
import pytest

from ackit.bundle import Bundle
from ackit.cli import _bundle_of, main
from ackit.statuses import GateConfigError, gate_for, known_projects, set_for
from ackit.validate import validate
from conftest import NOW, put
from test_validate import _task


def cfg(root, **blocks):
    p = root / "ackit.yaml"
    p.write_text(p.read_text() + yaml.safe_dump(blocks))


def found(root, *codes):
    return [i for i in validate(Bundle.load(root), now=NOW) if not codes or i.code in codes]


# 1. verify --status
def test_verify_refuses_draft_to_done_inside_a_bundle(good, capsys):
    p = _task(good)
    before = p.read_text()
    assert main(["verify", str(p), "--by", "agent:x", "--status", "done", "--bundle", str(good)]) == 1
    assert "illegal transition draft -> done" in capsys.readouterr().err and p.read_text() == before


def test_verify_refuses_an_unknown_type_in_and_out_of_a_bundle(good, tmp_path, capsys):
    p = put(good, "x/a.md", {"type": "mystery", "title": "a", "status": "draft"})
    assert main(["verify", str(p), "--by", "human:o", "--status", "stable", "--bundle", str(good)]) == 1
    assert "no known type" in capsys.readouterr().err
    f = tmp_path / "loose.md"
    f.write_text("---\ntype: mystery\n---\nx")
    assert main(["verify", str(f), "--by", "human:o", "--status", "stable"]) == 1
    assert "---\ntype: mystery" in f.read_text() and "verified" not in f.read_text()


def test_verify_refuses_an_unparsable_file(good, tmp_path, capsys):
    f = tmp_path / "broken.md"
    f.write_text("no frontmatter at all")
    assert main(["verify", str(f), "--by", "human:o", "--status", "stable"]) == 1


def test_verify_outside_a_bundle_checks_transitions_but_runs_no_gate(tmp_path):
    f = tmp_path / "t.md"
    f.write_text("---\ntype: task\nstatus: in-progress\nhistory: [draft, ready, in-progress]\n---\nx")
    assert main(["verify", str(f), "--by", "agent:x", "--status", "in-review"]) == 0
    g = tmp_path / "u.md"
    g.write_text("---\ntype: task\nstatus: draft\n---\nx")
    assert main(["verify", str(g), "--by", "agent:x", "--status", "done"]) == 1


# 2. unusable project sets
@pytest.mark.parametrize("block", [{}, {"values": []}, {"values": ["draft"]}, {"values": ["draft"], "initial": "draft"}, {"values": ["a"], "initial": "zz", "transitions": {}}])
def test_unusable_project_set_falls_back_and_validate_reports_it(good, block):
    _task(good, project="shop")
    cfg(good, projects={"shop": {"repositories": ["shop-api"], "status_sets": {"work": block}}})
    b = Bundle.load(good)
    doc = b.resolve("T-001")
    assert set_for(doc, b.config, b.registry)["values"][0] == "draft" and "ready" in set_for(doc, b.config, b.registry)["values"]
    got = found(good, "ACF046")
    assert got and all("shop" in i.message for i in got)
    assert main(["validate", str(good)]) == 1


def test_unusable_project_set_outside_the_work_sets_is_acf047(good):
    _task(good, project="shop")
    cfg(good, projects={"shop": {"status_sets": {"doc": {}}}})
    assert [i for i in found(good, "ACF047") if "status_sets.doc" in i.message]


def test_unusable_bundle_work_set_does_not_crash(good):
    _task(good)
    cfg(good, status_sets={"work": {}})
    assert found(good, "ACF046")


# 3. gate with a bad `on`
def test_enabled_gate_with_a_bad_on_refuses_the_move_with_exit_2(good, capsys):
    p = _task(good, status="in-progress", history=["draft", "ready", "in-progress"])
    cfg(good, status_gate={"enabled": True, "on": "done"})
    before = p.read_text()
    assert main(["status", "--bundle", str(good), "T-001", "in-review"]) == 2
    assert "configured wrongly" in capsys.readouterr().err and p.read_text() == before
    assert main(["verify", str(p), "--by", "agent:x", "--status", "in-review", "--bundle", str(good)]) == 2
    assert found(good, "ACF047")


def test_gate_config_error_only_for_an_enabled_or_unsure_gate(good):
    _task(good)
    b = Bundle.load(good)
    doc = b.resolve("T-001")
    assert gate_for(doc, {"status_gate": {"enabled": False, "on": "done"}})["enabled"] is False        # explicitly off stays off
    with pytest.raises(GateConfigError):
        gate_for(doc, {"status_gate": {"enabled": "yes"}})
    with pytest.raises(GateConfigError):
        gate_for(doc, {"status_gate": {"enabled": True, "bogus": 1}})
    with pytest.raises(GateConfigError):
        gate_for(doc, {"status_gate": 7})


# 4. non-mapping project
def test_a_non_mapping_project_is_not_known(good):
    assert known_projects({"projects": {"shop": {}, "bad": "x"}}, None) == {"shop"}
    _task(good, project="bad")
    cfg(good, projects={"shop": {}, "bad": "x"})
    msgs = [i.message for i in found(good, "ACF047")]
    assert any("projects.bad" in m for m in msgs) and any("not a known project" in m for m in msgs)


# 5. status_gate.on names a status the set lacks
def test_gate_on_must_name_statuses_of_the_work_set(good):
    cfg(good, status_gate={"enabled": False, "on": ["in-review", "shipped"]}, projects={"shop": {"status_gate": {"on": ["nope"]}}})
    msgs = [i.message for i in found(good, "ACF047")]
    assert any("status_gate.on" in m and "'shipped'" in m for m in msgs) and any("projects.shop.status_gate.on" in m and "'nope'" in m for m in msgs)


def test_gate_on_may_name_a_status_a_project_set_adds(good):
    work = dict(Bundle.load(good).registry["status_sets"]["work"])
    work.update(values=work["values"] + ["on-hold"], category={**work["category"], "on-hold": "in-progress"},
                transitions={**work["transitions"], "on-hold": ["in-progress"]})
    cfg(good, projects={"shop": {"status_sets": {"work": work}, "status_gate": {"on": ["on-hold"]}}})
    assert found(good, "ACF046", "ACF047") == []


# 6. every set used by a work type
def test_acf046_checks_every_set_a_work_type_uses(good):
    cfg(good, status_sets={"kanban": {"values": ["todo", "done"], "initial": "todo", "transitions": {"todo": ["done"], "done": []}, "human_verified": []}},
        types={"task": {"status_set": "kanban"}})
    assert [i for i in found(good, "ACF046") if "status_sets.kanban" in i.message]


def test_acf046_checks_a_bundle_type_on_the_work_set_and_passes_a_valid_one(good):
    assert found(good, "ACF046") == []
    cfg(good, types={"chore": {"dir": "work/chores", "purpose": "p", "status_set": "work", "required": ["title"]}})
    assert found(good, "ACF046") == []


# 8. bundle discovery
def test_bundle_of_prefers_ackit_yaml_over_a_nested_index(good):
    (good / "sub").mkdir()
    (good / "sub/index.md").write_text("# nested\n")
    doc = good / "sub/a.md"
    doc.write_text("x")
    assert _bundle_of(doc, None) == good.resolve()


def test_bundle_of_uses_the_root_index_with_acf_version_when_no_config(tmp_path):
    root = tmp_path / "b"
    (root / "deep/er").mkdir(parents=True)
    (root / "index.md").write_text('---\nacf_version: "1.4"\n---\n# I\n')
    (root / "deep/index.md").write_text("# nested, no version\n")
    doc = root / "deep/er/a.md"
    doc.write_text("x")
    assert _bundle_of(doc, None) == root.resolve()
    assert _bundle_of(tmp_path / "nowhere.md", None) is None
