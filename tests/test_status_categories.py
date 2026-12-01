"""F-006 / T-025: category and evidence maps, the projects block, the one status-set resolver, ACF046 and ACF047."""
import yaml

from ackit.bundle import Bundle
from ackit.cli import main
from ackit.statuses import category_of, evidence_of, gate_for, set_for
from ackit.validate import validate
from conftest import NOW, feature, put
from test_validate import _task

WORK = {"values": ["draft", "ready", "in-progress", "on-hold", "in-review", "done", "cancelled"], "initial": "draft",
        "transitions": {"draft": ["ready", "cancelled"], "ready": ["in-progress", "draft", "cancelled"],
                        "in-progress": ["in-review", "on-hold", "cancelled"], "on-hold": ["in-progress", "cancelled"],
                        "in-review": ["done", "in-progress"], "done": [], "cancelled": []},
        "category": {"draft": "open", "ready": "open", "in-progress": "in-progress", "on-hold": "in-progress",
                     "in-review": "in-progress", "done": "closed", "cancelled": "closed"},
        "evidence": {"done": "required", "cancelled": "none"}, "human_verified": []}


def cfg(root, **blocks):
    p = root / "ackit.yaml"
    p.write_text(p.read_text() + yaml.safe_dump(blocks))


def found(root, *codes):
    return [i for i in validate(Bundle.load(root), now=NOW) if i.code in codes]


def doc_of(root, ref):
    return Bundle.load(root).resolve(ref)


def test_core_work_set_maps_every_status(good):
    sset = Bundle.load(good).registry["status_sets"]["work"]
    assert {s: category_of(sset, s) for s in sset["values"]} == {
        "draft": "open", "ready": "open", "in-progress": "in-progress", "in-review": "in-progress", "blocked": "in-progress",
        "done": "closed", "cancelled": "closed"}
    assert evidence_of(sset, "done") == "required" and evidence_of(sset, "cancelled") == "none" and evidence_of(sset, "draft") is None
    assert found(good, "ACF046", "ACF047") == []


def test_valid_replacement_with_categories_passes(good):
    cfg(good, status_sets={"work": WORK})
    assert found(good, "ACF046") == []


def test_acf046_fires_for_each_kind_of_gap(good):
    def run(**over):
        sset = {**WORK, **over}
        (good / "ackit.yaml").write_text("project: x\npack: python\nsize: small\nstatus_sets:\n  work: " + yaml.safe_dump(sset, default_flow_style=True))
        return [i.message for i in found(good, "ACF046")]
    assert run() == []
    assert any("no `category` map" in m for m in run(category=None))
    assert any("does not map ['on-hold']" in m for m in run(category={k: v for k, v in WORK["category"].items() if k != "on-hold"}))
    assert any("'mystery', which is not a status" in m for m in run(category={**WORK["category"], "mystery": "open"}))
    assert any("'wip'" in m or "wip" in m for m in run(category={**WORK["category"], "draft": "wip"}))
    assert any("no `evidence` map" in m for m in run(evidence=None))
    assert any("does not cover the closed statuses ['cancelled']" in m for m in run(evidence={"done": "required"}))
    assert any("must be one of required, none" in m for m in run(evidence={"done": "maybe", "cancelled": "none"}))
    assert any("not a closed status" in m for m in run(evidence={"done": "required", "cancelled": "none", "draft": "none"}))


def test_old_style_replacement_without_categories_fires(good):
    old = {k: v for k, v in WORK.items() if k not in ("category", "evidence")}
    cfg(good, status_sets={"work": old})
    assert [i.code for i in found(good, "ACF046")] == ["ACF046"]


def test_project_set_is_checked_and_replaces_the_set_for_its_documents(good):
    _task(good, project="shop")
    cfg(good, projects={"shop": {"repositories": ["shop-api"], "status_sets": {"work": WORK}}})
    assert found(good, "ACF046", "ACF047") == []
    shop, other = doc_of(good, "T-001"), None
    b = Bundle.load(good)
    assert "on-hold" in set_for(shop, b.config, b.registry)["values"]
    other = type("D", (), {"type": "task", "meta": {}})()
    assert "on-hold" not in set_for(other, b.config, b.registry)["values"]            # no project: the bundle's set
    bad = {k: v for k, v in WORK.items() if k != "category"}
    (good / "ackit.yaml").write_text("project: x\npack: python\nsize: small\n" + yaml.safe_dump({"projects": {"shop": {"status_sets": {"work": bad}}}}))
    assert any("projects.shop.status_sets.work" in i.message for i in found(good, "ACF046"))


def test_project_status_set_governs_validation_and_status_moves(good):
    _task(good, project="shop", status="ready", history=["draft", "ready"])
    cfg(good, projects={"shop": {"status_sets": {"work": WORK}}})
    assert main(["status", "--bundle", str(good), "T-001", "in-progress"]) == 0
    assert main(["status", "--bundle", str(good), "T-001", "on-hold"]) == 0           # legal only in the project's set
    assert not found(good, "ACF006", "ACF007")


def test_the_same_move_is_refused_without_the_project(good):
    _task(good, status="in-progress", history=["draft", "ready", "in-progress"])
    assert main(["status", "--bundle", str(good), "T-001", "on-hold"]) == 1


def test_acf047_unknown_project_with_projects_block(good):
    _task(good, project="nowhere")
    cfg(good, projects={"shop": {"repositories": ["shop-api"]}})
    f = found(good, "ACF047")
    assert [i.path for i in f] == ["work/tasks/T-001-t.md"] and "known: shop" in f[0].message


def test_acf047_known_project_passes_and_free_text_without_config(good):
    _task(good, project="whatever")
    assert found(good, "ACF047") == []                                                 # no projects block, no registry: free text
    cfg(good, projects={"whatever": {}})
    assert found(good, "ACF047") == []


def test_acf047_uses_registry_repository_ids_without_a_projects_block(good):
    _task(good, project="ui")
    cfg(good, environment_registry={"repos": ["app", "ui"], "environments": []})
    assert found(good, "ACF047") == []
    _task(good, project="other")
    assert len(found(good, "ACF047")) == 1


def test_acf047_project_must_be_a_string(good):
    _task(good, project=7)
    assert [i.code for i in found(good, "ACF047")] == ["ACF047"]


def test_acf047_unusable_blocks_are_reported_without_a_traceback(good):
    for block in ({"projects": ["a"]}, {"projects": {"a": "x"}}, {"projects": {"a": {"repositories": "r"}}},
                  {"projects": {"a": {"status_sets": []}}}, {"status_gate": "on"}, {"status_gate": {"enabled": "yes"}},
                  {"projects": {"a": {"status_gate": {"on": []}}}}):
        (good / "ackit.yaml").write_text("project: x\npack: python\nsize: small\n" + yaml.safe_dump(block))
        assert [i.code for i in found(good, "ACF046", "ACF047")] == ["ACF047"], block


def test_gate_for_project_wins_key_by_key(good):
    _task(good, project="shop")
    cfg(good, status_gate={"enabled": True, "on": ["done"]}, projects={"shop": {"status_gate": {"on": ["in-review"]}}})
    b = Bundle.load(good)
    assert gate_for(doc_of(good, "T-001"), b.config) == {"enabled": True, "on": ["in-review"]}
    assert gate_for(type("D", (), {"type": "task", "meta": {}})(), b.config) == {"enabled": True, "on": ["done"]}
    assert gate_for(type("D", (), {"type": "task", "meta": {}})(), {}) == {"enabled": False, "on": ["in-review", "done"]}
