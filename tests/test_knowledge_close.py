"""F-006 / T-029 and T-030: Known, Unknown, Limitations (ACF050 to ACF053), evidence or a person's reason at close (ACF054),
knowledge capture (ACF055), and the exemption of items closed before the bundle's migration."""
import datetime as dt

import pytest

from ackit import knowledge
from ackit.bundle import Bundle
from ackit.cli import main
from ackit.exempt import is_exempt
from ackit.gates import check_gate
from ackit.scaffold import dump_doc, iso
from ackit.validate import validate
from conftest import NOW, put

GOAL = "## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n\n"


def body(known="- fact `src/a.py:3`", unknown="none", lim="none known", extra=""):
    return GOAL + f"## Known\n\n{known}\n\n## Unknown\n\n{unknown}\n\n## Limitations\n\n{lim}\n" + extra


MOD_BODY = "## Scope\n\ns\n\n## Known\n\n- fact `src/a.py` @ 2026-11-20\n\n## Unknown\n\nnone\n\n## Limitations\n\nnone known\n\n## Owners\n\no\n"
ENTRY = "## 2026-11-20 - fix: a fix\n\n**Version:** 1\n**Environments:** dev\n**Task:** {t}\n**Docs updated:** flows\n"


def task(root, tid="T-001", b=None, **over):
    meta = {"type": "task", "id": tid, "title": "t", "status": "draft"}
    meta.update(over)
    return put(root, f"work/tasks/{tid}-t.md", meta, b if b is not None else body())


def module(root, slug="m1", b=MOD_BODY, **over):
    meta = {"type": "module", "id": f"M-{slug}", "title": slug, "path": f"src/{slug}"}
    meta.update(over)
    return put(root, f"modules/{slug}/module.md", meta, b)


def evidence(root, item="T-001", result="pass"):
    return put(root, f"evidence/EV-{item}-x.md", {"type": "test-evidence", "title": "e", "item": item, "result": result, "status": "final"},
               "## Commands\n\nc\n\n## Results\n\nr\n\n## Coverage\n\nc\n")


def migrated(root, at="2026-11-01"):
    p = root / "index.md"
    p.write_text(p.read_text().replace("---\n", f"---\nmigrated: {{from: '1.4', at: '{at}'}}\n", 1))


def codes(root, *only):
    main(["index", "--bundle", str(root), "--write"])
    return [i.code for i in validate(Bundle.load(root), now=NOW) if not only or i.code in only]


# ---------------------------------------------------------------- ACF050
@pytest.mark.parametrize("src", [
    "see https://example.org/x", "[doc](/product.md)", "`src/ackit/x.py`", "`src/ackit/x.py:12`", "`setup.cfg`", "ADR-0028", "EV-T-029-known",
    "REV-T-027-a", "T-029", "F-006", "I-004", "INC-012", "`M-billing`", "`R-blast-radius`", "checked: pytest @ abc1234", "checked: the build @ 2026-11-20"])
def test_known_sources_pass(good, src):
    task(good, b=body(known=f"- a fact, {src}"))
    assert codes(good, "ACF050") == []


@pytest.mark.parametrize("bad", ["- a fact with nothing behind it", "- see `justaword`", "- checked: pytest", "- T-12 is short", "- ADR-28"])
def test_known_without_source_fires(good, bad):
    task(good, b=body(known=bad))
    assert codes(good, "ACF050") == ["ACF050"]


def test_known_continuation_line_counts(good):
    task(good, b=body(known="- a fact\n  from `src/a.py:1`\n- other `src/b.py`"))
    assert codes(good, "ACF050") == []


def test_module_known_needs_checked_at(good):
    module(good, b=MOD_BODY.replace(" @ 2026-11-20", ""))
    assert codes(good, "ACF050") == ["ACF050"]
    module(good, b=MOD_BODY.replace("2026-11-20", "abc1234"))
    assert codes(good, "ACF050") == []
    module(good, b=MOD_BODY.replace("@ 2026-11-20", "@ abc12"))
    assert codes(good, "ACF050") == ["ACF050"]
    module(good, b=MOD_BODY.replace("`src/a.py` @ 2026-11-20", "checked: pytest @ 2026-11-20"))
    assert codes(good, "ACF050") == []


def test_guidance_comments_are_not_bullets(good):
    task(good, b=body(known="<!-- - a bullet in a comment -->", unknown="<!-- - x -->"))
    assert codes(good, "ACF050", "ACF052") == []


# ---------------------------------------------------------------- ACF051
@pytest.mark.parametrize("word", ["assume", "Assumed", "probably", "LIKELY", "should be", "should   be", "I think", "seems"])
def test_hedge_words_fire(good, word):
    task(good, b=body(known=f"- it {word} fine `src/a.py`"))
    assert codes(good, "ACF051") == ["ACF051"]


@pytest.mark.parametrize("text", ["- the likelyhood table `src/a.py`", "- assumption log `src/a.py`", "- a path `src/probably/x.py`", "- shoulder be `src/a.py`"])
def test_hedge_is_a_whole_word_outside_code(good, text):
    task(good, b=body(known=text))
    assert codes(good, "ACF051") == []


def test_hedge_words_are_configurable(good):
    task(good, b=body(known="- maybe `src/a.py`"))
    assert codes(good, "ACF051") == []
    (good / "ackit.yaml").write_text((good / "ackit.yaml").read_text() + "knowledge: {hedge_words: [maybe]}\n")
    assert codes(good, "ACF051") == ["ACF051"]
    task(good, b=body(known="- probably `src/a.py`"))
    assert codes(good, "ACF051") == []                       # the configured list replaces the default


@pytest.mark.parametrize("cfg", ["knowledge: [a]", "knowledge: {hedge_words: []}", "knowledge: {hedge_words: [a, '']}", "knowledge: {hedge_words: x}",
                                 "knowledge: {other: 1}"])
def test_bad_knowledge_config_is_reported(good, cfg):
    (good / "ackit.yaml").write_text((good / "ackit.yaml").read_text() + cfg + "\n")
    issues = [i for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF051"]
    assert len(issues) == 1 and issues[0].path == "ackit.yaml"


# ---------------------------------------------------------------- ACF052
def test_unknown_needs_find_and_blocking(good):
    task(good, b=body(unknown="- what is X, find: ask the owner, blocking: no\n- what is Y, find: read `src/y.py`, Blocking: YES"))
    assert codes(good, "ACF052") == []
    task(good, b=body(unknown="- what is X, blocking: no"))
    assert codes(good, "ACF052") == ["ACF052"]
    task(good, b=body(unknown="- what is X, find: ask"))
    assert codes(good, "ACF052") == ["ACF052"]
    task(good, b=body(unknown="- what is X, find: ask, blocking: maybe"))
    assert codes(good, "ACF052") == ["ACF052"]


def test_plain_none_is_not_an_unknown():
    d = type("D", (), {"body": body(unknown="none")})()
    assert knowledge.unknowns(d) == []


# ---------------------------------------------------------------- ACF053 and the required sections
def test_limitations_empty_past_draft(good):
    task(good, b=body(lim=""))
    assert codes(good, "ACF053", "ACF025") == []                                  # draft
    task(good, status="in-progress", history=["draft", "ready", "in-progress"], b=body(lim=""))
    assert codes(good, "ACF053", "ACF025") == ["ACF053"]                          # one finding, not two
    task(good, status="in-progress", history=["draft", "ready", "in-progress"], b=body(lim="<!-- guidance only -->"))
    assert codes(good, "ACF053") == ["ACF053"]
    task(good, status="in-progress", history=["draft", "ready", "in-progress"], b=body(lim="none known"))
    assert codes(good, "ACF053") == []


def test_missing_sections_fire_acf005(good):
    task(good, b=GOAL)
    assert codes(good, "ACF005") == ["ACF005"] * 3


def test_empty_known_past_draft_is_acf025(good):
    task(good, status="in-progress", history=["draft", "ready", "in-progress"], b=body(known=""))
    assert codes(good, "ACF025") == ["ACF025"]


def test_new_task_template_is_clean_and_has_the_sections(good, capsys):
    assert main(["new", "task", "x", "--bundle", str(good), "--set", "points=2"]) == 0
    text = next((good / "work/tasks").glob("T-*.md")).read_text()
    for s in knowledge.SECTIONS:
        assert f"## {s}" in text
    assert codes(good, "ACF005", "ACF050", "ACF051", "ACF052", "ACF053", "ACF025") == []


# ---------------------------------------------------------------- gates
def gate(root, name, item="T-001"):
    return {c.name: c for c in check_gate(Bundle.load(root), name, item, now=NOW).checks}


def test_start_gate_fails_on_a_blocking_unknown_on_the_item(good):
    task(good, status="ready", history=["draft", "ready"], b=body(unknown="- q, find: ask, blocking: yes"))
    assert gate(good, "start")["blocking-unknowns"].level == "fail"
    task(good, status="ready", history=["draft", "ready"], b=body(unknown="- q, find: ask, blocking: no"))
    assert gate(good, "start")["blocking-unknowns"].level == "pass"


def test_start_gate_fails_on_a_blocking_unknown_on_a_named_module(good):
    module(good, b=MOD_BODY.replace("none\n\n## Limitations", "- q, find: ask, blocking: yes\n\n## Limitations"))
    task(good, status="ready", history=["draft", "ready"], modules=["M-m1"])
    c = gate(good, "start")["blocking-unknowns"]
    assert c.level == "fail" and "M-m1" in c.detail
    task(good, status="ready", history=["draft", "ready"])                         # the module is not named
    assert gate(good, "start")["blocking-unknowns"].level == "pass"


def test_handoff_gate_fails_on_blocking_and_warns_on_other_unknowns(good):
    task(good, status="in-progress", history=["draft", "ready", "in-progress"], b=body(unknown="- q, find: ask, blocking: no"))
    c = gate(good, "handoff")
    assert c["blocking-unknowns"].level == "pass" and c["open-unknowns"].level == "warn"
    task(good, status="in-progress", history=["draft", "ready", "in-progress"], b=body(unknown="- q, find: ask, blocking: yes"))
    c = gate(good, "handoff")
    assert c["blocking-unknowns"].level == "fail" and "open-unknowns" not in c
    task(good, status="in-progress", history=["draft", "ready", "in-progress"])
    assert "open-unknowns" not in gate(good, "handoff")


# ---------------------------------------------------------------- ACF054
DONE = dict(status="done", history=["draft", "ready", "in-progress", "in-review", {"status": "done", "at": "2026-11-20T10:00:00Z"}])
WAIVER = {"reason": "no test is possible: a docs-only change", "by": "human:alice", "at": "2026-11-20T10:00:00Z"}


def test_closed_task_needs_evidence(good):
    task(good, **DONE)
    assert codes(good, "ACF054") == ["ACF054"]
    evidence(good, result="fail")
    assert codes(good, "ACF054") == ["ACF054"]
    evidence(good, result="partial")
    assert codes(good, "ACF054") == ["ACF054"]
    evidence(good, "T-002")                                                       # another item's evidence
    assert codes(good, "ACF054") == ["ACF054"]
    evidence(good)
    assert codes(good, "ACF054") == []


def test_evidence_item_may_be_a_list(good):
    task(good, **DONE)
    put(good, "evidence/EV-x.md", {"type": "test-evidence", "title": "e", "item": ["T-009", "T-001"], "result": "pass", "status": "final"},
        "## Commands\n\nc\n\n## Results\n\nr\n\n## Coverage\n\nc\n")
    assert codes(good, "ACF054") == []


@pytest.mark.parametrize("w", [WAIVER, {**WAIVER, "at": "2026-11-20"}])
def test_waiver_by_a_person_passes(good, w):
    task(good, evidence_waiver=w, **DONE)
    assert codes(good, "ACF054") == []


@pytest.mark.parametrize("w", [{**WAIVER, "by": "agent/claude"}, {**WAIVER, "by": "alice"}, {**WAIVER, "reason": " "}, {**WAIVER, "at": "soon"},
                               {k: v for k, v in WAIVER.items() if k != "by"}, {k: v for k, v in WAIVER.items() if k != "reason"}, "because", [WAIVER]])
def test_bad_waiver_fires(good, w):
    task(good, evidence_waiver=w, **DONE)
    assert codes(good, "ACF054") == ["ACF054"]


def test_cancelled_needs_no_evidence_and_open_items_are_not_checked(good):
    task(good, status="cancelled", history=["draft", "cancelled"])
    task(good, "T-002", status="in-progress", history=["draft", "ready", "in-progress"])
    assert codes(good, "ACF054", "ACF055") == []


def test_issue_with_waiver_is_not_acf012(good):
    meta = {"type": "issue", "id": "I-001", "title": "i", "status": "done", "severity": "low", "evidence_waiver": WAIVER,
            "history": ["draft", "ready", "in-progress", "in-review", "done"]}
    put(good, "work/issues/I-001-i.md", meta, "## Symptom\n\ns\n\n## Expected\n\ne\n\n## Reproduction\n\nr\n\n## Cause\n\nc\n\n## Fix\n\nf\n")
    main(["index", "--bundle", str(good), "--write"])
    msgs = [(i.code, i.message) for i in validate(Bundle.load(good), now=NOW) if i.code in ("ACF054", "ACF012")]
    assert not [m for c, m in msgs if c == "ACF054" or "test-evidence" in m]      # a person's waiver stands in for evidence under both rules (the review record is still asked for)
    meta["evidence_waiver"] = {**WAIVER, "by": "agent/x"}
    put(good, "work/issues/I-001-i.md", meta, "## Symptom\n\ns\n\n## Expected\n\ne\n\n## Reproduction\n\nr\n\n## Cause\n\nc\n\n## Fix\n\nf\n")
    assert "ACF054" in codes(good, "ACF054")


# ---------------------------------------------------------------- ACF055
def closed_with_module(root, **over):
    module(root)
    evidence(root)
    return task(root, modules=["M-m1"], **{**DONE, **over})


def test_closed_task_with_module_needs_a_change_entry_or_capture(good):
    closed_with_module(good)
    assert codes(good, "ACF055") == ["ACF055"]


def test_change_entry_in_the_changes_part_names_the_task(good):
    closed_with_module(good)
    put(good, "modules/m1/changes.md", {"type": "module-part", "title": "c", "module": "M-m1", "part": "changes"}, ENTRY.format(t="T-002"))
    assert codes(good, "ACF055") == ["ACF055"]                                      # another task
    put(good, "modules/m1/changes.md", {"type": "module-part", "title": "c", "module": "M-m1", "part": "changes"}, ENTRY.format(t="T-0011"))
    assert codes(good, "ACF055") == ["ACF055"]                                      # T-0011 is not T-001
    put(good, "modules/m1/changes.md", {"type": "module-part", "title": "c", "module": "M-m1", "part": "changes"}, ENTRY.format(t="T-002, T-001"))
    assert codes(good, "ACF055") == []


def test_change_entry_in_the_module_changes_section(good):
    closed_with_module(good)
    module(good, b=MOD_BODY + "\n## Changes\n\n### " + ENTRY.format(t="T-001")[3:])
    assert codes(good, "ACF055") == []


def test_knowledge_capture_section_stands_in(good):
    closed_with_module(good, b=body(extra="\n## Knowledge capture\n\nNo module knowledge changed: a docs-only fix.\n"))
    assert codes(good, "ACF055") == []
    closed_with_module(good, b=body(extra="\n## Knowledge capture\n\n<!-- later -->\n"))
    assert codes(good, "ACF055") == ["ACF055"]


def test_every_named_module_needs_its_entry(good):
    closed_with_module(good)
    module(good, "m2")
    put(good, "modules/m1/changes.md", {"type": "module-part", "title": "c", "module": "M-m1", "part": "changes"}, ENTRY.format(t="T-001"))
    task(good, modules=["M-m1", "M-m2"], **DONE)
    got = [i for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF055"]
    assert len(got) == 1 and "M-m2" in got[0].message


def test_no_modules_no_acf055(good):
    task(good, **DONE)
    evidence(good)
    assert codes(good, "ACF055") == []


# ---------------------------------------------------------------- exemption (D7, D8, D11)
OLD_BODY = GOAL                                                                        # a 1.4 task: no K/U/L


def old_done(root, at):
    hist = ["draft", "ready", "in-progress", "in-review", ({"status": "done", "at": at} if at else "done")]
    return task(root, b=OLD_BODY, status="done", history=hist, modules=["M-m1"])


def all_codes(root):
    return {c for c in codes(root) if c in {"ACF005", "ACF050", "ACF051", "ACF052", "ACF053", "ACF054", "ACF055"}}


def test_without_a_migrated_record_nothing_is_exempt(good):
    module(good)
    old_done(good, "2026-10-01T00:00:00Z")
    assert {"ACF005", "ACF054", "ACF055"} <= all_codes(good)
    assert not is_exempt(Bundle.load(good), Bundle.load(good).resolve("T-001"))


def test_closed_before_the_migration_is_exempt(good):
    module(good)
    old_done(good, "2026-10-01T00:00:00Z")
    migrated(good, "2026-11-01")
    assert all_codes(good) == set()


def test_closed_after_the_migration_is_not_exempt(good):
    module(good)
    old_done(good, "2026-11-02T00:00:00Z")
    migrated(good, "2026-11-01")
    assert {"ACF005", "ACF054", "ACF055"} <= all_codes(good)


def test_closed_on_the_migration_instant_is_not_exempt(good):
    module(good)
    old_done(good, "2026-11-01T00:00:00Z")
    migrated(good, "2026-11-01")
    assert "ACF054" in all_codes(good)


def test_undated_close_is_exempt_only_with_a_migrated_record(good):
    module(good)
    old_done(good, None)
    assert "ACF054" in all_codes(good)
    migrated(good)
    assert all_codes(good) == set()


def test_no_history_at_all_is_not_exempt(good):
    module(good)
    task(good, b=OLD_BODY, status="done", modules=["M-m1"])                  # a closed status that was not reached through history (round 3, fix 4)
    migrated(good)
    assert "ACF054" in all_codes(good)


def test_unusable_migrated_record_exempts_nothing(good):
    module(good)
    old_done(good, "2026-10-01T00:00:00Z")
    p = good / "index.md"
    p.write_text(p.read_text().replace("---\n", "---\nmigrated: {from: '1.4', at: soon}\n", 1))
    assert "ACF054" in all_codes(good)


def test_open_items_are_never_exempt(good):
    task(good, b=OLD_BODY, status="in-progress", history=["draft", "ready", "in-progress"])
    migrated(good)
    assert "ACF005" in all_codes(good)


def test_exempt_item_is_skipped_by_the_gates(good):
    task(good, b=body(unknown="- q, find: ask, blocking: yes"), **DONE)
    migrated(good, "2026-12-01")
    assert gate(good, "handoff")["blocking-unknowns"].level == "pass"


def test_cancelled_before_migration_is_exempt_from_the_sections(good):
    task(good, b=OLD_BODY, status="cancelled", history=["draft", {"status": "cancelled", "at": "2026-10-01"}])
    migrated(good)
    assert all_codes(good) == set()


def test_index_write_keeps_the_migrated_record(good):
    migrated(good, "2026-11-01")
    main(["index", "--bundle", str(good), "--write"])
    from ackit.exempt import migrated_at
    assert migrated_at(Bundle.load(good)) == dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc)
    assert 'acf_version' in (good / "index.md").read_text()
