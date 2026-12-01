"""F-006 third independent review: fixes to T-029 (knowledge parser), T-030 (exemption, one report, feature waiver), T-027 (module-part
module must exist), T-028 (for-branch warning), T-025 (initial status from the governing set) and T-024 (plain or mapping history kept)."""
import json

import pytest

from ackit import knowledge
from ackit.bundle import Bundle, load_registry
from ackit.cli import main
from ackit.exempt import is_exempt
from ackit.scaffold import set_status
from ackit.validate import validate
from conftest import NOW, feature, put
from test_i004_status_history import AT, hist
from test_i004_status_history import task as hist_task
from test_knowledge_close import GOAL, MOD_BODY, OLD_BODY, WAIVER, body, codes, evidence, migrated, module, task


def doc(text_body: str):
    return type("D", (), {"body": text_body})()


# ---- 1. the parser: numbered items, fenced code, find:, a second blocking: ----------------------------------------------------------
@pytest.mark.parametrize("item", ["1. a fact `src/a.py`", "2) a fact `src/a.py`", "- a fact `src/a.py`"])
def test_numbered_items_are_bullets(item):
    assert [b.text for b in knowledge.known(doc(f"## Known\n\n{item}\n"))] == [item.split(" ", 1)[1]]


def test_numbered_unknown_is_read_and_blocks(good):
    task(good, b=body(unknown="1. what is X? find: ask the owner, blocking: yes"), status="ready", history=["draft", "ready"])
    from ackit.gates import check_gate
    res = {c.name: c for c in check_gate(Bundle.load(good), "start", "T-001", now=NOW).checks}
    assert res["blocking-unknowns"].level == "fail"
    task(good, b=body(unknown="1. what is X? blocking: no"))
    assert codes(good, "ACF052") == ["ACF052"]                              # a numbered unknown without find: is reported, not hidden


def test_fenced_code_is_not_read(good):
    task(good, b=body(known="- a fact `src/a.py`\n\n```\n- a line in a code block\n1. another\n```"))
    assert codes(good, "ACF050") == []
    assert len(knowledge.known(doc("## Known\n\n- a\n\n```\n- b\n```\n"))) == 1


def test_find_is_case_insensitive(good):
    task(good, b=body(unknown="- what is X, Find: ask, Blocking: No"))
    assert codes(good, "ACF052") == []


def test_two_blocking_words_are_ambiguous_and_block(good):
    task(good, b=body(unknown="- what is X, find: ask, blocking: no, and also blocking: yes"))
    assert codes(good, "ACF052") == ["ACF052"]
    u = knowledge.unknowns(doc("## Unknown\n\n- q find: a blocking: no blocking: yes\n"))[0]
    assert u.ambiguous and u.blocking is True                              # fails closed
    one = knowledge.unknowns(doc("## Unknown\n\n- q find: a blocking: no\n"))[0]
    assert not one.ambiguous and one.blocking is False


# ---- 2. hedge words: link text is not read (SPEC: links are not read) --------------------------------------------------------------
@pytest.mark.parametrize("text", ["- see [probably the rule](/rules/a.md)", "- see [the doc](https://example.org/probably)"])
def test_hedge_in_link_text_or_target_is_ignored(good, text):
    task(good, b=body(known=text))
    assert codes(good, "ACF051") == []


def test_hedge_outside_the_link_still_fires(good):
    task(good, b=body(known="- probably [the rule](/rules/a.md)"))
    assert codes(good, "ACF051") == ["ACF051"]


# ---- 3. source detection ------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("bad", ["- version `1.2` shipped", "- count `3`", "- `/` root", "- `a/` dir only", "- R-squared is a statistic", "- M-pesa is a service",
                                 "- checked: pytest @ 2026-13-45", "- checked: pytest @ 2026-02-30", "- `src/x` no file part"])
def test_false_sources_do_not_count(good, bad):
    task(good, b=body(known=bad))
    assert codes(good, "ACF050") == ["ACF050"]


@pytest.mark.parametrize("ok", ["- a `x.py` file", "- a `.gitignore` file", "- a `src/x/y.py` file", "- a `src/x/y:12` line", "- `M-pesa` is the id", "- `R-squared` is the id"])
def test_real_sources_count(good, ok):
    task(good, b=body(known=ok))
    assert codes(good, "ACF050") == []


def test_a_slug_id_counts_when_it_is_a_document_id_in_the_bundle(good):
    task(good, b=body(known="- the billing module M-billing owns it"))
    assert codes(good, "ACF050") == ["ACF050"]
    module(good, "billing")
    assert codes(good, "ACF050") == []


def test_module_checked_at_must_be_a_real_date(good):
    module(good, b=MOD_BODY.replace("2026-11-20", "2026-13-45"))
    assert codes(good, "ACF050") == ["ACF050"]
    module(good, b=MOD_BODY.replace("2026-11-20", "2026-02-28"))
    assert codes(good, "ACF050") == []


# ---- 4. exemption ------------------------------------------------------------------------------------------------------------------
def closed(root, history):
    module(root)
    return task(root, b=OLD_BODY, status="done", history=history, modules=["M-m1"])


def exempt(root):
    b = Bundle.load(root)
    return is_exempt(b, b.resolve("T-001"))


def test_unparsable_at_is_not_exempt(good):
    closed(good, ["draft", "in-review", {"status": "done", "at": "garbage"}])
    migrated(good)
    assert not exempt(good)
    closed(good, ["draft", "in-review", {"status": "done"}])
    assert not exempt(good)


def test_closed_status_not_reached_through_history_is_not_exempt(good):
    closed(good, ["draft", "ready", "in-progress"])                              # hand edit: status done, history stops earlier
    migrated(good)
    assert not exempt(good)
    closed(good, ["draft", "done", "in-progress"])                               # a close earlier in history is not the last move
    assert not exempt(good)


def test_plain_string_close_and_dated_close_are_exempt(good):
    closed(good, ["draft", "in-review", "done"])
    migrated(good, "2026-11-01")
    assert exempt(good)
    closed(good, ["draft", "in-review", {"status": "done", "at": "2026-10-01"}])
    assert exempt(good)
    closed(good, ["draft", "in-review", {"status": "done", "at": "2026-11-05"}])
    assert not exempt(good)


# ---- 5. a missing evidence is reported once ---------------------------------------------------------------------------------------
def test_issue_without_evidence_reports_once(good):
    meta = {"type": "issue", "id": "I-001", "title": "i", "status": "done", "severity": "low", "history": ["draft", "ready", "in-progress", "in-review", "done"]}
    put(good, "work/issues/I-001-i.md", meta, "## Symptom\n\ns\n\n## Expected\n\ne\n\n## Reproduction\n\nr\n\n## Cause\n\nc\n\n## Fix\n\nf\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nnone known\n")
    main(["index", "--bundle", str(good), "--write"])
    found = [i.code for i in validate(Bundle.load(good), now=NOW) if i.code in ("ACF012", "ACF054") and "test-evidence" in i.message or i.code == "ACF054"]
    assert found == ["ACF054"]


def test_feature_without_evidence_is_still_acf012(good):
    feature(good, status="done", signoff={"by": "human:a", "at": "2026-01-01"})
    assert any(i.code == "ACF012" and "test-evidence" in i.message for i in validate(Bundle.load(good), now=NOW))


# ---- 6. evidence_waiver is declared on feature --------------------------------------------------------------------------------------
def test_feature_declares_evidence_waiver():
    assert "evidence_waiver" in load_registry()["types"]["feature"]["optional"]


def test_feature_waiver_stands_in_for_evidence(good):
    feature(good, status="done", signoff={"by": "human:a", "at": "2026-01-01"}, evidence_waiver=WAIVER)
    assert not any(i.code == "ACF012" and "test-evidence" in i.message for i in validate(Bundle.load(good), now=NOW))


# ---- 7. new module-part needs an existing module -----------------------------------------------------------------------------------
def test_module_part_for_a_missing_module_is_refused(good, capsys):
    args = ["new", "module-part", "x", "--bundle", str(good), "--set", "part=flows"]
    assert main(args + ["--set", "module=M-nosuch"]) == 2
    assert not (good / "modules" / "nosuch").exists()
    assert "does not exist" in capsys.readouterr().err
    module(good)
    assert main(args + ["--set", "module=M-m1"]) == 0
    assert (good / "modules" / "m1" / "flows.md").exists()


# ---- 8. for-branch warns about any unreadable file ----------------------------------------------------------------------------------
def test_for_branch_warns_for_an_unreadable_file_anywhere(good, capsys):
    (good / "elsewhere").mkdir()
    (good / "elsewhere" / "broken.md").write_text("no frontmatter here\n")
    assert main(["task", "for-branch", "--bundle", str(good), "nobranch"]) == 1
    err = capsys.readouterr().err
    assert "elsewhere/broken.md" in err and "could not be read" in err


# ---- 10. the initial status of a new document comes from the set that governs it ----------------------------------------------------
def test_new_task_starts_in_the_initial_status_of_its_project_set(good):
    (good / "ackit.yaml").write_text((good / "ackit.yaml").read_text() + """projects:
  shop:
    status_sets:
      work:
        values: [backlog, doing, finished]
        initial: backlog
        transitions: {backlog: [doing], doing: [finished], finished: []}
        category: {backlog: open, doing: in-progress, finished: closed}
        evidence: {finished: none}
""")
    assert main(["new", "--bundle", str(good), "task", "in shop", "--set", "project=shop"]) == 0
    assert main(["new", "--bundle", str(good), "task", "elsewhere"]) == 0
    b = Bundle.load(good)
    assert b.resolve("T-001").status == "backlog" and b.resolve("T-002").status == "draft"


# ---- 11. T-024: earlier history entries, plain or mapping, are kept as written -------------------------------------------------------
def test_plain_and_mapping_entries_are_kept_as_written(good):
    p = hist_task(good)
    set_status(Bundle.load(good), "T-001", "ready", by="a", now=AT)
    text = p.read_text().replace("by: a\n", "by: someone\n  extra: kept\n", 1)
    p.write_text(text)
    set_status(Bundle.load(good), "T-001", "in-progress", by="b", now=AT, note="n")
    h = hist(p)
    assert h[0] == "draft"
    assert h[1] == {"status": "ready", "at": "2026-11-27T10:00:00Z", "by": "someone", "extra": "kept"}
    assert h[2]["status"] == "in-progress" and h[2]["note"] == "n"
