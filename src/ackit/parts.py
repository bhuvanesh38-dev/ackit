"""Module parts: what each part owns, a part's `## Boundary` and a module's `## Parts` map (ADR-0036).

The kit defines each part's responsibility once, in `parts` of the `module-part` type in `types.yaml`; the templates,
`ackit new module-part`, `ackit module show` and the validator read it from here.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import knowledge

_COVERS = re.compile(r"^\s*covers\s*:\s*(\S.*)$", re.I | re.S)
_NOT_HERE = re.compile(r"^\s*not here\s*:\s*(\S.*)$", re.I | re.S)
_MAP_LINK = re.compile(r"^\s*\[([^\]]+)\]\(([^)\s]+)\)\s*(?::|\s[-\u2013\u2014])\s*(.*)$", re.S)   # `:` or a dash after the link


def names(registry: dict) -> list[str]:
    """The part names the bundle allows (the `part` enum of `module-part`), in their order."""
    spec = registry["types"].get("module-part") or {}
    return [str(p) for p in ((spec.get("enums") or {}).get("part") or [])]


def owns(registry: dict, part: str) -> str | None:
    """What `part` owns, from the kit's one definition; None for a part the bundle added without a definition."""
    spec = registry["types"].get("module-part") or {}
    text = (spec.get("parts") or {}).get(part)
    return str(text) if text else None


def _named_parts(text: str, candidates: list[str]) -> list[str]:
    """The part names that `text` mentions as a whole word (plain, in backticks or as `<part>.md`)."""
    return [p for p in candidates if re.search(rf"(?<![\w-]){re.escape(p)}(?![\w-])", text)]


def boundary_problems(doc, registry: dict) -> list[str]:
    """ACF056 on a module part: `## Boundary` has a `Covers:` bullet and at least one `Not here:` bullet naming another part.
    A missing section is ACF005 (the type requires it), so it is not reported here."""
    text = knowledge.section_text(doc, "Boundary")
    if text is None:
        return []
    own = str(doc.meta.get("part") or "")
    others = [p for p in names(registry) if p != own]
    bl = [b.text for b in knowledge.bullets(text)]
    out = []
    if not any(_COVERS.match(t) for t in bl):
        out.append("`## Boundary` needs a `- Covers: <what this part holds>` bullet")
    not_here = [m.group(1) for m in (_NOT_HERE.match(t) for t in bl) if m]
    if not not_here:
        out.append("`## Boundary` needs at least one `- Not here: <what> -> <part>` bullet naming the part that owns it")
    for t in not_here:
        linked = [Path(m.group(1)).stem for m in re.finditer(r"\]\(([^)\s]+)\)", t) if "/" in m.group(1)]   # a part of another module
        if not _named_parts(t, others) and not any(n in names(registry) for n in linked):
            out.append(f"`Not here: {t[:50]}` names no other part (one of {', '.join(others)}, or a link to a part of another module)")
    return out


def map_entries(text: str | None) -> list[tuple[str | None, str]]:
    """The entries of a `## Parts` map as (part name or None when the bullet has no `[<part>](<part>.md)` link, description)."""
    out = []
    for b in knowledge.bullets(text):
        m = _MAP_LINK.match(b.text)
        out.append((Path(m.group(2)).stem, m.group(3).strip()) if m else (None, b.text))
    return out


def map_problems(module, part_docs: list) -> list[str]:
    """ACF057 on a folder module: with parts beside it, `## Parts` lists every part file once, each with what it owns, and no other."""
    have = sorted(Path(p.rel).stem for p in part_docs)
    text = knowledge.section_text(module, "Parts")
    if text is None:
        return ["a module with parts needs `## Parts`, one bullet per part file: `- [<part>](<part>.md): <what it owns>`"] if have else []
    out, listed = [], []
    for name, desc in map_entries(text):
        if name is None:
            out.append(f"`## Parts` entry `{desc[:50]}` is not `- [<part>](<part>.md): <what it owns>` (a dash may replace the colon)")
            continue
        if not desc:
            out.append(f"`## Parts` entry for `{name}` does not say what the part owns")
        if name in listed:
            out.append(f"`## Parts` lists `{name}` twice")
        listed.append(name)
        if name not in have:
            out.append(f"`## Parts` lists `{name}`, but there is no `{name}.md` beside module.md")
    for name in have:
        if name not in listed:
            out.append(f"part file `{name}.md` is not in `## Parts`")
    return out


def map_line(registry: dict, part: str) -> str:
    """The `## Parts` line `ackit new module-part` writes for `part`."""
    return f"- [{part}]({part}.md): {owns(registry, part) or 'what this part owns'}"


def listed(body: str, part: str) -> bool:
    """True when the `## Parts` map of `body` already has an entry for `part` (whatever its description says)."""
    return any(name == part for name, _d in map_entries(knowledge.section_text(_Body(body), "Parts")))


class _Body:
    def __init__(self, body: str):
        self.body = body


def add_to_map(body: str, line: str) -> str:
    """`body` of a module.md with `line` added at the end of `## Parts` (the section is created before `## Known` when absent,
    or at the end); the body's line endings are kept."""
    nl = "\r\n" if "\r\n" in body else "\n"
    out = _add(body.replace("\r\n", "\n"), line)
    return out.replace("\n", nl)


def _add(body: str, line: str) -> str:
    lines = body.splitlines()
    heads = [(i, l) for i, l in enumerate(lines) if re.match(r"^#{1,6}\s", l)]
    start = next((i for i, l in heads if re.match(r"^##\s+Parts\s*$", l)), None)
    if start is None:
        at = next((i for i, l in heads if re.match(r"^##\s+Known\s*$", l)), len(lines))
        new = ["## Parts", "", line, ""]
        if at > 0 and lines[at - 1].strip():                 # a blank line before the new heading
            new = [""] + new
        return "\n".join(lines[:at] + new + lines[at:]) + ("\n" if body.endswith("\n") else "")
    end = next((i for i, _l in heads if i > start), len(lines))
    k = end
    while k > start + 1 and not lines[k - 1].strip():
        k -= 1
    return "\n".join(lines[:k] + [line] + lines[k:]) + ("\n" if body.endswith("\n") else "")
