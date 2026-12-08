"""ADR-0037: `ackit close-out F-xxx` - a done feature's working documents are folded into one journal entry and removed, with every refusal in code."""
import datetime as dt

import pytest

from ackit import closeout
from ackit.bundle import Bundle
from ackit.cli import main
from ackit.validate import validate
from conftest import NOW, feature, put
from test_knowledge_close import DONE, ENTRY, MOD_BODY, body, evidence, module, task

DAY = dt.datetime(2026, 12, 8, 9, 0, tzinfo=dt.timezone.utc)
FEATURE_DONE = {"status": "done", "history": ["draft", "ready", "in-progress", "in-review", "done"], "evidence_waiver": {"reason": "r", "by": "human:x", "at": "2026-11-01T00:00:00Z"}}


def journal(root, text="## 2026-11-01 - note: first\n\nx\n"):
    return put(root, "journals/project.md", {"type": "journal", "title": "Journal"}, text)


def capture(root, tid="T-001"):
    put(root, "modules/m1/changes.md", {"type": "module-part", "title": "c", "module": "M-m1", "part": "changes"}, ENTRY.format(t=tid))


def finished(root):
    """F-001 done, one closed task under it that names module m1 (with its changes entry), and passing evidence."""
    feature(root, **FEATURE_DONE)
    module(root)
    evidence(root)
    task(root, modules=["M-m1"], feature="F-001", **DONE)
    capture(root)
    journal(root)
    main(["index", "--bundle", str(root), "--write"])


def plan(root, **kw):
    return closeout.plan(Bundle.load(root), "F-001", now=DAY, **kw)


def test_a_finished_feature_plans_clean(good):
    finished(good)
    pl = plan(good)
    assert pl.ok, pl.refusals
    assert {d.id or d.rel for d in pl.remove} >= {"F-001", "T-001"}
    assert any(d.type == "test-evidence" for d in pl.remove)
    assert pl.entry.startswith("## 2026-12-08 - note: F-001 closed out")


def test_dry_run_changes_nothing(good, capsys):
    finished(good)
    assert main(["close-out", "F-001", "--bundle", str(good)]) == 0
    assert (good / "work/tasks/T-001-t.md").exists()
    assert "dry run" in capsys.readouterr().out


def test_apply_writes_one_entry_and_removes_the_documents(good):
    finished(good)
    assert main(["close-out", "F-001", "--bundle", str(good), "--apply"]) == 0
    assert not (good / "work/tasks/T-001-t.md").exists()
    assert not list(good.glob("work/features/F-001*"))
    assert not list(good.glob("evidence/EV-T-001*"))
    text = (good / "journals/project.md").read_text()
    assert text.index("F-001 closed out") < text.index("note: first")             # newest first
    main(["index", "--bundle", str(good), "--write"])
    left = [i for i in validate(Bundle.load(good), now=NOW) if i.code in ("ACF008", "ACF018", "ACF020", "ACF054", "ACF055")]
    assert not left, [(i.code, i.path, i.message) for i in left]                   # the tree is still valid, the module record stays


def test_refuses_a_feature_that_is_not_done(good):
    finished(good)
    feature(good, status="in-progress", history=["draft", "ready", "in-progress"])
    assert any("not done" in r for r in plan(good).refusals)


def test_refuses_a_task_that_is_not_closed(good):
    finished(good)
    task(good, "T-002", feature="F-001")
    assert any("T-002" in r and "not closed" in r for r in plan(good).refusals)


def test_refuses_when_the_module_has_no_record_of_the_task(good):
    finished(good)
    (good / "modules/m1/changes.md").unlink()
    assert any("ACF055" in r for r in plan(good).refusals)


def test_refuses_when_a_kept_document_still_links_to_a_removed_one(good):
    finished(good)
    module(good, b=MOD_BODY + "\nSee [the task](/work/tasks/T-001-t.md).\n")
    assert any("links to work/tasks/T-001-t.md" in r for r in plan(good).refusals)


def test_refuses_without_one_clear_journal(good):
    finished(good)
    put(good, "journals/other.md", {"type": "journal", "title": "Other"}, "## 2026-11-02 - note: o\n\nx\n")
    assert any("--journal" in r for r in plan(good).refusals)
    assert plan(good, journal_ref="journals/project.md").ok


def test_apply_refuses_a_bad_plan(good):
    finished(good)
    (good / "modules/m1/changes.md").unlink()
    with pytest.raises(closeout.CloseOutError):
        closeout.apply(plan(good))
    assert (good / "work/tasks/T-001-t.md").exists()


def test_an_unknown_feature_is_an_error(good):
    finished(good)
    with pytest.raises(closeout.CloseOutError):
        closeout.plan(Bundle.load(good), "F-099")


# ---------------------------------------------------------------- ACF058 / ACF059 (the rules that make the practice stick)
def codes_of(root, *only):
    main(["index", "--bundle", str(root), "--write"])
    return [i.code for i in validate(Bundle.load(root), now=NOW) if not only or i.code in only]


def test_a_done_feature_with_tasks_left_is_flagged_until_closed_out(good):
    finished(good)
    assert "ACF058" in codes_of(good, "ACF058")
    assert main(["close-out", "F-001", "--bundle", str(good), "--apply"]) == 0
    assert "ACF058" not in codes_of(good, "ACF058")


def test_an_open_feature_is_not_flagged(good):
    finished(good)
    feature(good, status="in-progress", history=["draft", "ready", "in-progress"])
    assert "ACF058" not in codes_of(good, "ACF058")


def test_a_module_over_its_budget_is_flagged(good):
    module(good, b=MOD_BODY + "\n" + "A line of prose about why.\n" * 210)
    assert any("over the budget" in i.message for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF059")


def test_a_module_that_lists_the_code_is_flagged_and_short_lists_are_not(good):
    module(good, b=MOD_BODY + "\n## Files\n\n" + "\n".join(f"- `src/m/f{i}.py` - {'x' * 20}" for i in range(8)) + "\n")
    assert [i for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF059"]
    module(good, b=MOD_BODY + "\n## Files\n\n" + "\n".join(f"- `src/m/f{i}.py`" for i in range(7)) + "\n\nprose breaks the run\n\n- `a.py`\n")
    assert not [i for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF059"]


def test_the_budget_is_configurable_and_a_bad_value_falls_back(good):
    cfg = good / "ackit.yaml"
    cfg.write_text(cfg.read_text() + "module_lint: {max_lines: 5}\n")
    module(good, b=MOD_BODY)
    assert [i for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF059"]
    cfg.write_text(cfg.read_text().replace("max_lines: 5", "max_lines: lots"))
    assert not [i for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF059"]       # the default of 200 applies


# ---------------------------------------------------------------- the hand-off gate for a feature: module record
def test_feature_handoff_fails_until_the_module_records_its_tasks(good):
    from ackit.gates import check_gate
    finished(good)
    feature(good, status="in-review", history=["draft", "ready", "in-progress", "in-review"])
    ok = {c.name: c.level for c in check_gate(Bundle.load(good), "handoff", "F-001").checks}
    assert ok["module-record"] == "pass"
    (good / "modules/m1/changes.md").unlink()
    bad = {c.name: c.level for c in check_gate(Bundle.load(good), "handoff", "F-001").checks}
    assert bad["module-record"] == "fail"
