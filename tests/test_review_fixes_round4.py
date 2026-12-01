"""F-006 fourth review round: exemption of a plain close, Known/Unknown prose, source shapes, views edges, prompt and gate over sub-modules,
the OKF `migrated` record and the types owner text (REV-round3-fixes, REV-T-031, REV-T-033, EV-T-034)."""
import datetime as dt
from pathlib import Path

import pytest
import yaml

from ackit import knowledge, views
from ackit.bundle import Bundle, split_frontmatter
from ackit.cli import main
from ackit.exempt import is_exempt
from ackit.gates import check_gate
from ackit.okf import export_okf, import_okf
from ackit.prompt import build_prompt
from conftest import NOW, put
from test_knowledge_close import OLD_BODY, body, codes, migrated, module, task
from test_role_prompts_modules import KUL, MOD

ROOT = Path(__file__).parent.parent


def doc(text_body: str):
    return type("D", (), {"body": text_body})()


# ---- 3. a plain-string close is exempt only while the tool dated no move after the migration --------------------------------------------
def closed(root, history):
    module(root)
    task(root, b=OLD_BODY, status="done", history=history, modules=["M-m1"])
    b = Bundle.load(root)
    return is_exempt(b, b.resolve("T-001"))


def test_plain_close_with_no_later_dated_entry_is_exempt(good):
    migrated(good, "2026-11-01")
    assert closed(good, ["draft", "in-review", "done"])
    assert closed(good, ["draft", {"status": "ready", "at": "2026-10-01"}, "in-review", "done"])


def test_plain_close_after_a_dated_move_after_the_migration_is_not_exempt(good):
    migrated(good, "2026-11-01")
    assert not closed(good, ["draft", {"status": "ready", "at": "2026-11-05T10:00:00Z"}, "in-review", "done"])
    assert not closed(good, ["draft", {"status": "ready", "at": "2026-11-01"}, "in-review", "done"])           # at the instant of the migration counts as after


# ---- 4. prose under Known or Unknown ---------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("text", ["Need X. find: ask, blocking: yes", "| q | find | blocking | yes |\n|---|---|---|---|", "- ok, find: a, blocking: no\n\nA later paragraph."])
def test_prose_or_table_under_unknown_is_acf052(good, text):
    task(good, b=body(unknown=text))
    assert "ACF052" in codes(good, "ACF052")


def test_prose_under_known_is_acf050(good):
    task(good, b=body(known="The code is in `src/a.py`."))
    assert codes(good, "ACF050") == ["ACF050"]


@pytest.mark.parametrize("text", ["none", "none known", "- q? find: ask, blocking: no", "<!-- guidance -->\n\n- q? find: ask,\n  blocking: yes", "- q? find: a, blocking: no\n  continued", "- q? find: a, blocking: no\nlazy continuation", ""])
def test_list_items_comments_and_none_are_not_prose(good, text):
    task(good, b=body(unknown=text))
    assert codes(good, "ACF052") == []
    assert knowledge.stray_text(text) == []


# ---- 5. source shapes ------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("tok", ["x.y.z.w", "foo.bar", "Makefile", "1.2", "v1.2.3", "10.0.0.1", "src/ackit", "a/", "/"])
def test_not_a_source(tok):
    assert not knowledge.has_source(f"a fact `{tok}`")


@pytest.mark.parametrize("tok", ["src/ackit/", "a/b/", "src/ackit/x.py", "Makefile:12", "x.py", "README.md", "a/b.c", "pom.xml", "build.gradle", "cfg/app.properties", "setup.cfg"])
def test_a_source(tok):
    assert knowledge.has_source(f"a fact `{tok}`")


# ---- 6. views --------------------------------------------------------------------------------------------------------------------------
def test_deep_chain_does_not_hit_the_recursion_limit(good):
    for i in range(3000):
        meta = {"type": "module", "id": f"M-n{i}", "title": f"n{i}", "path": "p", "status": "draft"}
        if i:
            meta["parent"] = f"M-n{i - 1}"
        put(good, f"modules/n{i}.md", meta, MOD.format(unk="none", lim="none known"))
    b = Bundle.load(good)
    sub = views.subtree(b, "M-n0")
    assert len(sub) == 2999 and sub[-1][1] == 2999 and sub[0][0].id == "M-n1"
    assert len(views.subtree(b, "M-n0", 3)) == 3 and views.subtree(b, "M-n0", 3)[-1][1] == 3


def test_subtree_order_is_depth_first_in_id_order_and_loops_are_cut(good):
    for mid, parent in [("a", None), ("b", "M-a"), ("d", "M-a"), ("c", "M-b"), ("x", "M-c")]:
        meta = {"type": "module", "id": f"M-{mid}", "title": mid, "path": "p", "status": "draft", **({"parent": parent} if parent else {})}
        put(good, f"modules/{mid}.md", meta, MOD.format(unk="none", lim="none known"))
    put(good, "modules/a.md", {"type": "module", "id": "M-a", "title": "a", "path": "p", "status": "draft", "parent": "M-x"}, MOD.format(unk="none", lim="none known"))
    assert [(m.id, d) for m, d in views.subtree(Bundle.load(good), "M-a")] == [("M-b", 1), ("M-c", 2), ("M-x", 3), ("M-d", 1)]


def test_self_parent_module_is_not_its_own_child(good):
    put(good, "modules/s.md", {"type": "module", "id": "M-s", "title": "s", "path": "p", "status": "draft", "parent": "M-s"}, MOD.format(unk="none", lim="none known"))
    b = Bundle.load(good)
    assert views.children(b, "M-s") == [] and views.module_show(b, "M-s")["sub_modules"] == []


def board_ids(root, **kw):
    return [r["id"] for g in views.board(Bundle.load(root), dt.datetime(2026, 11, 28, 12, 0, tzinfo=dt.timezone.utc), **kw)["groups"] for r in g["items"]]


def moving_task(root, tid, at):
    put(root, f"work/tasks/{tid}-t.md", {"type": "task", "id": tid, "title": tid, "status": "in-progress",
                                         "history": ["draft", {"status": "in-progress", "at": at}]}, KUL)


def test_until_is_inclusive_for_a_date_and_for_a_datetime(good):
    moving_task(good, "T-001", "2026-11-21T23:59:59Z")
    moving_task(good, "T-002", "2026-11-21T12:00:00Z")
    moving_task(good, "T-003", "2026-11-22T00:00:00Z")
    assert board_ids(good, since="2026-11-20", until="2026-11-21") == ["T-001", "T-002"]
    assert board_ids(good, since="2026-11-20", until="2026-11-21T12:00:00Z") == ["T-002"]            # a move at exactly that instant is in
    assert board_ids(good, since="2026-11-20T12:00:00Z", until="2026-11-21T12:00:00Z") == ["T-002"]


def test_since_without_until_ends_at_now(good):
    moving_task(good, "T-001", "2026-11-28T11:59:59Z")
    moving_task(good, "T-002", "2026-11-28T12:00:00Z")
    moving_task(good, "T-003", "2026-11-28T12:00:01Z")                        # dated in the future
    assert sorted(board_ids(good, since="2026-11-28")) == ["T-001", "T-002"]
    v = views.board(Bundle.load(good), dt.datetime(2026, 11, 28, 12, 0, tzinfo=dt.timezone.utc), since="2026-11-28")
    assert v["until"] == "2026-11-28T12:00:00Z"
    assert views.board(Bundle.load(good), dt.datetime(2026, 11, 28, 12, 0, tzinfo=dt.timezone.utc))["until"] is None      # no period: open


def test_last_ends_at_now_inclusive(good):
    moving_task(good, "T-001", "2026-11-28T12:00:00Z")
    moving_task(good, "T-002", "2026-11-28T12:00:01Z")
    assert board_ids(good, last="week") == ["T-001"]


def test_none_known_is_hidden_the_same_in_views_and_the_prompt(good):
    put(good, "modules/a/module.md", {"type": "module", "id": "M-a", "title": "A", "path": "p", "status": "draft"}, MOD.format(unk="none", lim="None known."))
    put(good, "modules/b/module.md", {"type": "module", "id": "M-b", "title": "B", "path": "p", "status": "draft"}, MOD.format(unk="none", lim="Needs a restart."))
    put(good, "work/tasks/T-001-t.md", {"type": "task", "id": "T-001", "title": "t", "status": "ready", "modules": ["M-a", "M-b"], "history": ["draft", "ready"]}, KUL)
    b = Bundle.load(good)
    assert not knowledge.has_limitations(b.resolve("M-a")) and knowledge.has_limitations(b.resolve("M-b"))
    assert views.module_show(b, "M-a")["limitations"] == [] and views.module_show(b, "M-b")["limitations"][0]["text"] == "Needs a restart."
    out = build_prompt(b, "developer", "T-001")
    assert "**Limitations:** none recorded" in out and "**Limitations:** Needs a restart." in out and out.count("**Limitations:**") == 2


# ---- 7. prompt and gate over sub-modules -----------------------------------------------------------------------------------------------
def test_a_named_sub_module_is_shown_once_with_its_body(good):
    put(good, "modules/a/module.md", {"type": "module", "id": "M-a", "title": "A", "path": "p", "status": "draft"}, MOD.format(unk="none", lim="la"))
    put(good, "modules/c/module.md", {"type": "module", "id": "M-c", "title": "C", "path": "p", "status": "draft", "parent": "M-a"},
        MOD.format(unk="none", lim="lc").replace("## Scope\n\ns", "## Scope\n\nC-OWN-SCOPE"))
    put(good, "work/tasks/T-001-t.md", {"type": "task", "id": "T-001", "title": "t", "status": "ready", "modules": ["M-a", "M-c"], "history": ["draft", "ready"]}, KUL)
    out = build_prompt(Bundle.load(good), "developer", "T-001")
    assert out.count("### C (M-c)") == 1 and "sub-module of" not in out and "C-OWN-SCOPE" in out
    put(good, "work/tasks/T-001-t.md", {"type": "task", "id": "T-001", "title": "t", "status": "ready", "modules": ["M-c", "M-a"], "history": ["draft", "ready"]}, KUL)
    out = build_prompt(Bundle.load(good), "developer", "T-001")
    assert out.count("### C (M-c)") == 1 and "C-OWN-SCOPE" in out


def test_rules_and_traps_section_is_shown_once(good):
    put(good, "modules/a/module.md", {"type": "module", "id": "M-a", "title": "A", "path": "p", "status": "draft"},
        MOD.format(unk="none", lim="la") + "\n## Rules and traps\n\nTRAP-TEXT-ONLY-ONCE\n\n## Other\n\nkept after the traps\n")
    put(good, "work/tasks/T-001-t.md", {"type": "task", "id": "T-001", "title": "t", "status": "ready", "modules": ["M-a"], "history": ["draft", "ready"]}, KUL)
    out = build_prompt(Bundle.load(good), "developer", "T-001")
    assert out.count("TRAP-TEXT-ONLY-ONCE") == 1 and "kept after the traps" in out


def test_start_gate_reads_blocking_unknowns_of_sub_modules(good):
    put(good, "modules/a/module.md", {"type": "module", "id": "M-a", "title": "A", "path": "p", "status": "draft"}, MOD.format(unk="none", lim="la"))
    put(good, "modules/c/module.md", {"type": "module", "id": "M-c", "title": "C", "path": "p", "status": "draft", "parent": "M-a"},
        MOD.format(unk="none", lim="lc"))
    put(good, "modules/g/module.md", {"type": "module", "id": "M-g", "title": "G", "path": "p", "status": "draft", "parent": "M-c"},
        MOD.format(unk="- is it safe? find: ask, blocking: yes", lim="lg"))
    put(good, "work/tasks/T-001-t.md", {"type": "task", "id": "T-001", "title": "t", "status": "ready", "modules": ["M-a"], "history": ["draft", "ready"]}, KUL)
    main(["index", "--bundle", str(good), "--write"])
    res = {c.name: c for c in check_gate(Bundle.load(good), "start", "T-001", now=NOW).checks}
    assert res["blocking-unknowns"].level == "fail" and "M-g" in res["blocking-unknowns"].detail


def test_developer_outputs_gives_the_heading_level_of_a_changes_entry():
    text = (ROOT / "src/ackit/data/roles/developer/outputs.md").read_text()
    assert "`## YYYY-MM-DD - kind: title` in a `changes` part" in text and "`### YYYY-MM-DD - kind: title` under a one-file `## Changes`" in text


# ---- 8. OKF keeps the root `migrated` record -------------------------------------------------------------------------------------------
def test_okf_round_trip_keeps_migrated(tmp_path, good):
    migrated(good, "2026-11-01T08:00:00Z")
    export_okf(good, tmp_path / "okf")
    assert split_frontmatter((tmp_path / "okf/index.md").read_text())[0]["migrated"]["at"].startswith("2026-11-01")
    import_okf(tmp_path / "okf", tmp_path / "back")
    meta = split_frontmatter((tmp_path / "back/index.md").read_text())[0]
    assert meta["migrated"] == {"from": "1.4", "at": "2026-11-01T08:00:00Z"}
    assert Bundle.load(tmp_path / "back").reserved                             # still a loadable bundle


# ---- 9. types owner text is whole ------------------------------------------------------------------------------------------------------
def test_every_type_owner_has_exactly_four_whole_fields():
    reg = yaml.safe_load((ROOT / "src/ackit/data/types.yaml").read_text())
    for name, spec in reg["types"].items():
        if spec.get("owner"):
            assert set(spec["owner"]) == {"writes", "reviews", "signs_off", "updates"}, name
            assert all(isinstance(v, str) and v for v in spec["owner"].values()), name
    md = (ROOT / "docs/DOC-TYPES.md").read_text()
    assert "- Updated: when a never-break rule, a build command or the doc map changes" in md
    assert "- Writes: business-analyst (requirements), architect (design), developer (plan, tasks)" in md


# ---- 2. the kit's own bundle: every closed item is still exempt ------------------------------------------------------------------------
def test_kit_bundle_closed_items_are_exempt_and_f004_draft_is_dated_after_the_file_existed():
    b = Bundle.load(ROOT / "docs")
    closed_docs = [d for d in b.docs if d.type in ("task", "issue", "feature") and d.status in ("done", "cancelled")]
    assert closed_docs
    from ackit.exempt import is_closed
    def f006(d):  # work closed after the migration (F-006, F-007, and I-004 fixed by T-024) must meet the 2.0 rules
        return d.id in ("F-006", "F-007", "I-004") or d.meta.get("feature") in ("F-006", "F-007")
    assert all(is_exempt(b, d) for d in closed_docs if is_closed(b, d) and d.id not in ("T-022",) and not f006(d))
    assert not any(is_exempt(b, d) for d in closed_docs if f006(d))
    f4 = b.resolve("F-004")
    assert f4.meta["history"][0]["at"] == "2026-11-23T08:00:24Z" and f4.meta["history"][0]["note"] == "dated from commit 0bae8ec"
