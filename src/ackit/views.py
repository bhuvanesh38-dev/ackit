"""Module show, board and backlog (ACF 2.0, F-006, D9 / ADR-0030): read-only views computed from the bundle; they keep no state.

The status category comes from `statuses` (`set_for`, `category_of`), the Known/Unknown/Limitations text from `knowledge`, and the module
trees from the `parent` field read here once (`children`, `subtree`). Every result is sorted, so the output is the same on every run.
The clock is a parameter (`now`), so a period can be tested with fixed dates.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Any

from . import knowledge, parts as parts_mod
from .bundle import Bundle, Doc, as_list, parse_dt
from .statuses import CATEGORIES, category_of, project_of, set_for

WORK_TYPES = ("task", "issue")
MODES = ("done", "started", "touched")
GROUPS = ("status", "category", "assignee", "module", "project")
NONE_LABEL = "(none)"
UNDATED = "undated"
MODE_CATEGORY = {"done": "closed", "started": "in-progress", "touched": None}


class ViewError(ValueError):
    """A usage problem (unknown module, bad period): the command exits 2 with the message."""


@dataclass(frozen=True)
class Move:
    """One `history` entry: the status entered, when (None when the entry is a plain string or its `at` cannot be read), by whom, and the note."""
    status: str
    at: dt.datetime | None
    by: str | None
    note: str | None


def moves(doc: Doc) -> list[Move]:
    out = []
    for e in as_list(doc.meta.get("history")):
        if isinstance(e, dict) and e.get("status") is not None:
            note = e.get("note")
            out.append(Move(str(e["status"]), parse_dt(e.get("at")), str(e["by"]) if e.get("by") else None,
                            note.strip() if isinstance(note, str) and note.strip() else None))
        elif isinstance(e, str) and e.strip():
            out.append(Move(e.strip(), None, None, None))
    return out


def category(b: Bundle, doc: Doc, status: str | None = None) -> str | None:
    """The category of `status` (default: the document's current status) in the status set that governs the document."""
    sset = set_for(doc, b.config, b.registry)
    st = status if status is not None else doc.status
    return category_of(sset, st) if sset is not None and st else None


def items(b: Bundle) -> list[Doc]:
    return sorted((d for d in b.docs if not d.err and d.id and d.type in WORK_TYPES), key=lambda d: d.id or "")


def module_ids(doc: Doc) -> list[str]:
    return sorted({str(m) for m in as_list(doc.meta.get("modules")) if m})


def item_project(b: Bundle, doc: Doc) -> str | None:
    """The item's own `project`; else the project its modules name when they all name the same one."""
    own = project_of(doc)
    if own:
        return own
    named = {project_of(m) for m in (b.resolve(i) for i in module_ids(doc)) if m is not None and m.type == "module"}
    return named.pop() if len(named) == 1 and None not in named else None


def children(b: Bundle, mid: str) -> list[Doc]:
    """The modules whose `parent` is `mid`, sorted by id; a module that names itself as its parent is not its own child."""
    return sorted((d for d in b.of_type("module") if not d.err and d.id and d.id != mid and str(d.meta.get("parent")) == mid), key=lambda d: d.id or "")


def subtree(b: Bundle, mid: str, max_depth: int | None = None) -> list[tuple[Doc, int]]:
    """The sub-modules of `mid` as (module, depth), depth 1 for a direct child; depth-first in id order; a loop is cut; with `max_depth`
    nothing deeper than that many levels below `mid` is returned."""
    out: list[tuple[Doc, int]] = []
    seen = {mid}
    stack = [(c, 1) for c in reversed(children(b, mid))]            # explicit stack: a deep chain does not hit the interpreter's recursion limit
    while stack:
        c, depth = stack.pop()
        if c.id in seen or (max_depth is not None and depth > max_depth):
            continue
        seen.add(c.id)
        out.append((c, depth))
        stack.extend((x, depth + 1) for x in reversed(children(b, c.id)))
    return out


def get_module(b: Bundle, mid: str) -> Doc:
    m = b.by_id(mid)
    if m is None or m.err or m.type != "module":
        raise ViewError(f"no module '{mid}' in the bundle")
    return m


def scope_ids(b: Bundle, mid: str, with_sub: bool) -> set[str]:
    get_module(b, mid)
    return {mid} | ({m.id for m, _d in subtree(b, mid)} if with_sub else set())


def _day(m: Move | None) -> str:
    return m.at.date().isoformat() if m is not None and m.at is not None else UNDATED


def last_move(doc: Doc) -> Move | None:
    ms = moves(doc)
    return ms[-1] if ms else None


def _ordered(rows: list[dict]) -> list[dict]:
    """Most recent last move first, undated last, ties by id (a stable sort over id order)."""
    by_id = sorted(rows, key=lambda r: r["id"])
    return sorted((r for r in by_id if r["last_move"] != UNDATED), key=lambda r: r["last_move"], reverse=True) + [r for r in by_id if r["last_move"] == UNDATED]


# ------------------------------------------------------------------------------------------------------------------ module show
def parts_of(b: Bundle, ids: set[str]) -> list[Doc]:
    """The module parts whose `module` is one of `ids`, in (module, part, path) order: the one place that matches a part to its module (by id)."""
    return sorted((p for p in b.of_type("module-part") if not p.err and str(p.meta.get("module")) in ids),
                  key=lambda p: (str(p.meta.get("module")), str(p.meta.get("part")), p.rel))


def scope_unknowns(b: Bundle, scope: list[Doc]) -> list[tuple[Doc, str, "knowledge.Unknown"]]:
    """The open unknowns of the modules in `scope` and of their parts as (document, owning module id, unknown), blocking first, the rest in scope
    order. The one collection behind `module show`, the start gate and the role prompt's module context (ADR-0034)."""
    out = []
    for d in scope + parts_of(b, {m.id for m in scope}):
        owner = d.id if d.type == "module" else str(d.meta.get("module"))
        out += [(d, owner, u) for u in knowledge.unknowns(d)]
    return sorted(out, key=lambda t: not t[2].blocking)                 # stable: blocking first


def module_show(b: Bundle, mid: str, with_sub: bool = False) -> dict:
    m = get_module(b, mid)
    sub = subtree(b, mid) if with_sub else [(c, 1) for c in children(b, mid)]
    scope = [m] + [d for d, _ in subtree(b, mid)] if with_sub else [m]
    sids = {d.id for d in scope}
    parent = b.resolve(str(m.meta["parent"])) if m.meta.get("parent") else None
    part_docs = parts_of(b, sids)
    parts = [{"module": p.meta.get("module"), "part": p.meta.get("part"), "path": p.rel,
              "owns": parts_mod.owns(b.registry, str(p.meta.get("part")))} for p in part_docs]     # the kit's one definition of the part
    linked: dict[str, list[dict]] = {}
    for d in sorted((x for x in b.docs if not x.err and x.type and x.type != "module" and sids & set(module_ids(x))), key=lambda x: (x.type or "", x.id or x.rel)):
        row = {"id": d.id or d.cid, "title": d.title, "status": d.status, "path": d.rel}
        if d.type in WORK_TYPES:
            row["category"] = category(b, d)
        linked.setdefault(d.type, []).append(row)
    limitations, lim_empty = [], []
    for d in scope:
        if not knowledge.limitations(d):                  # an empty (draft) section is not "none known": say so
            lim_empty.append(d.id)
    unknowns = [{"module": owner, "text": u.bullet.text, "blocking": bool(u.blocking), "document": d.rel, "part": d.meta.get("part")}
                for d, owner, u in scope_unknowns(b, scope)]
    for d in scope + part_docs:                           # a part names its module; every line names the document it came from
        owner = d.id if d.type == "module" else str(d.meta.get("module"))
        if knowledge.has_limitations(d):
            limitations.append({"module": owner, "text": knowledge.limitations(d), "document": d.rel, "part": d.meta.get("part")})
    return {"id": m.id, "title": m.title, "status": m.status, "path": m.meta.get("path"), "project": project_of(m), "layer": m.meta.get("layer"), "path_exclude": m.meta.get("path_exclude"),
            "file": m.rel, "parent": ({"id": parent.id, "title": parent.title} if parent is not None else (str(m.meta["parent"]) if m.meta.get("parent") else None)),
            "with_sub": with_sub,
            "sub_modules": [{"id": c.id, "title": c.title, "depth": dep} for c, dep in sub],
            "parts": parts, "linked": linked, "open_unknowns": unknowns, "limitations": limitations, "limitations_empty": lim_empty}


def render_module(v: dict) -> str:
    out = [f"{v['id']}  {v['title']}  ({v['status'] or '-'})", f"file: {v['file']}"]
    for k in ("path", "path_exclude", "project", "layer"):
        if v[k]:
            out.append(f"{k}: {', '.join(map(str, as_list(v[k])))}")
    p = v["parent"]
    out.append("parent: " + (f"{p['id']}  {p['title']}" if isinstance(p, dict) else (p or "-")))
    out.append(f"sub-modules{' (whole subtree)' if v['with_sub'] else ''}: " + ("none" if not v["sub_modules"] else ""))
    out += [f"  {'  ' * (s['depth'] - 1)}{s['id']}  {s['title']}" for s in v["sub_modules"]]
    out.append("parts: " + ("none" if not v["parts"] else ""))
    out += [f"  {r['module']}  {r['part']}  {r['path']}" + (f"\n      owns: {r['owns']}" if r.get("owns") else "") for r in v["parts"]]
    out.append("linked documents: " + ("none" if not v["linked"] else ""))
    for typ, rows in v["linked"].items():
        out.append(f"  {typ}:")
        if typ in WORK_TYPES:
            for cat in (*CATEGORIES, None):
                grp = [r for r in rows if r.get("category") == cat]
                if grp:
                    out.append(f"    {cat or 'unmapped'}:")
                    out += [f"      {r['id']}  {r['status'] or '-'}  {r['title']}" for r in grp]
        else:
            out += [f"    {r['id']}  {r['status'] or '-'}  {r['title']}" for r in rows]
    out.append("open unknowns: " + ("none" if not v["open_unknowns"] else ""))
    out += [f"  {u['module']}  [{'blocking' if u['blocking'] else 'not blocking'}]  {u['text']}  ({u['document']})" for u in v["open_unknowns"]]
    out.append("limitations: " + ("" if v["limitations"] else ("(empty)" if v["limitations_empty"] else "none")))
    out += [f"  {u['module']}  {' '.join(u['text'].split())}  ({u['document']})" for u in v["limitations"]]
    if v["limitations"] and v["limitations_empty"]:
        out += [f"  {m}  (empty)" for m in v["limitations_empty"]]
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------------------------ period
def parse_day(text: str, end: bool) -> dt.datetime:
    """A `--since` or `--until` value: a date is the whole day (`--since` its first instant, `--until` its last: both ends are inclusive) and a
    datetime is that instant, also inclusive as an end."""
    try:
        if len(text.strip()) == 10:
            d = dt.date.fromisoformat(text.strip())
            day = dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc)
            return day + dt.timedelta(days=1) - dt.timedelta(microseconds=1) if end else day
        v = parse_dt(text)
    except ValueError:
        v = None
    if v is None:
        raise ViewError(f"'{text}' is not a date (YYYY-MM-DD) or a datetime")
    return v


def period(now: dt.datetime, last: str | None, since: str | None, until: str | None) -> tuple[dt.datetime | None, dt.datetime | None]:
    """(start, end) of the period, both inclusive; None for an open end. `--last` and `--since/--until` exclude each other. `--last` ends at
    now; `--since` without `--until` ends at now too (a move dated in the future is not in it); with neither, both ends are open."""
    if last and (since or until):
        raise ViewError("use --last or --since/--until, not both")
    if until and not since:
        raise ViewError("--until needs --since")
    if last:
        days = {"week": 7, "month": 30}[last]
        return now - dt.timedelta(days=days), now
    start = parse_day(since, False) if since else None
    end = parse_day(until, True) if until else (now if start else None)
    if start and end and end < start and until:
        raise ViewError("--until is before --since")
    return start, end


def _z(t: dt.datetime) -> str:
    """An instant for output, to the second (a date `--until` ends at 23:59:59.999999, shown as 23:59:59)."""
    return t.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _in(at: dt.datetime, start, end) -> bool:
    return (start is None or at >= start) and (end is None or at <= end)


def _could_be_in(hist: list[Move], m: Move, start: dt.datetime | None, end: dt.datetime | None) -> bool:
    """Whether an undated move may fall inside the period. History is in order, so the move lies between the dated entries around it:
    when the next dated entry is before the period starts, or the previous one is after it ends, the move cannot be inside."""
    i = next(n for n, x in enumerate(hist) if x is m)
    before = next((x.at for x in reversed(hist[:i]) if x.at is not None), None)
    after = next((x.at for x in hist[i + 1:] if x.at is not None), None)
    return (start is None or after is None or after >= start) and (end is None or before is None or before <= end)


# ------------------------------------------------------------------------------------------------------------------ board
def board(b: Bundle, now: dt.datetime, *, assignee: str | None = None, module: str | None = None, with_sub: bool = False, project: str | None = None,
          last: str | None = None, since: str | None = None, until: str | None = None, mode: str = "touched", group_by: str = "status") -> dict:
    if mode not in MODES:
        raise ViewError(f"--mode must be one of {', '.join(MODES)}")
    if group_by not in GROUPS:
        raise ViewError(f"--group-by must be one of {', '.join(GROUPS)}")
    if with_sub and not module:
        raise ViewError("--with-sub needs --module")
    start, end = period(now, last, since, until)
    scope = scope_ids(b, module, with_sub) if module else None
    want = MODE_CATEGORY[mode]
    rows, undated = [], []
    for d in items(b):
        if assignee and d.meta.get("assignee") != assignee:
            continue
        if project and item_project(b, d) != project:
            continue
        if scope is not None and not (scope & set(module_ids(d))):
            continue
        hist = moves(d)
        hits = [m for m in hist if want is None or category(b, d, m.status) == want]
        dated = [m for m in hits if m.at is not None and _in(m.at, start, end)]
        if not dated:
            if any(m.at is None and _could_be_in(hist, m, start, end) for m in hits):
                undated.append(d.id)
            continue
        last_m = last_move(d)
        rows.append({"id": d.id, "type": d.type, "title": d.title, "status": d.status, "category": category(b, d), "assignee": d.meta.get("assignee"),
                     "project": item_project(b, d), "modules": module_ids(d), "last_move": _day(last_m),
                     "matched": [{"status": m.status, "at": m.at.isoformat().replace("+00:00", "Z")} for m in dated]})
    groups = group(rows, group_by)
    return {"mode": mode, "group_by": group_by, "since": _z(start) if start else None, "until": _z(end) if end else None, "now": now.isoformat().replace("+00:00", "Z"),
            "filters": {"assignee": assignee, "module": module, "with_sub": with_sub, "project": project},
            "groups": groups, "count": len(rows), "undated": len(undated), "undated_ids": sorted(undated)}


def group(rows: list[dict], by: str) -> list[dict]:
    keyed: dict[str, list[dict]] = {}
    for r in rows:
        keys = {"status": [r["status"]], "category": [r["category"]], "assignee": [r["assignee"]], "project": [r["project"]],
                "module": r["modules"]}[by]
        for k in keys or [None]:
            keyed.setdefault(str(k) if k else NONE_LABEL, []).append(r)
    rank = {c: i for i, c in enumerate(CATEGORIES)}

    def order(name: str) -> tuple:
        if by == "category":
            return (rank.get(name, 99), name)
        if by == "status":
            cat = next((r["category"] for r in keyed[name]), None)
            return (rank.get(cat, 99), name)
        return (name == NONE_LABEL, name)

    return [{"group": k, "items": _ordered(keyed[k])} for k in sorted(keyed, key=order)]


def render_board(v: dict) -> str:
    span = f"{v['since'] or 'the start'} to {v['until'] or 'now'}"
    flt = ", ".join(f"{k} {x}" for k, x in v["filters"].items() if x and x is not True) + (" (with sub-modules)" if v["filters"]["with_sub"] else "")
    out = [f"board: mode {v['mode']}, {span}, grouped by {v['group_by']}" + (f"; {flt}" if flt else "")]
    for g in v["groups"]:
        out.append(f"## {g['group']} ({len(g['items'])})")
        out += [f"{r['last_move']}  {r['id']}  {r['status']}  {r['title']}  [{r['assignee'] or NONE_LABEL}]" for r in g["items"]]
    if not v["groups"]:
        out.append("no items")
    out.append(f"undated: {v['undated']}")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------------------------ backlog
def backlog(b: Bundle, *, module: str | None = None, with_sub: bool = False, person: str | None = None) -> dict:
    if bool(module) == bool(person):
        raise ViewError("give exactly one of --module and --person")
    if with_sub and not module:
        raise ViewError("--with-sub needs --module")
    scope = scope_ids(b, module, with_sub) if module else None
    rows = []
    for d in items(b):
        if category(b, d) not in ("open", "in-progress"):
            continue
        if scope is not None and not (scope & set(module_ids(d))):
            continue
        if person and d.meta.get("assignee") != person:
            continue
        lm = last_move(d)
        rows.append({"id": d.id, "type": d.type, "title": d.title, "status": d.status, "category": category(b, d), "assignee": d.meta.get("assignee"),
                     "last_move": _day(lm), "reason": (lm.note if lm is not None and lm.note else None)})
    return {"module": module, "with_sub": with_sub, "person": person, "count": len(rows), "items": _ordered(rows)}


def render_backlog(v: dict) -> str:
    who = f"module {v['module']}" + (" (with sub-modules)" if v["with_sub"] else "") if v["module"] else f"person {v['person']}"
    out = [f"backlog: {who}, {v['count']} open or in-progress"]
    out += [f"{r['last_move']} | {r['id']} | {r['title']} | {r['status']} | {r['reason'] or '-'}" for r in v["items"]]
    return "\n".join(out) + "\n"
