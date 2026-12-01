"""`ackit migrate`: move a bundle from ACF 1.x to 2.0 once (F-006, D10 and D11, ADR-0031 and ADR-0032).

What it does, in one pass over the bundle:

- root `index.md`: `acf_version: "2.0"` and `migrated: {from, at, closed_without_history}` (the exemption date of `exempt.py`, and the ids of the
  closed tasks and issues that have no `history` at all, which `exempt.py` also exempts; the key is left out when there are none);
- a `feature` with `epic:` gets `tracker_refs: [{kind: epic, key: <the epic's external_id, else its id>}]` and loses `epic:`;
- an `epic` document becomes a `reference` document under `reference/epics/` (body kept; `id`, `status` and `history` are kept as
  `former_id`, `former_status`, `former_history`; `former_type: epic`; a `description` is added when missing) and links to its old path
  are rewritten everywhere;
- a `module` loses the 1.4 heading `Responsibility` for `Scope` and gains empty `Known`, `Unknown`, `Limitations` headings it lacks;
  a task that is not closed gains the same headings (empty: it writes nothing it cannot derive);
- the kit's own type-guide comment of an epic (`<!-- ACF epic: ... -->`) is dropped from the converted document: it states a rule that no longer exists;
- a file that uses CRLF line endings throughout is written back with CRLF; a comment on the `epic:` line follows the new `tracker_refs:` key;
- with a history-dates file (see `tools/history-from-git.py`) plain `history` entries are replaced by `{status, at, by, note}` mappings
  where the file's statuses line up with the document's.

Edits are made on the text of each file (the frontmatter lines of the keys involved and the headings), so the rest of the file is left
byte for byte. A bundle already at 2.0 is not rewritten, so a second run changes nothing; it is still re-checked, and what a person has to do
(an `epic:` left on a feature, a field naming a migrated epic's id) is listed again, with exit 1, until it is done. The core runs no git and no network (ADR-0016):
the dates arrive in a file the adopter produced.
"""
from __future__ import annotations

import datetime as dt
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import ACF_VERSION
from .exempt import is_closed
from .bundle import Bundle, Doc, LINK_RE, as_list, headings, split_frontmatter
from .knowledge import SECTIONS
from .statuses import category_of, set_for

FM_RE = re.compile(r"\A(---[ \t]*\n)(.*?)(\n---[ \t]*(?:\n|\Z))(.*)\Z", re.S)
VERSION_RE = re.compile(r"^(\d+)(?:\.(\d+))?$")
TOP_KEY = re.compile(r"^(?![\s#-])")
TRAILING_COMMENT = re.compile(r"""^epic\s*:(?:[^#'"]|'[^']*'|"[^"]*")*?\s(#.*?)\s*$""")
GUIDE_COMMENT = re.compile(r"\A\s*<!--\s*ACF\s+epic:.*?-->[ \t]*\n?", re.S)
EPIC_DIR = "reference/epics"


def parse_version(v: Any) -> tuple[int, int] | None:
    """`(major, minor)` of an `acf_version` value: `MAJOR.MINOR` numerics, or a bare `MAJOR` (`2` is `2.0`). None for anything else
    (`1.4.0`, `v1.4`, `abc`, a boolean, a list)."""
    if v is None or isinstance(v, (bool, list, dict)):
        return None
    m = VERSION_RE.match(str(v).strip())
    return (int(m.group(1)), int(m.group(2) or 0)) if m else None


def lenient_version(v: Any) -> tuple[int, int] | None:
    """`(major, minor)` read from a loosely written version (`2.0.1`, `v1.4.0`); None when no number leads it. Only `ackit migrate` uses it, to tell
    whether a bundle whose `acf_version` ACF014 refuses is already 2.0 or later (it must not be migrated again)."""
    if v is None or isinstance(v, (bool, list, dict)):
        return None
    m = re.match(r"^[vV]?(\d+)(?:\.(\d+))?(?:\.\d+)*$", str(v).strip())
    return (int(m.group(1)), int(m.group(2) or 0)) if m else None


def below_2_0(v: Any) -> bool:
    """True when `v` is a well-formed version lower than 2.0 (a malformed value is not "below": ACF014 reports it separately)."""
    p = parse_version(v)
    return p is not None and p < (2, 0)


class MigrationInterrupted(Exception):
    """A write failed part-way (read-only file, full disk). The bundle may be half-migrated; a rerun is safe."""

    def __init__(self, path: str, err: OSError):
        super().__init__(f"migration interrupted at {path}: {err}; fix the cause and run `ackit migrate` again (a rerun is safe)")
        self.path = path


@dataclass
class Report:
    bundle: str
    from_version: str | None = None
    already: bool = False
    dry_run: bool = False
    changes: list[tuple[str, str]] = field(default_factory=list)      # (path, what)
    left: list[tuple[str, str]] = field(default_factory=list)         # needs a person
    notes: list[tuple[str, str]] = field(default_factory=list)        # done or skipped on purpose, worth telling (e.g. a history mismatch)
    closed_without_history: list[str] = field(default_factory=list)   # ids written to `migrated.closed_without_history`

    def as_dict(self) -> dict:
        return {"bundle": self.bundle, "from": self.from_version, "to": ACF_VERSION, "already": self.already, "dry_run": self.dry_run,
                "changes": [{"path": p, "what": w} for p, w in self.changes], "left": [{"path": p, "what": w} for p, w in self.left],
                "notes": [{"path": p, "what": w} for p, w in self.notes],
                "closed_without_history": list(self.closed_without_history)}


# ---- frontmatter text edits ------------------------------------------------------------------------------------
def split_text(text: str) -> tuple[str, str, str, str] | None:
    m = FM_RE.match(text)
    return (m.group(1), m.group(2), m.group(3), m.group(4)) if m else None


def key_span(lines: list[str], key: str) -> tuple[int, int] | None:
    """Line range [start, end) of a top-level key and everything that belongs to it (list items, indented lines, comments)."""
    for i, line in enumerate(lines):
        if re.match(rf"^{re.escape(key)}\s*:", line):
            j = i + 1
            while j < len(lines) and not TOP_KEY.match(lines[j]):
                j += 1
            while j > i + 1 and (not lines[j - 1].strip()):
                j -= 1
            return i, j
    return None


def dump_key(key: str, value: Any) -> list[str]:
    return yaml.safe_dump({key: value}, sort_keys=False, allow_unicode=True, default_flow_style=False, width=100).rstrip("\n").split("\n")


def edit_fm(text: str, fn) -> str:
    """Apply `fn(lines) -> lines` to the frontmatter lines of `text`; the body and the fences are untouched."""
    parts = split_text(text)
    if not parts:
        return text
    head, fm, tail, body = parts
    new = fn(fm.split("\n"))
    return head + "\n".join(new) + tail + body


def rename_key(lines: list[str], old: str, new: str) -> list[str]:
    sp = key_span(lines, old)
    if sp:
        lines = list(lines)
        lines[sp[0]] = re.sub(rf"^{re.escape(old)}(\s*:)", rf"{new}\1", lines[sp[0]])
    return lines


# ---- body edits ------------------------------------------------------------------------------------------------
def add_missing_headings(body: str, names: tuple[str, ...]) -> str:
    have = {t.lower() for _l, t, _n in headings(body)}
    missing = [n for n in names if n.lower() not in have]
    if not missing:
        return body
    out = body.rstrip("\n")
    return out + "".join(f"\n\n## {n}" for n in missing) + "\n"


def rename_heading(body: str, old: str, new: str) -> str | None:
    """`body` with the first heading named `old` renamed to `new`; None when there is none."""
    lines = body.split("\n")
    for lvl, text, ln in headings(body):
        if text.lower() == old.lower():
            lines[ln] = re.sub(rf"^(#{{{lvl}}}\s+){re.escape(text)}", rf"\g<1>{new}", lines[ln])
            return "\n".join(lines)
    return None


def rewrite_links(text: str, old_dir: Path, new_dir: Path, root: Path, moved: dict[Path, Path]) -> str:
    """Rewrite links outside code (fences and spans) whose target is a moved file, or whose base directory changed; keep each link's style
    (root-relative stays root-relative)."""

    def fix(m: re.Match) -> str:
        raw = m.group(1)
        tgt, frag = (raw.split("#", 1) + [None])[:2] if "#" in raw else (raw, None)
        if not tgt or re.match(r"^[a-z][a-z0-9+.-]*:", tgt, re.I):
            return m.group(0)
        absolute = tgt.startswith("/")
        target = (root / tgt.lstrip("/")) if absolute else (old_dir / tgt)
        target = Path(os.path.normpath(target))
        new_target = moved.get(target, target)
        if absolute:
            new = "/" + new_target.relative_to(root).as_posix() if new_target != target else tgt
        elif new_target != target or new_dir != old_dir:
            new = os.path.relpath(new_target, new_dir).replace(os.sep, "/")
        else:
            return m.group(0)
        if new == tgt:
            return m.group(0)
        new_raw = new + (f"#{frag}" if frag is not None else "")
        return m.group(0).replace(f"({raw}", f"({new_raw}", 1)

    out, fence = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
            out.append(line)
            continue
        if fence:
            out.append(line)
            continue
        segs = line.split("`")
        for i in range(0, len(segs), 2):
            segs[i] = LINK_RE.sub(fix, segs[i])
        out.append("`".join(segs))
    return "\n".join(out)


# ---- history dates ---------------------------------------------------------------------------------------------
def history_status(h: Any) -> str:
    return str(h.get("status")) if isinstance(h, dict) else str(h)


def align(hist: list, dated: list[dict]) -> dict[int, dict] | None:
    """Map index in `hist` to the dated entry of the same status, walking both in order (a status repeated in the document is matched by
    position). None when an entry of the file has no counterpart left in the document: the sequences do not line up."""
    out: dict[int, dict] = {}
    j = 0
    for e in dated:
        while j < len(hist) and history_status(hist[j]) != str(e.get("status")):
            j += 1
        if j >= len(hist):
            return None
        out[j] = e
        j += 1
    return out


def dated_entry(e: dict) -> dict:
    return {k: e[k] for k in ("status", "at", "by", "note") if e.get(k) not in (None, "")}


def apply_history(lines: list[str], hist: list, picks: dict[int, dict]) -> list[str] | None:
    """Replace the plain entries at `picks` by mappings; mapping entries stay as written. Block-style lists are edited line by line,
    anything else (a flow list) has its key rewritten whole. None when nothing changes."""
    todo = {i: dated_entry(e) for i, e in picks.items() if not isinstance(hist[i], dict)}
    if not todo:
        return None
    sp = key_span(lines, "history")
    if sp is None:
        return None
    a, b = sp
    first = next((i for i in range(a + 1, b) if re.match(r"^\s*-\s", lines[i])), None)
    base = re.match(r"^(\s*)", lines[first]).group(1) if first is not None else ""
    items = [i for i in range(a + 1, b) if re.match(rf"^{base}-\s", lines[i])] if first is not None else []
    if items and len(items) == len(hist) and lines[a].rstrip().endswith(":"):
        new = list(lines)
        for idx in sorted(todo, reverse=True):
            ln = items[idx]
            ind = re.match(r"^(\s*)", lines[ln]).group(1)
            block = yaml.safe_dump([todo[idx]], sort_keys=False, allow_unicode=True, default_flow_style=False, width=1000).rstrip("\n").split("\n")
            new[ln:ln + 1] = [ind + x for x in block]
        return new
    newhist = [todo[i] if i in todo else h for i, h in enumerate(hist)]
    return lines[:a] + dump_key("history", newhist) + lines[b:]


# ---- the migration ---------------------------------------------------------------------------------------------
DESCRIPTION_MAX = 200                                       # no rule limits `description`; a one-line summary is kept short
_NOT_PROSE = re.compile(r"(?:[-*+]|\d{1,3}[.)])\s|[#|>]")      # a list item (marker and a space: `**bold**` is prose), a heading, a table row, a quote
_HTML_COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)


def _shorten(text: str, limit: int = DESCRIPTION_MAX) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit - 1]
    return (cut.rsplit(" ", 1)[0] if " " in cut else cut).rstrip(" ,;:.-") + "\u2026"


def description_from(doc: Doc) -> str:
    """The first prose paragraph of `Goal`, else of `Scope`, else the title; a list, table, quote, fenced block and HTML comment are not prose."""
    from .bundle import section_body
    for name in ("Goal", "Scope"):
        body = _HTML_COMMENT.sub("", section_body(doc.body, name) or "")
        para: list[str] = []
        in_fence = False
        for line in body.splitlines():
            s = line.strip()
            if s.startswith(("```", "~~~")):
                if para:
                    break                                     # a fence ends the paragraph
                in_fence = not in_fence                       # a leading fenced block is skipped whole
                continue
            if in_fence:
                continue
            if not s or _NOT_PROSE.match(s):
                if para:
                    break                                     # the paragraph ends: a hard-wrapped one is joined, not cut at its first line
                continue
            para.append(s)
        if para:
            return _shorten(" ".join(para))
    return doc.title


def now_utc() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def migrate(root: str | Path, history_dates: dict | None = None, dry_run: bool = False, now: dt.datetime | None = None) -> Report:
    """Migrate the bundle at `root` to ACF 2.0 (see the module text). Raises FileNotFoundError when `root` is not a bundle."""
    b = Bundle.load(root)
    rootdir = b.root
    rep = Report(bundle=str(rootdir), dry_run=dry_run)
    ridx = next((d for d in b.reserved if d.rel == "index.md"), None)
    if ridx is None:
        raise FileNotFoundError(f"{rootdir} has no root index.md; it is not an ACF bundle")
    rmeta = split_frontmatter(ridx.path.read_text(encoding="utf-8"))[0] or {}
    old_v = rmeta.get("acf_version")
    rep.from_version = None if old_v is None else str(old_v)
    p = parse_version(old_v)
    lp = p or lenient_version(old_v)
    if lp is not None and lp >= (2, 0):
        rep.already = True
        if p is None:                                      # `2.0.1`: already 2.0 or later, but ACF014 refuses the form; never re-migrate it (that would reset `migrated`)
            rep.left.append(("index.md", f"acf_version {old_v!r} is not of the form MAJOR.MINOR; set it to \"{ACF_VERSION}\" by hand (ACF014)"))
        rep.left.extend(find_leftovers(b))                 # what an earlier run could not do stays listed until a person has done it
        return rep

    originals: dict[str, str] = {}
    crlf: set[str] = set()                                 # files that use CRLF line endings throughout: written back the same way
    deletes: list[str] = []
    rootdir_r = rootdir

    for d in b.docs + b.reserved:
        raw = d.path.read_bytes().decode("utf-8")
        if "\r\n" in raw:
            if raw.count("\r\n") == raw.count("\n"):
                crlf.add(d.rel)                                # uniform CRLF: written back as CRLF; a mixed file is edited as LF (and stays as it is when untouched)
            raw = raw.replace("\r\n", "\n")
        originals[d.rel] = raw
    work: dict[str, str] = dict(originals)        # the running text of each file

    # root index
    at = iso(now or now_utc())
    rep.closed_without_history = sorted({d.id for d in b.docs if d.id and d.meta.get("type") in ("task", "issue") and is_closed(b, d)
                                         and not as_list(d.meta.get("history"))})
    mig_rec: dict[str, Any] = {"from": rep.from_version or "unversioned", "at": at}
    if rep.closed_without_history:
        mig_rec["closed_without_history"] = rep.closed_without_history
    mig_lines = dump_key("migrated", mig_rec)

    def root_fm(lines):
        lines = list(lines)
        sp = key_span(lines, "migrated")
        if sp:
            del lines[sp[0]:sp[1]]
        sv = key_span(lines, "acf_version")
        new = [f'acf_version: "{ACF_VERSION}"'] + mig_lines
        if sv:
            lines[sv[0]:sv[1]] = new
            return lines
        return new if lines == [""] else new + lines

    t = work["index.md"]
    work["index.md"] = edit_fm(t, root_fm) if split_text(t) else f"---\nacf_version: \"{ACF_VERSION}\"\n" + "\n".join(mig_lines) + "\n---\n\n" + t
    rep.changes.append(("index.md", f'acf_version -> "{ACF_VERSION}", migrated: {{from: {rep.from_version or "unversioned"}, at: {at}}}'
                        + (f"; {len(rep.closed_without_history)} closed item(s) without history exempt" if rep.closed_without_history else "")))

    # epics: documents typed `epic` (found by the literal type; a bundle may declare its own type of that name)
    own_types = (b.config.get("types") or {}) if isinstance(b.config.get("types"), dict) else {}
    epics = {} if "epic" in own_types else {d.rel: d for d in b.docs if d.meta.get("type") == "epic" and not d.err}
    by_ref: dict[str, Doc] = {}
    for d in epics.values():
        if d.id:
            by_ref[d.id] = d
        by_ref[d.cid] = d
    moved: dict[Path, Path] = {}
    for rel, d in epics.items():
        new_rel = f"{EPIC_DIR}/{Path(rel).name}"
        if (rootdir / new_rel).exists():
            rep.left.append((rel, f"cannot become a reference: {new_rel} already exists"))
            continue
        moved[Path(os.path.normpath(rootdir / rel))] = Path(os.path.normpath(rootdir / new_rel))

    def epic_key(e: Doc) -> str:
        ext = e.meta.get("external_id")
        return ext.strip() if isinstance(ext, str) and ext.strip() else (e.id or e.cid)

    for d in b.docs:
        if d.err:
            continue
        text = work[d.rel]
        # feature: epic -> tracker_refs
        if d.meta.get("type") == "feature" and "epic" in d.meta:
            refs = as_list(d.meta.get("epic"))
            keys, bad = [], []
            for r in refs:
                e = by_ref.get(str(r)) or by_ref.get(str(r).strip("/").removesuffix(".md"))
                (keys if e else bad).append(epic_key(e) if e else r)
            if bad or not refs:
                rep.left.append((d.rel, f"`epic: {d.meta.get('epic')!r}` names no epic document of this bundle; left in place"))
            else:
                existing = d.meta.get("tracker_refs")
                cur = list(existing) if isinstance(existing, list) else []
                for k in keys:
                    if not any(isinstance(x, dict) and x.get("kind") == "epic" and x.get("key") == k for x in cur):
                        cur.append({"kind": "epic", "key": k})
                if existing is not None and not isinstance(existing, list):
                    rep.left.append((d.rel, "`tracker_refs` is not a list; `epic` left in place"))
                else:
                    def feat(lines, cur=cur, had=existing is not None):
                        lines = list(lines)
                        ep = key_span(lines, "epic")
                        cm = TRAILING_COMMENT.match(lines[ep[0]])
                        new = dump_key("tracker_refs", cur)
                        if cm:                                              # a comment on the `epic:` line follows the new key
                            new[0] += "  " + cm.group(1)
                        if had:
                            tr = key_span(lines, "tracker_refs")
                            lines[tr[0]:tr[1]] = new
                            ep = key_span(lines, "epic")
                            del lines[ep[0]:ep[1]]
                        else:
                            lines[ep[0]:ep[1]] = new
                        return lines
                    text = edit_fm(text, feat)
                    rep.changes.append((d.rel, f"epic -> tracker_refs {keys}"))
        # module: Responsibility -> Scope; empty Known/Unknown/Limitations headings
        parts = split_text(text)
        if d.meta.get("type") == "module" and parts:
            body = parts[3]
            have = {t.lower() for _l, t, _n in headings(body)}
            what = []
            if "responsibility" in have:
                if "scope" in have:
                    rep.left.append((d.rel, "has both `Responsibility` and `Scope` sections; merge them by hand"))
                else:
                    body = rename_heading(body, "Responsibility", "Scope")
                    what.append("Responsibility -> Scope")
            nb = add_missing_headings(body, SECTIONS)
            if nb != body:
                what.append("empty " + "/".join(n for n in SECTIONS if n.lower() not in have) + " headings")
            body = nb
            if what:
                text = parts[0] + parts[1] + parts[2] + body
                rep.changes.append((d.rel, "; ".join(what)))
        # open task: empty Known/Unknown/Limitations headings
        elif d.meta.get("type") == "task" and parts:
            sset = set_for(d, b.config, b.registry)
            closed = bool(sset and d.status and category_of(sset, d.status) == "closed")
            if not closed:
                have = {t.lower() for _l, t, _n in headings(parts[3])}
                nb = add_missing_headings(parts[3], SECTIONS)
                if nb != parts[3]:
                    text = parts[0] + parts[1] + parts[2] + nb
                    rep.changes.append((d.rel, "empty " + "/".join(n for n in SECTIONS if n.lower() not in have) + " headings"))
        # history dates
        if history_dates and d.rel in history_dates and parts:
            hist = as_list(d.meta.get("history"))
            dated = history_dates[d.rel]
            if not hist or not isinstance(dated, list) or not all(isinstance(x, dict) and x.get("status") and x.get("at") for x in dated):
                rep.notes.append((d.rel, "history-dates entry is unusable or the document has no history; left as written"))
            else:
                picks = align(hist, dated)
                if picks is None:
                    rep.notes.append((d.rel, f"history-dates statuses {[x.get('status') for x in dated]} do not line up with the document's "
                                             f"{[history_status(h) for h in hist]}; history left as written"))
                else:
                    def hist_fn(lines, hist=hist, picks=picks):
                        new = apply_history(lines, hist, picks)
                        return new if new is not None else lines
                    nt = edit_fm(text, hist_fn)
                    if nt != text:
                        text = nt
                        n = sum(1 for i in picks if not isinstance(hist[i], dict))
                        rep.changes.append((d.rel, f"{n} history entr{'y' if n == 1 else 'ies'} dated from the history-dates file"))
        work[d.rel] = text

    # epic documents -> reference documents
    for rel, d in epics.items():
        if Path(os.path.normpath(rootdir / rel)) not in moved:
            continue
        text = work[rel]
        if not split_text(text):
            rep.left.append((rel, "epic has no frontmatter block"))
            continue

        def conv(lines, d=d):
            lines = list(lines)
            ty = key_span(lines, "type")
            lines[ty[0]:ty[1]] = ["type: reference", "former_type: epic"]
            for old, new in (("id", "former_id"), ("status", "former_status"), ("history", "former_history")):
                lines = rename_key(lines, old, new)
            if not isinstance(d.meta.get("description"), str) or not d.meta["description"].strip():
                ti = key_span(lines, "title")
                at_ = ti[1] if ti else len(lines)
                lines[at_:at_] = dump_key("description", description_from(d))
            return lines
        text = edit_fm(text, conv)
        parts_e = split_text(text)
        if parts_e and GUIDE_COMMENT.match(parts_e[3]):        # the kit's own type guide of an epic describes a rule that no longer exists
            text = parts_e[0] + parts_e[1] + parts_e[2] + "\n" + GUIDE_COMMENT.sub("", parts_e[3], count=1).lstrip("\n")
        new_rel = f"{EPIC_DIR}/{Path(rel).name}"
        work[new_rel] = text
        if rel in crlf:
            crlf.add(new_rel)
        del work[rel]
        deletes.append(rel)
        rep.changes.append((f"{rel} -> {new_rel}", "epic -> reference (former_type: epic, former_id, former_status)"))

    # links to the old epic paths, in every document and index
    for rel in list(work):
        old_rel = next((o for o in deletes if f"{EPIC_DIR}/{Path(o).name}" == rel), None)
        src_old = rootdir_r / (old_rel or rel)
        src_new = rootdir_r / rel
        parts = split_text(work[rel])
        if rel.endswith("index.md") and not parts:
            new = rewrite_links(work[rel], src_old.parent, src_new.parent, rootdir_r, moved)
        elif parts:
            new = parts[0] + parts[1] + parts[2] + rewrite_links(parts[3], src_old.parent, src_new.parent, rootdir_r, moved)
        else:
            new = rewrite_links(work[rel], src_old.parent, src_new.parent, rootdir_r, moved)
        if new != work[rel]:
            work[rel] = new
            if rel not in {p for p, _w in rep.changes} and not any(p.endswith(f"-> {rel}") for p, _w in rep.changes):
                rep.changes.append((rel, "links to the moved epic documents updated"))

    # ids of epics still named somewhere
    ids = {e.id for e in epics.values() if e.id}
    rep.left.extend(id_mentions(b, ids, skip={e for e in epics}))

    for d in b.docs:                                       # a file the parser cannot read is neither migrated nor judged: a person has to look at it
        if d.err:
            rep.left.append((d.rel, f"cannot be read ({d.err}); fix it, then check it for an `epic:` or a `Responsibility` heading by hand"))
    if not dry_run:
        order = [r for r in work if r != "index.md"] + ["index.md"]       # the root index last: until it is written the bundle is still 1.x and a rerun is safe
        cur = ""
        try:
            for rel in order:
                text = work[rel]
                if text != originals.get(rel):
                    cur = rel
                    path = rootdir / rel
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes((text.replace("\n", "\r\n") if rel in crlf else text).encode("utf-8"))
            for rel in deletes:
                cur = rel
                (rootdir / rel).unlink()
                try:
                    (rootdir / rel).parent.rmdir()               # the old folder when it is now empty
                except OSError:
                    pass
        except OSError as e:
            raise MigrationInterrupted(cur, e) from e
    return rep


def id_mentions(b: Bundle, ids: set[str], skip: set[str] = frozenset()) -> list[tuple[str, str]]:
    """Documents whose frontmatter names one of the epic ids `ids` (outside `epic`, `generated`, `history` and `former_*`)."""
    out = []
    if not ids:
        return out
    for d in b.docs:
        if d.err or d.rel in skip:
            continue
        for k, v in d.meta.items():
            if k in ("epic", "generated", "history") or k.startswith("former_"):
                continue
            if any(str(x) in ids for x in as_list(v) if not isinstance(x, (dict, list))):
                out.append((d.rel, f"`{k}` names an epic id; epics are reference documents now (no id): update by hand"))
    return out


def find_leftovers(b: Bundle) -> list[tuple[str, str]]:
    """What a person still has to do in a bundle at 2.0: an `epic:` value left on a feature and a field that names the id of a migrated
    epic (a `reference` document with `former_type: epic`). Nothing is written. A bundle that declares its own `epic` type is not judged."""
    own_types = (b.config.get("types") or {}) if isinstance(b.config.get("types"), dict) else {}
    if "epic" in own_types:
        return []
    out = [(d.rel, f"`epic: {d.meta.get('epic')!r}` is still on a feature; move it to `tracker_refs` by hand")
           for d in b.docs if not d.err and d.meta.get("type") == "feature" and "epic" in d.meta]
    ids = {str(d.meta["former_id"]) for d in b.docs if not d.err and d.meta.get("former_type") == "epic" and d.meta.get("former_id")}
    return out + id_mentions(b, ids)


def iso(t: dt.datetime) -> str:
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
