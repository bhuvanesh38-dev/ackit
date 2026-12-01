"""Known, Unknown and Limitations (ACF 2.0, F-006, ADR-0028): the one parser of those three sections of a task or module.

`known(doc)`, `unknowns(doc)` and `limitations(doc)` read the sections once for the validator (ACF050 to ACF053) and the gates
(a blocking unknown on an item or on a module it names), so the shape of a bullet is defined here and nowhere else.
Configuration is `knowledge: {hedge_words: [...]}` in `ackit.yaml`; a bad block is returned as a problem, never raised.
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass
from typing import Any

from .bundle import section_body

SECTIONS = ("Known", "Unknown", "Limitations")
HEDGE_DEFAULTS = ["assume", "assumed", "probably", "likely", "should be", "I think", "seems"]
KNOWLEDGE_KEYS = ("hedge_words",)
NONE_KNOWN = "none known"

_COMMENT = re.compile(r"<!--.*?-->", re.S)
_BULLET = re.compile(r"^(\s*)(?:[-*+]|\d{1,3}[.)])\s+(.*)$")
_URL = re.compile(r"https?://\S+")
_LINK = re.compile(r"\[[^\]]+\]\([^)\s]+\)")
_TICKED = re.compile(r"`([^`\n]+)`")
_LINE_SUFFIX = re.compile(r":\d+$")
_FILE_LIKE = re.compile(r"[\w@\-]*[A-Za-z_][\w@\-]*(?:\.[\w@\-]+)*\.[A-Za-z][A-Za-z0-9]{0,7}|\.[A-Za-z][\w\-]*")
_PATH_CHARS = re.compile(r"[\w@.\-/]+")
_DOC_ID = re.compile(r"(?<![\w-])(?:ADR-\d{4}|EV-[A-Za-z0-9][A-Za-z0-9-]*|REV-[A-Za-z0-9][A-Za-z0-9-]*|[TFI]-\d{3,}|INC-\d{3,})(?![\w-])")
_SLUG_ID = re.compile(r"(?<![\w-])[MR]-[a-z0-9][a-z0-9-]*(?![\w-])")
_AT = re.compile(r"@\s*([0-9a-fA-F]{7,40}|\d{4}-\d{2}-\d{2})(?![\w-])")
_CHECKED = re.compile(r"checked:\s*\S")
_FIND = re.compile(r"(?<![\w-])find:\s*\S", re.I)
_BLOCKING = re.compile(r"(?<![\w-])blocking:\s*(yes|no)(?![\w-])", re.I)
_FENCE = re.compile(r"^\s*(```|~~~)")
_CODE = re.compile(r"`[^`]*`")


@dataclass(frozen=True)
class Bullet:
    """One top-level bullet of a section: its text (continuation lines joined with a space) and its line within the section."""
    text: str
    line: int


@dataclass(frozen=True)
class Unknown:
    """An `Unknown` bullet: whether it says how it will be found and whether it blocks (`blocking: yes|no`, None when it says neither).
    A bullet that says `blocking:` more than once is `ambiguous`; it blocks when any of them says yes (the gates fail closed) and ACF052 reports it."""
    bullet: Bullet
    has_find: bool
    blocking: bool | None
    ambiguous: bool = False


def section_text(doc: Any, name: str) -> str | None:
    """The text of a section without HTML comments (template guidance), or None when the document has no such section."""
    body = section_body(doc.body, name)
    return None if body is None else _COMMENT.sub("", body).strip()


def bullets(text: str | None) -> list[Bullet]:
    """The top-level bullets of a section text (`-`, `*`, `+` or a numbered item `1.` / `1)`); an indented bullet or a plain line continues
    the bullet above it. Fenced code blocks are not read."""
    out: list[list] = []
    indent: int | None = None
    fence = False
    for n, line in enumerate((text or "").splitlines()):
        if _FENCE.match(line):
            fence = not fence
            continue
        if fence:
            continue
        m = _BULLET.match(line)
        if m and (indent is None or len(m.group(1)) <= indent):
            indent = len(m.group(1))
            out.append([m.group(2).strip(), n])
        elif out and line.strip():
            out[-1][0] += " " + line.strip()
    return [Bullet(t, n) for t, n in out]


_NONE_LINE = re.compile(r"(?:none|none known)\.?", re.I)


def stray_text(text: str | None) -> list[str]:
    """The paragraphs and table rows of a section that are not list items, so that nothing blocking hides in prose: a non-blank line that is
    not a bullet and does not continue one (it comes before the first bullet, or after a blank line without an indent, or it is a table
    row). Blank lines, HTML comments (removed by `section_text`), fenced code blocks and a lone `none` / `none known` are not stray. One
    entry per run of consecutive lines."""
    out: list[str] = []
    seen_bullet, prev_blank, fence, in_run = False, True, False, False
    for line in _COMMENT.sub("", text or "").splitlines():
        if _FENCE.match(line):
            fence = not fence
            continue
        if fence:
            continue
        if not line.strip():
            prev_blank, in_run = True, False
            continue
        if _BULLET.match(line):
            seen_bullet, prev_blank, in_run = True, False, False
            continue
        indented = line[:1] in (" ", "\t")
        continues = seen_bullet and not line.lstrip().startswith("|") and (indented or not prev_blank)
        if not continues and not _NONE_LINE.fullmatch(line.strip()):
            if not in_run:
                out.append(line.strip())
            in_run = True
        elif continues:
            in_run = False
        prev_blank = False
    return out


def known(doc: Any) -> list[Bullet]:
    return bullets(section_text(doc, "Known"))


def unknowns(doc: Any) -> list[Unknown]:
    """Every `Unknown` bullet. Plain text that is not a bullet (for example `none`) is not an unknown."""
    out = []
    for b in bullets(section_text(doc, "Unknown")):
        found = [m.group(1).lower() for m in _BLOCKING.finditer(b.text)]
        out.append(Unknown(b, bool(_FIND.search(b.text)), None if not found else "yes" in found, len(found) > 1))
    return out


def has_limitations(doc: Any) -> bool:
    """Whether the document states a real limitation: a `Limitations` section with text other than `none known` (the one owner of that test)."""
    lim = limitations(doc)
    return bool(lim) and lim.strip().lower().rstrip(".") != NONE_KNOWN


def blocking_unknowns(doc: Any) -> list[Unknown]:
    return [u for u in unknowns(doc) if u.blocking]


def limitations(doc: Any) -> str | None:
    return section_text(doc, "Limitations")


SOURCE_EXTENSIONS = ("py", "java", "js", "ts", "tsx", "jsx", "go", "rb", "kt", "sql", "yaml", "yml", "json", "toml", "md", "sh", "xml", "html",
                     "css", "gradle", "properties", "txt", "cfg", "ini")


def _is_path(token: str) -> bool:
    """A backticked token that names a repository path: with a `/` inside, a file-like last part (`a/b.c`), a `:line` suffix, or a trailing
    `/` after at least one other `/` (a directory, `src/ackit/`); with no `/`, a `:line` suffix, a dot file (`.gitignore`) or a file name that ends in one of
    `SOURCE_EXTENSIONS`. Bare numbers (`1.2`), words and dotted names (`foo.bar`, `x.y.z.w`) are not paths."""
    has_line = _LINE_SUFFIX.search(token) is not None
    base = _LINE_SUFFIX.sub("", token)
    if not _PATH_CHARS.fullmatch(base):
        return False
    segs = [x for x in base.split("/") if x]
    if not segs or not any(re.search(r"[A-Za-z]", x) for x in segs):
        return False
    if "/" in base:
        if base.endswith("/") and "/" in base.rstrip("/"):
            return True
        return has_line or _FILE_LIKE.fullmatch(segs[-1]) is not None or segs[-1].rsplit(".", 1)[-1].lower() in SOURCE_EXTENSIONS and "." in segs[-1]
    if base.startswith(".") and _FILE_LIKE.fullmatch(base):                    # a dot file (`.gitignore`)
        return True
    return has_line or (_FILE_LIKE.fullmatch(base) is not None and base.rsplit(".", 1)[-1].lower() in SOURCE_EXTENSIONS)


def _valid_at(text: str) -> bool:
    """`@ <commit 7-40 hex | YYYY-MM-DD>` is in the text, and a date is a real calendar date."""
    for m in _AT.finditer(text):
        tok = m.group(1)
        if "-" not in tok:
            return True
        try:
            dt.date.fromisoformat(tok)
            return True
        except ValueError:
            continue
    return False


def has_source(text: str, doc_ids: frozenset[str] | set[str] = frozenset()) -> bool:
    """A `Known` bullet carries a source: a URL, a markdown link, a backticked repository path (`_is_path`), a document id or
    `checked: <check> @ <commit or date>`. The ids `ADR-`, `EV-`, `REV-`, `T-`, `F-`, `I-`, `INC-` are read by their pattern; a module or
    rule id (`M-<slug>`, `R-<slug>`, which prose words such as `R-squared` also fit) counts only when it is backticked or is the id of a
    document in the bundle (`doc_ids`)."""
    if _URL.search(text) or _LINK.search(text) or _DOC_ID.search(text):
        return True
    ticked = {t.group(1).strip() for t in _TICKED.finditer(text)}
    if any(_is_path(t) for t in ticked):
        return True
    if any(m.group(0) in doc_ids or m.group(0) in ticked for m in _SLUG_ID.finditer(text)):
        return True
    m = _CHECKED.search(text)
    return m is not None and _valid_at(text[m.end():])


def has_checked_at(text: str) -> bool:
    """A `Known` bullet of a module says when it was checked: `@ <commit 7-40 hex | YYYY-MM-DD>` (a real date)."""
    return _valid_at(text)


def hedge_config(config: dict | None) -> tuple[list[str], str | None]:
    """The hedge words in force (the defaults, or `knowledge.hedge_words`) and a problem text when the block is unusable."""
    raw = (config or {}).get("knowledge")
    if raw is None:
        return list(HEDGE_DEFAULTS), None
    if not isinstance(raw, dict):
        return list(HEDGE_DEFAULTS), "`knowledge` in ackit.yaml must be a mapping {hedge_words}"
    unknown = sorted(str(k) for k in set(raw) - set(KNOWLEDGE_KEYS))
    if unknown:
        return list(HEDGE_DEFAULTS), f"`knowledge` has unknown key(s) {unknown}; the only key is hedge_words"
    if "hedge_words" not in raw:
        return list(HEDGE_DEFAULTS), None
    words = raw["hedge_words"]
    if not (isinstance(words, list) and words and all(isinstance(w, str) and w.strip() for w in words)):
        return list(HEDGE_DEFAULTS), f"`knowledge.hedge_words` must be a non-empty list of non-empty strings, got {words!r}"
    return [w.strip() for w in words], None


def hedges_in(text: str, words: list[str]) -> list[str]:
    """The hedge words found in a bullet: whole word or phrase, case-insensitive. Code spans, links (text and target) and URLs are not
    read (a path may contain a hedge word)."""
    plain = _CODE.sub(" ", _URL.sub(" ", _LINK.sub(" ", text)))
    found = []
    for w in words:
        pat = r"\s+".join(re.escape(p) for p in w.split())
        if re.search(rf"(?<!\w){pat}(?!\w)", plain, re.I):
            found.append(w)
    return found
