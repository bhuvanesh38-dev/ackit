"""`ackit close-out` (ADR-0037): when a feature is done, fold its working documents into history and leave the module documents as the record.

A finished feature leaves tasks, issues, test evidence, reviews and hand-offs behind. Their facts now live in the module documents (the `changes`
entries ACF055 already requires) and in the journal; the working documents only make the tree longer and go stale. This module plans the
removal, refuses when anything would break, and (with `apply`) writes one journal entry and deletes the documents. Version control keeps them.

The plan is pure (`plan`); `apply` is the only function that writes. Nothing here runs git.
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field
from pathlib import Path

from .bundle import Bundle, Doc, as_list, headings
from .gates import _is_done
from .statuses import category_of, set_for
from .validate import LINK_RE, validate

WORKING_TYPES = ("test-evidence", "review", "handoff", "feature-stage")


class CloseOutError(ValueError):
    """The feature cannot be closed out at all (unknown id, not a feature)."""


@dataclass
class Plan:
    feature: Doc
    remove: list[Doc] = field(default_factory=list)
    refusals: list[str] = field(default_factory=list)
    journal: Doc | None = None
    entry: str = ""

    @property
    def ok(self) -> bool:
        return not self.refusals


def _closed(b: Bundle, d: Doc) -> bool:
    sset = set_for(d, b.config, b.registry) if d.type else None
    return bool(sset and d.status and category_of(sset, d.status) == "closed")


def _members(b: Bundle, feature: Doc, issue_ids: list[str]) -> tuple[list[Doc], list[Doc]]:
    """The feature's tasks (with their sub-tasks) and the issues the caller names. An issue carries no `feature`, so the caller says which are this feature's."""
    tasks = [t for t in b.of_type("task") if str(t.meta.get("feature")) == feature.id]
    seen = {t.id for t in tasks}
    grew = True
    while grew:
        grew = False
        for t in b.of_type("task"):
            if t.id not in seen and str(t.meta.get("parent")) in seen:
                tasks.append(t)
                seen.add(t.id)
                grew = True
    issues = []
    for ref in issue_ids:
        d = b.resolve(ref)
        if d is None or d.type != "issue":
            raise CloseOutError(f"{ref} is not an issue of this bundle")
        issues.append(d)
    return tasks, issues


def _related(b: Bundle, ids: set[str]) -> list[Doc]:
    out = []
    for d in b.docs:
        if d.type in WORKING_TYPES:
            keys = {str(d.meta.get("item")), str(d.meta.get("about")), str(d.meta.get("feature"))}
            if ids & keys:
                out.append(d)
    return out


def _inbound(b: Bundle, removed: list[Doc]) -> list[str]:
    """What a kept document still points at: a frontmatter reference or a markdown link into a document about to go. index.md is regenerated, so it is skipped."""
    gone = {d.rel for d in removed}
    gone_ids = {d.id for d in removed if d.id}
    found = []
    for d in b.docs:
        if d.rel in gone:
            continue
        spec = b.type_spec(d.type or "") or {}
        for k in list(spec.get("refs", [])) + (["about"] if d.type == "journal" else []):
            for r in as_list(d.meta.get(k)):
                t = b.resolve(str(r))
                if t is not None and (t.rel in gone or (t.id and t.id in gone_ids)):
                    found.append(f"{d.rel}: `{k}: {r}` points at a document that would be removed")
        fence = False
        for line in d.body.splitlines():
            if line.lstrip().startswith("```"):
                fence = not fence
            if fence:
                continue
            for m in LINK_RE.finditer(re.sub(r"`[^`]*`", "", line)):
                tgt = m.group(1).split("#")[0]
                if not tgt or re.match(r"^[a-z][a-z0-9+.-]*:", tgt, re.I):
                    continue
                base = b.root if tgt.startswith("/") else d.path.parent
                p = (base / tgt.lstrip("/")).resolve()
                for g in removed:
                    if p in (g.path.resolve(), g.path.resolve().with_suffix("")):
                        found.append(f"{d.rel}: links to {g.rel}, which would be removed")
    return found


def _entry(feature: Doc, tasks: list[Doc], issues: list[Doc], other: list[Doc], day: str) -> str:
    goal = ""
    m = re.search(r"##\s+Goal\s*\n+(.+?)(?:\n\s*\n|\Z)", feature.body, re.S)
    if m:
        goal = " ".join(m.group(1).split())
    lines = [f"## {day} - note: {feature.id} closed out: {feature.title}", ""]
    if goal:
        lines += [goal, ""]
    lines.append("The module documents hold the result; the working documents below were removed from the tree (version control keeps them).")
    lines.append("")
    for label, docs in (("Tasks", tasks), ("Issues", issues), ("Evidence, reviews and hand-offs", other)):
        if docs:
            lines.append(f"- {label}: " + "; ".join(f"{d.id or d.cid} {d.title}" for d in docs))
    return "\n".join(lines) + "\n"


def plan(b: Bundle, feature_ref: str, issue_ids: list[str] | None = None, journal_ref: str | None = None, now: dt.datetime | None = None) -> Plan:
    feature = b.resolve(feature_ref)
    if feature is None or feature.type != "feature":
        raise CloseOutError(f"{feature_ref} is not a feature of this bundle")
    pl = Plan(feature=feature)
    if not _is_done(b, feature):
        pl.refusals.append(f"{feature.id} is '{feature.status}', not done: a feature is closed out only after it is done")
    tasks, issues = _members(b, feature, issue_ids or [])
    for d in tasks + issues:
        if not _closed(b, d):
            pl.refusals.append(f"{d.id} is '{d.status}', not closed: finish or cancel it first")
    members = tasks + issues
    # the module documents must already carry the result: ACF054 and ACF055 are what says so
    report = validate(b, only={d.rel for d in members})
    for i in report:
        if i.severity == "error" and i.code in ("ACF054", "ACF055"):
            pl.refusals.append(f"{i.code} {i.path}: {i.message}")
    ids = {d.id for d in members if d.id} | {feature.id}
    other = _related(b, ids)
    pl.remove = [feature] + members + other
    pl.refusals += _inbound(b, pl.remove)
    journals = [d for d in b.of_type("journal") if d not in pl.remove]
    if journal_ref:
        pl.journal = b.resolve(journal_ref)
    elif len(journals) == 1:
        pl.journal = journals[0]
    if pl.journal is None:
        pl.refusals.append("no single journal to write the entry to: name one with --journal")
    day = (now or dt.datetime.now(dt.timezone.utc)).date().isoformat()
    pl.entry = _entry(feature, tasks, issues, other, day)
    return pl


def _insert_entry(body: str, entry: str) -> str:
    """The entry goes above the newest one (journals are newest first); a journal with no entry yet gets it at the end."""
    heads = [ln for lvl, _t, ln in headings(body) if lvl == 2]
    lines = body.splitlines()
    if not heads:
        return body.rstrip("\n") + "\n\n" + entry
    at = heads[0]
    return "\n".join(lines[:at]) + ("\n" if at else "") + entry + "\n" + "\n".join(lines[at:]) + ("\n" if body.endswith("\n") else "")


def apply(pl: Plan) -> list[str]:
    """Write the journal entry, then delete the documents. Returns the paths removed. Refuses on any refusal in the plan."""
    if not pl.ok:
        raise CloseOutError("refused: " + "; ".join(pl.refusals))
    j = pl.journal
    text = j.path.read_text(encoding="utf-8")
    m = re.match(r"(---\n.*?\n---\n)(.*)", text, re.S)
    head, body = (m.group(1), m.group(2)) if m else ("", text)
    j.path.write_text(head + _insert_entry(body, pl.entry), encoding="utf-8")
    removed = []
    for d in pl.remove:
        Path(d.path).unlink()
        removed.append(d.rel)
    return removed
