"""Module `changes` entries (ACF 2.0, F-006, ADR-0025): the one place that cuts a changes part or a `## Changes` section into entries.

ACF048 (the shape of each entry) and ACF055 (does an entry name a task) both read the entries from here.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .bundle import headings

CHANGE_LABELS = ("Version", "Environments", "Task", "Docs updated")


@dataclass(frozen=True)
class Entry:
    """One changes entry: the heading text and the lines under it up to the next heading of the same or a higher level."""
    text: str
    block: str

    def label(self, name: str) -> str | None:
        """The text after the bold label `**name:**` on its line, or None when the entry has no such label."""
        m = re.search(rf"\*\*{re.escape(name)}:?\*\*:?[ \t]*(.*)", self.block)
        return None if m is None else m.group(1).strip()

    def has_label(self, name: str) -> bool:
        return self.label(name) is not None


def entries(body: str, section: str | None, level: int) -> list[Entry]:
    """The entries of `body`: those of the level-2 section `section` (a one-file module, entries at level 3), or of the whole body
    when `section` is None (a part file, entries at level 2: only headings that start with a date). A document with no such section has none."""
    hs = headings(body)
    lines = body.splitlines()
    lo, hi = 0, len(lines)
    if section is not None:
        at = next((i for i, (lvl, text, _ln) in enumerate(hs) if lvl == 2 and text.lower() == section.lower()), None)
        if at is None:
            return []
        lo = hs[at][2] + 1
        hi = next((ln for lvl, _t, ln in hs[at + 1:] if lvl <= 2), len(lines))
    mine = [(lvl, text, ln) for lvl, text, ln in hs if lo <= ln < hi and lvl <= level]
    out = []
    for n, (lvl, text, ln) in enumerate(mine):
        if lvl == level and (section is not None or re.match(r"\d{4}-\d{2}-\d{2}", text)):     # in a part file only date-led headings are entries; `## Notes` is prose
            end = mine[n + 1][2] if n + 1 < len(mine) else hi
            out.append(Entry(text, "\n".join(lines[ln + 1:end])))
    return out
