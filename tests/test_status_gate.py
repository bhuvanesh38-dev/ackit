"""F-006 / T-026: the status gate runs before a move in `ackit status` and `ackit verify --status`; verify checks the transitions."""
import yaml

from ackit.bundle import Bundle
from ackit.cli import main
from ackit.scaffold import verify_doc
from conftest import put
from test_validate import _task
from test_i004_status_history import hist

IN_PROGRESS = dict(status="in-progress", history=["draft", "ready", "in-progress"])


def cfg(root, **blocks):
    p = root / "ackit.yaml"
    p.write_text(p.read_text() + yaml.safe_dump(blocks))


def status(root, new, *extra):
    return main(["status", "--bundle", str(root), "T-001", new, *extra])


def test_gate_off_by_default_moves_freely(good):
    _task(good, **IN_PROGRESS)
    assert status(good, "in-review") == 0


def test_enabled_gate_refuses_the_move_and_leaves_the_file_alone(good, capsys):
    p = _task(good, **IN_PROGRESS)
    cfg(good, status_gate={"enabled": True})
    before = p.read_text()
    assert status(good, "in-review") == 1
    out = capsys.readouterr()
    assert "FAIL test-evidence" in out.out and "gate handoff for T-001: FAIL" in out.out and "status gate refused" in out.err
    assert p.read_text() == before


def test_enabled_gate_lets_a_passing_item_move(good):
    p = _task(good, **IN_PROGRESS)
    put(good, "evidence/EV-T-001-x.md", {"type": "test-evidence", "title": "e", "item": "T-001", "result": "pass", "status": "final"}, "## Commands\n\nc\n\n## Results\n\nr\n\n## Coverage\n\nc\n")
    put(good, "sessions/a/s.md", {"type": "session", "title": "s", "author": "a"}, "## 2026-11-17 (Tue, W47) - main @ none - T-001 work\n\n**Done:** T-001\n")
    cfg(good, status_gate={"enabled": True})
    assert status(good, "in-review") == 0 and hist(p)[-1]["status"] == "in-review"


def test_gate_only_runs_for_statuses_in_on(good):
    _task(good)
    cfg(good, status_gate={"enabled": True, "on": ["done"]})
    assert status(good, "ready") == 0


def test_project_gate_wins_over_the_bundle_gate(good):
    _task(good, project="shop", **IN_PROGRESS)
    cfg(good, status_gate={"enabled": True}, projects={"shop": {"status_gate": {"enabled": False}}})
    assert status(good, "in-review") == 0
    q = _task(good, project="shop", **IN_PROGRESS)
    cfg2 = yaml.safe_load((good / "ackit.yaml").read_text())
    cfg2["projects"]["shop"]["status_gate"] = {"enabled": True}
    cfg2["status_gate"] = {"enabled": False}
    (good / "ackit.yaml").write_text(yaml.safe_dump(cfg2))
    before = q.read_text()
    assert status(good, "in-review") == 1 and q.read_text() == before


def test_gate_does_not_apply_to_documents_that_are_not_work_items(good):
    cfg(good, status_gate={"enabled": True, "on": ["accepted"]})
    p = put(good, "decisions/ADR-0099-x.md", {"type": "decision", "id": "ADR-0099", "title": "x", "status": "proposed", "history": ["proposed"]})
    assert main(["status", "--bundle", str(good), "ADR-0099", "accepted"]) == 0 and hist(p)[-1]["status"] == "accepted"


def test_verify_status_checks_the_transition_table(good, capsys):
    p = put(good, "decisions/ADR-0099-x.md", {"type": "decision", "id": "ADR-0099", "title": "x", "status": "proposed", "history": ["proposed"]})
    before = p.read_text()
    assert main(["verify", str(p), "--by", "human:o", "--status", "superseded", "--bundle", str(good)]) == 1       # proposed -> superseded is not legal
    assert "illegal transition proposed -> superseded" in capsys.readouterr().err and p.read_text() == before
    assert main(["verify", str(p), "--by", "human:o", "--status", "bogus", "--bundle", str(good)]) == 1
    assert p.read_text() == before
    assert main(["verify", str(p), "--by", "human:o", "--status", "accepted"]) == 0                                # bundle found above the file
    assert hist(p)[-1]["status"] == "accepted"
    assert main(["verify", str(p), "--by", "human:o", "--status", "accepted"]) == 0                                # same status: signature only


def test_verify_status_runs_the_gate_and_refuses(good, capsys):
    p = _task(good, **IN_PROGRESS)
    cfg(good, status_gate={"enabled": True})
    before = p.read_text()
    assert main(["verify", str(p), "--by", "human:o", "--status", "in-review", "--bundle", str(good)]) == 1
    assert "gate handoff for T-001: FAIL" in capsys.readouterr().out and p.read_text() == before


def test_verify_status_without_a_bundle_checks_the_core_registry(tmp_path, capsys):
    f = tmp_path / "a.md"
    f.write_text("---\ntype: decision\n---\nx")
    assert main(["verify", str(f), "--by", "human:o", "--status", "accepted"]) == 0          # proposed -> accepted is legal
    g = tmp_path / "b.md"
    g.write_text("---\ntype: task\nstatus: draft\n---\nx")
    assert main(["verify", str(g), "--by", "agent:x", "--status", "done"]) == 1              # draft -> done is not
    assert "illegal transition draft -> done" in capsys.readouterr().err


def test_verify_doc_without_a_bundle_is_unchanged(good):
    p = put(good, "decisions/ADR-0099-x.md", {"type": "decision", "id": "ADR-0099", "title": "x", "status": "proposed", "history": ["proposed"]})
    verify_doc(p, "human:o", "accepted")
    assert hist(p)[-1]["status"] == "accepted"


def test_skip_small_lets_a_small_task_move_without_the_gate(good):
    p = _task(good, points=1, **IN_PROGRESS)
    cfg(good, status_gate={"enabled": True, "skip_small": True})
    assert status(good, "in-review") == 0 and hist(p)[-1]["status"] == "in-review"


def test_skip_small_still_gates_a_bigger_task_and_is_off_by_default(good):
    _task(good, points=5, signoff={"by": "human:x", "at": "2026-11-01T00:00:00Z"}, **IN_PROGRESS)
    cfg(good, status_gate={"enabled": True, "skip_small": True})
    assert status(good, "in-review") == 1
    _task(good, points=1, **IN_PROGRESS)
    cfg(good, status_gate={"enabled": True, "skip_small": False})
    assert status(good, "in-review") == 1


def test_skip_small_must_be_a_boolean(good):
    from ackit.statuses import gate_problems
    assert gate_problems({"skip_small": "yes"}, "status_gate")
