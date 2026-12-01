"""F-006 round 5: gates read the document's resolved status set (category, evidence, transitions), never status names."""
import yaml

from ackit.bundle import Bundle, load_registry
from ackit.cli import main
from ackit.gates import check_gate, handoff_status_ok, start_status_ok
from ackit.scaffold import new_doc
from conftest import put
from test_validate import _task
from test_i004_status_history import hist

CORE = load_registry()["status_sets"]["work"]


def work_set(values, transitions, category, evidence, initial="draft"):
    return {"values": values, "initial": initial, "transitions": transitions, "category": category, "evidence": evidence, "human_verified": []}


QA = work_set(["draft", "ready", "in-progress", "qa", "done", "cancelled"],
              {"draft": ["ready", "cancelled"], "ready": ["in-progress", "draft", "cancelled"], "in-progress": ["qa", "cancelled"],
               "qa": ["done", "in-progress"], "done": [], "cancelled": []},
              {"draft": "open", "ready": "open", "in-progress": "in-progress", "qa": "in-progress", "done": "closed", "cancelled": "closed"},
              {"done": "required", "cancelled": "none"})
HOLD = work_set(["draft", "ready", "in-progress", "on-hold", "in-review", "done", "cancelled"],
                {"draft": ["ready", "cancelled"], "ready": ["in-progress", "draft", "cancelled"], "in-progress": ["in-review", "on-hold", "cancelled"],
                 "on-hold": ["in-progress", "cancelled"], "in-review": ["done", "in-progress"], "done": [], "cancelled": []},
                {"draft": "open", "ready": "open", "in-progress": "in-progress", "on-hold": "in-progress", "in-review": "in-progress", "done": "closed", "cancelled": "closed"},
                {"done": "required", "cancelled": "none"})
TODO = work_set(["draft", "todo", "doing", "in-review", "done", "cancelled"],
                {"draft": ["todo", "cancelled"], "todo": ["doing", "draft", "cancelled"], "doing": ["in-review", "cancelled"], "in-review": ["done", "doing"], "done": [], "cancelled": []},
                {"draft": "open", "todo": "open", "doing": "in-progress", "in-review": "in-progress", "done": "closed", "cancelled": "closed"},
                {"done": "required", "cancelled": "none"})


def cfg(root, **blocks):
    p = root / "ackit.yaml"
    p.write_text(p.read_text() + yaml.safe_dump(blocks))


def project(root, wset, on=None):
    gate = {"enabled": True}
    if on:
        gate["on"] = on
    cfg(root, projects={"shop": {"status_sets": {"work": wset}, "status_gate": gate}})


def proof(root):
    put(root, "evidence/EV-T-001-x.md", {"type": "test-evidence", "title": "e", "item": "T-001", "result": "pass", "status": "final"}, "## Commands\n\nc\n\n## Results\n\nr\n\n## Coverage\n\nc\n")
    put(root, "sessions/a/s.md", {"type": "session", "title": "s", "author": "a"}, "## 2026-11-17 (Tue, W47) - main @ none - T-001 work\n\n**Done:** T-001\n")


def st(root, new):
    return main(["status", "--bundle", str(root), "T-001", new])


def check(root, gate, **kw):
    r = check_gate(Bundle.load(root), gate, "T-001", **kw)
    return {c.name: c for c in r.checks}


# the core set keeps its results ---------------------------------------------------------------------------------------------

def test_core_start_rule():
    ok = lambda s, planner=False: start_status_ok(CORE, s, planner)
    assert ok("ready") and ok("in-progress") and ok("in-review") and ok("blocked")
    assert not ok("draft") and not ok("done") and not ok("cancelled")
    assert ok("draft", True)                                     # the planner may start the set's initial status


def test_core_handoff_rule_blocked_fails():
    on = ["in-review", "done"]
    ok = lambda s: handoff_status_ok(CORE, s, on)
    assert ok("in-progress") and ok("in-review")
    assert not ok("blocked")             # blocked -> in-progress only; in-progress has no direct move into a closed status needing evidence
    assert not ok("ready") and not ok("draft") and not ok("done") and not ok("cancelled")


def test_blocked_item_fails_the_handoff_gate(good):
    _task(good, status="blocked", history=["draft", "ready", "in-progress", "blocked"])
    assert check(good, "handoff")["status"].level == "fail"


# project-defined statuses ------------------------------------------------------------------------------------------------------

def test_renamed_review_status_moves_through_the_gate(good):
    p = _task(good, project="shop", status="in-progress", history=["draft", "ready", "in-progress"])
    project(good, QA, on=["qa", "done"])
    assert st(good, "qa") == 1                                   # no evidence yet: refused
    proof(good)
    assert st(good, "qa") == 0 and hist(p)[-1]["status"] == "qa"
    assert check(good, "handoff")["status"].level == "pass"      # qa is in-progress and moves to done, which needs evidence
    assert st(good, "done") == 0 and hist(p)[-1]["status"] == "done"


def test_hand_off_rule_on_the_renamed_set():
    assert handoff_status_ok(QA, "qa", ["qa", "done"]) and handoff_status_ok(QA, "in-progress", ["qa", "done"])
    assert not handoff_status_ok(QA, "ready", ["qa", "done"])


def test_on_hold_cannot_hand_off(good):
    _task(good, project="shop", status="on-hold", history=["draft", "ready", "in-progress", "on-hold"])
    project(good, HOLD)
    assert check(good, "handoff")["status"].level == "fail"
    assert not handoff_status_ok(HOLD, "on-hold", ["in-review", "done"]) and handoff_status_ok(HOLD, "in-review", ["in-review", "done"])


def test_renamed_ready_passes_the_start_gate(good):
    _task(good, project="shop", status="todo", history=["draft", "todo"])
    project(good, TODO)
    assert check(good, "start")["status"].level == "pass"
    assert start_status_ok(TODO, "doing") and not start_status_ok(TODO, "draft") and not start_status_ok(TODO, "done")


def test_start_gate_fails_for_a_draft_item_and_message_names_the_allowed_statuses(good):
    _task(good, project="shop", status="draft")
    project(good, TODO)
    c = check(good, "start")["status"]
    assert c.level == "fail" and "todo" in c.detail and "doing" in c.detail


def test_dependency_done_needs_a_closed_status_with_required_evidence(good):
    put(good, "work/tasks/T-002-d.md", {"type": "task", "id": "T-002", "title": "d", "status": "cancelled", "feature": "F-001", "description": "d",
                                        "history": ["draft", "cancelled"]}, "## Goal\n\ng\n")
    _task(good, status="ready", history=["draft", "ready"], depends_on=["T-002"])
    assert check(good, "start")["dependencies-done"].level == "fail"      # cancelled is closed with evidence none
    p = good / "work/tasks/T-002-d.md"
    meta = yaml.safe_load(p.read_text().split("---")[1])
    meta.update(status="done", history=["draft", "ready", "in-progress", "in-review", "done"])
    p.write_text("---\n" + yaml.safe_dump(meta) + "---\n\n## Goal\n\ng\n")
    assert check(good, "start")["dependencies-done"].level == "pass"


def test_dependency_done_reads_the_dependency_own_set(good):
    cfg(good, projects={"shop": {"status_sets": {"work": QA}}})
    put(good, "work/tasks/T-002-d.md", {"type": "task", "id": "T-002", "title": "d", "project": "shop", "status": "done", "feature": "F-001", "description": "d",
                                        "history": ["draft", "ready", "in-progress", "qa", "done"]}, "## Goal\n\ng\n")
    _task(good, status="ready", history=["draft", "ready"], depends_on=["T-002"])
    assert check(good, "start")["dependencies-done"].level == "pass"


# minors ------------------------------------------------------------------------------------------------------------------------

def test_handoff_scoped_validation_failure_prints_the_message(good):
    _task(good, status="in-progress", history=["draft", "ready", "in-progress"], points=9)         # 9 is not in the scale: ACF031
    d = check(good, "handoff")["scoped-validation"]
    assert d.level == "fail" and "ACF031" in d.detail and "scale" in d.detail


def test_status_into_closed_prints_validation_errors_and_keeps_the_move(good, capsys):
    p = _task(good, status="in-review", history=["draft", "ready", "in-progress", "in-review"])          # gate off, no evidence
    assert st(good, "done") == 0 and hist(p)[-1]["status"] == "done"
    err = capsys.readouterr().err
    assert "validation reports" in err and "ACF054" in err


def test_status_into_a_non_closed_status_prints_no_validation_block(good, capsys):
    _task(good, status="ready", history=["draft", "ready"])
    assert st(good, "in-progress") == 0
    assert "validation reports" not in capsys.readouterr().err


def test_new_module_defaults_its_id_and_refuses_a_bad_one(good, capsys):
    assert main(["new", "module", "Core Engine", "--bundle", str(good), "--set", "path=src"]) == 0
    assert Bundle.load(good).by_id("M-core-engine") is not None
    for bad in ("M-../../q", "core", "M-Bad"):
        assert main(["new", "module", "Other", "--bundle", str(good), "--set", "path=src", "--set", f"id={bad}"]) == 2
    assert "module id must match" in capsys.readouterr().err


def test_acf016_checks_a_module_own_id(good):
    from ackit.validate import validate
    put(good, "modules/x.md", {"type": "module", "id": "M-Bad_Id", "title": "x", "status": "draft", "path": "src"},
        "## Scope\n\ns\n\n## Known\n\n## Unknown\n\n## Limitations\n\n## Owners\n\no\n")
    assert [i for i in validate(Bundle.load(good)) if i.code == "ACF016" and "M-Bad_Id" in i.message]


def test_new_session_writes_the_author_from_by_or_env(good, monkeypatch):
    monkeypatch.delenv("ACKIT_AUTHOR", raising=False)
    assert main(["new", "session", "s1", "--bundle", str(good), "--by", "bob", "--slug", "a"]) == 0
    assert "author: bob" in next((good / "sessions").rglob("a.md")).read_text()
    monkeypatch.setenv("ACKIT_AUTHOR", "carol")
    assert main(["new", "session", "s2", "--bundle", str(good), "--slug", "b"]) == 0
    assert "author: carol" in next((good / "sessions").rglob("b.md")).read_text()


def test_module_show_marks_an_empty_limitations_section(good, capsys):
    put(good, "modules/m.md", {"type": "module", "id": "M-m", "title": "m", "status": "draft", "path": "src"},
        "## Scope\n\ns\n\n## Known\n\n## Unknown\n\n## Limitations\n\n## Owners\n\no\n")
    assert main(["module", "show", "M-m", "--bundle", str(good)]) == 0
    assert "limitations: (empty)" in capsys.readouterr().out
