"""F-006 / T-031: `ackit module show`, `ackit board` and `ackit backlog` (D9): read-only, computed, deterministic."""
import datetime as dt
import json

import pytest

from ackit import views
from ackit.bundle import Bundle
from ackit.cli import main
from conftest import put

NOW = dt.datetime(2026, 11, 28, 12, 0, tzinfo=dt.timezone.utc)
NOW_ARG = "2026-11-28T12:00:00Z"
KUL = "## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nnone known\n"
MOD = "## Scope\n\ns\n\n## Known\n\nnone\n\n## Unknown\n\n{unk}\n\n## Limitations\n\n{lim}\n\n## Owners\n\no\n"
STEPS = ["draft", "ready", "in-progress", "in-review", "done"]


def H(*steps):
    """History from (status, at, note) tuples; `at` None gives a plain string."""
    out = []
    for s in steps:
        if isinstance(s, str):
            out.append(s)
        else:
            st, at, *rest = s
            e = {"status": st, "at": at}
            if rest:
                e["by"] = "agent/x"
                e["note"] = rest[0]
            out.append(e)
    return out


def task(root, tid, status, hist, **over):
    meta = {"type": "task", "id": tid, "title": f"title {tid}", "status": status, "history": hist}
    meta.update(over)
    return put(root, f"work/tasks/{tid}-t.md", meta, KUL)


def module(root, slug, unk="none", lim="none known", **over):
    meta = {"type": "module", "id": f"M-{slug}", "title": f"mod {slug}", "path": f"src/{slug}", "status": "draft"}
    meta.update(over)
    return put(root, f"modules/{slug}/module.md", meta, MOD.format(unk=unk, lim=lim))


@pytest.fixture
def world(good):
    """A small bundle with fixed dated histories (now = 2026-11-28 12:00 UTC)."""
    module(good, "base", unk="- how big is X? find: measure, blocking: yes", lim="Only covers the EU region.")
    module(good, "child", parent="M-base", unk="- which queue? find: ask, blocking: no", lim="No retries.")
    module(good, "grand", parent="M-child", project="shop")
    module(good, "other", project="shop")
    put(good, "modules/base/flows.md", {"type": "module-part", "title": "f", "module": "M-base", "part": "flows"}, "# f\n")
    put(good, "modules/child/data.md", {"type": "module-part", "title": "d", "module": "M-child", "part": "data"}, "# d\n")
    # done on 11-27 (in the last week), started 11-20 (8 days ago)
    task(good, "T-001", "done", H("draft", ("ready", "2026-11-18T10:00:00Z"), ("in-progress", "2026-11-20T10:00:00Z"), ("in-review", "2026-11-26T10:00:00Z", "ready for review"),
                                   ("done", "2026-11-27T10:00:00Z", "verified")), modules=["M-base"], assignee="ann")
    # in progress since 11-25; created in the module child
    task(good, "T-002", "in-progress", H("draft", ("ready", "2026-11-24T10:00:00Z"), ("in-progress", "2026-11-25T09:00:00Z", "started the work")), modules=["M-child"], assignee="bob")
    # done a month ago (2026-10-20)
    task(good, "T-003", "done", H("draft", ("in-progress", "2026-10-19T10:00:00Z"), ("done", "2026-10-20T10:00:00Z")), modules=["M-grand"], assignee="ann")
    # a legacy item: plain statuses only (undated)
    task(good, "T-004", "done", H("draft", "ready", "in-progress", "in-review", "done"), modules=["M-base"], assignee="ann")
    # open, never moved by date, blocked note
    task(good, "T-005", "blocked", H("draft", ("ready", "2026-11-22T10:00:00Z"), ("in-progress", "2026-11-23T10:00:00Z"), ("blocked", "2026-11-24T10:00:00Z", "waiting for the API key")),
         modules=["M-other"], assignee="bob")
    task(good, "T-006", "draft", H("draft"), modules=["M-other", "M-grand"])               # open, no assignee, two modules
    put(good, "work/issues/I-001-x.md", {"type": "issue", "id": "I-001", "title": "an issue", "status": "ready", "severity": "low", "assignee": "ann", "modules": ["M-child"],
                                         "history": H("draft", ("ready", "2026-11-28T08:00:00Z", "triaged"))},
        "## Symptom\n\ns\n\n## Expected\n\ne\n\n## Reproduction\n\nr\n\n## Cause\n\nc\n\n## Fix\n\nf\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nnone known\n")
    put(good, "decisions/ADR-0001-x.md", {"type": "decision", "id": "ADR-0001", "title": "a decision", "status": "draft", "date": "2026-11-01", "modules": ["M-grand"]},
        "## Context\n\nc\n\n## Decision\n\nd\n\n## Consequences\n\nq\n")
    main(["index", "--bundle", str(good), "--write"])
    return good


def board(root, **kw):
    return views.board(Bundle.load(root), NOW, **kw)


def ids(v):
    return {r["id"] for g in v["groups"] for r in g["items"]}


# ---------------------------------------------------------------- board modes and periods
def test_done_last_week(world):
    v = board(world, last="week", mode="done")
    assert ids(v) == {"T-001"} and v["undated"] == 1            # T-004's plain `done` cannot be placed in a period


def test_done_last_month_and_since(world):
    assert ids(board(world, since="2026-10-01", mode="done")) == {"T-001", "T-003"}
    assert ids(board(world, since="2026-10-20", until="2026-10-20", mode="done")) == {"T-003"}      # `until` day is inclusive
    assert ids(board(world, since="2026-10-21", until="2026-11-26", mode="done")) == set()


def test_last_month_excludes_older(world):
    assert ids(board(world, last="month", mode="done")) == {"T-001"}


def test_started_mode(world):
    v = board(world, last="week", mode="started")
    assert ids(v) == {"T-001", "T-002", "T-005"}                  # entered in-progress, in-review or blocked (all in-progress category) in the last 7 days
    assert ids(board(world, since="2026-11-20", until="2026-11-20", mode="started")) == {"T-001"}


def test_touched_mode_is_any_dated_move(world):
    v = board(world, last="week", mode="touched")
    assert ids(v) == {"T-001", "T-002", "T-005", "I-001"}
    assert v["undated"] == 2 and v["undated_ids"] == ["T-004", "T-006"]      # T-003's plain `draft` is followed by a dated move before the period: not counted


def test_undated_counted_apart_not_listed(world):
    v = board(world, mode="done")
    assert "T-004" not in ids(v) and v["undated"] == 1 and v["undated_ids"] == ["T-004"]


def test_period_start_is_inclusive_and_boundary(world):
    assert "T-001" in ids(board(world, since="2026-11-27", mode="done"))
    assert "T-001" not in ids(board(world, since="2026-11-28", mode="done"))
    v = views.board(Bundle.load(world), dt.datetime(2026, 11, 27, 9, 0, tzinfo=dt.timezone.utc), last="week", mode="done")
    assert "T-001" not in ids(v)                                  # now is before the close


# ---------------------------------------------------------------- filters
def test_filters(world):
    assert ids(board(world, mode="touched", assignee="bob")) == {"T-002", "T-005"}
    assert ids(board(world, mode="touched", module="M-base")) == {"T-001"}
    assert ids(board(world, mode="touched", module="M-base", with_sub=True)) == {"T-001", "T-002", "T-003", "I-001"}
    assert ids(board(world, mode="touched", module="M-child")) == {"T-002", "I-001"}
    assert ids(board(world, mode="touched", project="shop")) == {"T-003", "T-005"}      # the project of an item falls back to its modules' (all name shop)
    assert ids(board(world, mode="touched", assignee="ann", module="M-base", with_sub=True, last="week")) == {"T-001", "I-001"}


def test_project_fallback_needs_all_modules_to_agree(world):
    v = Bundle.load(world)
    assert views.item_project(v, v.resolve("T-006")) == "shop"     # M-other and M-grand both name shop
    task(world, "T-007", "draft", H("draft"), modules=["M-other", "M-base"])
    v = Bundle.load(world)
    assert views.item_project(v, v.resolve("T-007")) is None      # M-base names none
    task(world, "T-007", "draft", H("draft"), modules=["M-other", "M-base"], project="own")
    v = Bundle.load(world)
    assert views.item_project(v, v.resolve("T-007")) == "own"


def test_own_project_wins(world):
    task(world, "T-008", "draft", H(("draft", "2026-11-28T00:00:00Z")), modules=["M-other"], project="mine")
    v = board(world, project="mine")
    assert ids(v) == {"T-008"}


# ---------------------------------------------------------------- grouping
def test_group_by_status_order_is_by_category_then_name(world):
    v = board(world, mode="touched")
    assert [g["group"] for g in v["groups"]] == ["ready", "blocked", "in-progress", "done"]


@pytest.mark.parametrize("by,expect", [
    ("category", ["open", "in-progress", "closed"]),
    ("assignee", ["ann", "bob"]),
    ("project", ["shop", "(none)"]),
    ("module", ["M-base", "M-child", "M-grand", "M-other"]),
])
def test_group_by(world, by, expect):
    v = board(world, mode="touched", group_by=by)
    assert [g["group"] for g in v["groups"]] == expect


def test_group_by_module_lists_an_item_under_each_module(world):
    task(world, "T-009", "draft", H(("draft", "2026-11-28T00:00:00Z")), modules=["M-other", "M-grand"])
    v = board(world, mode="touched", group_by="module")
    g = {x["group"]: [r["id"] for r in x["items"]] for x in v["groups"]}
    assert "T-009" in g["M-other"] and "T-009" in g["M-grand"]


def test_items_sorted_last_move_desc_then_id(world):
    v = board(world, mode="touched", group_by="category")
    assert [r["id"] for r in v["groups"][0]["items"]] == ["I-001"]
    assert [r["id"] for r in v["groups"][1]["items"]] == ["T-002", "T-005"]       # 2026-11-25 before 2026-11-24


# ---------------------------------------------------------------- errors
@pytest.mark.parametrize("kw", [dict(last="week", since="2026-11-01"), dict(until="2026-11-01"), dict(since="2026-11-05", until="2026-11-01"),
                                dict(since="nope"), dict(module="M-nosuch"), dict(with_sub=True), dict(mode="bad"), dict(group_by="bad")])
def test_board_usage_errors(world, kw):
    with pytest.raises(views.ViewError):
        board(world, **kw)


def test_cli_exit_codes_and_json(world, capsys):
    args = ["board", "--bundle", str(world), "--now", NOW_ARG]
    assert main(args + ["--last", "week", "--mode", "done", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["count"] == 1 and data["groups"][0]["items"][0]["id"] == "T-001" and data["undated"] == 1
    assert main(args + ["--last", "week", "--since", "2026-11-01"]) == 2
    assert main(args + ["--module", "M-nosuch"]) == 2
    assert main(["board", "--bundle", str(world), "--now", "garbage"]) == 2
    assert main(["board", "--bundle", str(world / "nope")]) == 2


def test_cli_text_is_deterministic(world, capsys):
    args = ["board", "--bundle", str(world), "--now", NOW_ARG, "--last", "week", "--group-by", "assignee"]
    main(args)
    first = capsys.readouterr().out
    main(args)
    assert capsys.readouterr().out == first
    assert "undated: 2" in first and "T-001" in first and "[ann]" in first


# ---------------------------------------------------------------- backlog
def test_backlog_by_person_has_date_and_last_note(world):
    v = views.backlog(Bundle.load(world), person="bob")
    assert [(r["id"], r["last_move"], r["reason"]) for r in v["items"]] == [("T-002", "2026-11-25", "started the work"), ("T-005", "2026-11-24", "waiting for the API key")]
    out = views.render_backlog(v)
    assert "2026-11-24 | T-005 | title T-005 | blocked | waiting for the API key" in out


def test_backlog_skips_closed_and_shows_dash_without_note(world):
    v = views.backlog(Bundle.load(world), person="ann")
    assert [r["id"] for r in v["items"]] == ["I-001"]             # T-001, T-003, T-004 are closed
    assert v["items"][0]["reason"] == "triaged"
    v = views.backlog(Bundle.load(world), module="M-other")
    assert {r["id"]: r["reason"] for r in v["items"]} == {"T-005": "waiting for the API key", "T-006": None}
    assert [r for r in v["items"] if r["id"] == "T-006"][0]["last_move"] == "undated"


def test_backlog_with_sub(world):
    assert {r["id"] for r in views.backlog(Bundle.load(world), module="M-base")["items"]} == set()
    assert {r["id"] for r in views.backlog(Bundle.load(world), module="M-base", with_sub=True)["items"]} == {"T-002", "T-006", "I-001"}


@pytest.mark.parametrize("kw", [dict(), dict(module="M-base", person="ann"), dict(person="ann", with_sub=True), dict(module="M-nosuch")])
def test_backlog_usage_errors(world, kw):
    with pytest.raises(views.ViewError):
        views.backlog(Bundle.load(world), **kw)


def test_backlog_cli(world, capsys):
    assert main(["backlog", "--bundle", str(world), "--person", "bob"]) == 0
    assert "T-002" in capsys.readouterr().out
    assert main(["backlog", "--bundle", str(world), "--module", "M-base", "--with-sub", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["count"] == 3
    assert main(["backlog", "--bundle", str(world)]) == 2


# ---------------------------------------------------------------- module show
def test_module_show_parent_children_parts_linked(world):
    v = views.module_show(Bundle.load(world), "M-child")
    assert v["parent"]["id"] == "M-base"
    assert [s["id"] for s in v["sub_modules"]] == ["M-grand"]
    assert [(p["module"], p["part"]) for p in v["parts"]] == [("M-child", "data")]
    assert [r["id"] for r in v["linked"]["task"]] == ["T-002"] and v["linked"]["task"][0]["category"] == "in-progress"
    assert [r["id"] for r in v["linked"]["issue"]] == ["I-001"]
    assert "decision" not in v["linked"]                           # the decision names M-grand, a sub-module


def test_module_show_with_sub_includes_the_subtree(world):
    v = views.module_show(Bundle.load(world), "M-base", with_sub=True)
    assert [(s["id"], s["depth"]) for s in v["sub_modules"]] == [("M-child", 1), ("M-grand", 2)]
    assert {p["part"] for p in v["parts"]} == {"flows", "data"}
    assert {r["id"] for r in v["linked"]["task"]} == {"T-001", "T-002", "T-003", "T-004", "T-006"}
    assert [r["id"] for r in v["linked"]["decision"]] == ["ADR-0001"]
    assert [(u["module"], u["blocking"]) for u in v["open_unknowns"]] == [("M-base", True), ("M-child", False)]
    assert [u["module"] for u in v["limitations"]] == ["M-base", "M-child"]       # `none known` is not listed


def test_module_show_without_sub_shows_only_its_own(world):
    v = views.module_show(Bundle.load(world), "M-base")
    assert [(s["id"], s["depth"]) for s in v["sub_modules"]] == [("M-child", 1)]
    assert [u["module"] for u in v["open_unknowns"]] == ["M-base"]
    assert {r["id"] for r in v["linked"]["task"]} == {"T-001", "T-004"}
    assert [(x["module"], x["text"], x["document"]) for x in v["limitations"]] == [("M-base", "Only covers the EU region.", "modules/base/module.md")]


def test_module_show_text_and_json(world, capsys):
    assert main(["module", "show", "M-base", "--bundle", str(world), "--with-sub"]) == 0
    out = capsys.readouterr().out
    for needle in ("M-base", "sub-modules (whole subtree)", "M-grand", "flows", "[blocking]", "Only covers the EU region.", "closed:", "T-004", "decision:", "ADR-0001"):
        assert needle in out, needle
    assert main(["module", "show", "M-base", "--bundle", str(world), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["id"] == "M-base"
    assert main(["module", "show", "M-nosuch", "--bundle", str(world)]) == 2
    assert main(["module", "show", "T-001", "--bundle", str(world)]) == 2            # not a module


def test_parent_loop_does_not_hang(good):
    module(good, "a", parent="M-b")
    module(good, "b", parent="M-a")
    v = views.module_show(Bundle.load(good), "M-a", with_sub=True)
    assert [s["id"] for s in v["sub_modules"]] == ["M-b"]


def test_views_write_nothing(world):
    before = {p: p.read_bytes() for p in world.rglob("*") if p.is_file()}
    for args in (["board", "--now", NOW_ARG], ["backlog", "--person", "ann"], ["module", "show", "M-base", "--with-sub"]):
        main([args[0], *args[1:], "--bundle", str(world)] if args[0] != "module" else ["module", "show", args[2], "--with-sub", "--bundle", str(world)])
    assert {p: p.read_bytes() for p in world.rglob("*") if p.is_file()} == before
