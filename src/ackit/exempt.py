"""Items closed before a bundle's migration to ACF 2.0 are exempt from the 2.0 work rules (F-006, D7, D8, D11).

The root `index.md` carries `migrated: {from, at}` once `ackit migrate` has run. `is_exempt` is the one place that decides, for the
rules ACF050 to ACF055, the three required sections ACF005 asks of a task, and the gates: an item is exempt when its current status is
closed (`statuses.category_of`), a usable `migrated` record exists, and the last `history` entry is the move into that status and is either
(a) a mapping dated before `migrated.at`, or (b) a plain status string while no `history` entry of the item is dated at or after
`migrated.at` (`ackit status` always writes dated entries, so a move the tool made after the migration shows). A closed status not reached
through history, or a mapping whose `at` is missing or unparsable, is not exempt. With no usable record, nothing is exempt.
An item that was closed with no `history` at all when the bundle was migrated is named in `migrated.closed_without_history` (written by
`ackit migrate`); it is exempt while it is still closed and no `history` entry is dated at or after `migrated.at`. An item closed by hand
after the migration is not in that list, so it is not exempt.
Residual gap: a hand edit that writes a plain string after the migration, on an item with no dated entry after it, is exempt; the core
cannot tell it from a close the migration saw.
"""
from __future__ import annotations

import datetime as dt
from typing import Any

from .bundle import Bundle, Doc, as_list, parse_dt
from .statuses import category_of, set_for


def migrated_at(b: Bundle) -> dt.datetime | None:
    """`migrated.at` of the root index when `migrated` is a mapping with a parseable `at`; None otherwise (no usable record)."""
    root = next((d for d in b.reserved if d.rel == "index.md"), None)
    rec = root.meta.get("migrated") if root else None
    return parse_dt(rec.get("at")) if isinstance(rec, dict) else None


def closed_without_history(b: Bundle) -> set[str]:
    """The ids in `migrated.closed_without_history`; a missing key or a value that is not a list gives an empty set (a bad entry is ignored)."""
    root = next((d for d in b.reserved if d.rel == "index.md"), None)
    rec = root.meta.get("migrated") if root else None
    raw = rec.get("closed_without_history") if isinstance(rec, dict) else None
    return {x for x in raw if isinstance(x, str) and x} if isinstance(raw, list) else set()


def close_entry(doc: Doc) -> Any:
    """The last `history` entry when it is the move into the document's current status: a plain status string or a mapping; None when
    the status was not reached through history (a hand edit, or no history)."""
    hist = as_list(doc.meta.get("history"))
    last: Any = hist[-1] if hist else None
    if isinstance(last, str) and last == doc.status:
        return last
    if isinstance(last, dict) and str(last.get("status")) == doc.status:
        return last
    return None


def is_closed(b: Bundle, doc: Doc) -> bool:
    sset = None if doc.err or not doc.type else set_for(doc, b.config, b.registry)
    return bool(sset and doc.status and category_of(sset, doc.status) == "closed")


def is_exempt(b: Bundle, doc: Doc) -> bool:
    if not is_closed(b, doc):
        return False
    mig = migrated_at(b)
    if mig is None:
        return False
    last = close_entry(doc)
    if isinstance(last, str):                       # a plain-string close: exempt unless the tool dated a move after the migration
        return not any(isinstance(e, dict) and (at := parse_dt(e.get("at"))) is not None and at >= mig for e in as_list(doc.meta.get("history")))
    if isinstance(last, dict):
        at = parse_dt(last.get("at"))               # a dated close before the record; a missing or unparsable `at` is not a date, so not exempt
        return at is not None and at < mig
    if doc.id and doc.id in closed_without_history(b):   # closed by hand before the migration, no history then: exempt unless the tool dated a move since
        return not any(isinstance(e, dict) and (at := parse_dt(e.get("at"))) is not None and at >= mig for e in as_list(doc.meta.get("history")))
    return False
