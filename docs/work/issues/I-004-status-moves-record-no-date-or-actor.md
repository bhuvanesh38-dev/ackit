---
type: issue
id: I-004
title: Status moves record no date or actor
status: done
severity: medium
points: 2
history:
- draft
- ready
- in-progress
- status: in-review
  at: '2026-12-01T07:25:06Z'
  by: agent/claude
  note: I-004 in-review (fixed by T-024, evidence EV-I-004; owner signed off F-006 2026-12-01)
- status: done
  at: '2026-12-01T07:25:07Z'
  by: agent/claude
  note: I-004 done (fixed by T-024, evidence EV-I-004; owner signed off F-006 2026-12-01)
generated:
  by: ackit/1.4.0
  at: '2026-11-27T15:13:16Z'
---

<!-- ACF issue: A bug or defect report and its fix.
  writes: tester or developer | reviews: reviewer | signs off: reviewer
  update when: as the cause becomes known
  rules:
  - Reproduction is concrete enough to run.
  - Done needs test evidence of the fix and a review record.
  - `points` and `runs` (optional) follow the same rules as on a task.
-->

## Symptom

`ackit status T-001 ready` appends the plain string `ready` to `history`. No move carries a date or the actor, so a board
of "what moved in the last week, by whom" has nothing to read (found during F-006 analysis, 2026-11-27).

## Expected

Each move made by `ackit status` (and by `ackit verify --status`) is recorded as `{status, at, by}`; `by` is omitted when
no actor is known. Old plain entries stay valid.

## Reproduction

In a scratch bundle: `ackit new task x --set feature=F-001`, then `ackit status T-001 ready`; the frontmatter shows
`history: [draft, ready]` with no date.

## Cause

`set_status` in `src/ackit/scaffold.py` appends `new` as a string, and `verify_doc` does the same for `--status`. The
validator already reads mapping entries with a `status` key (`validate.py`, `history`), so the format allows more than
the tool writes.

## Fix

`src/ackit/scaffold.py` gains `history_entry(status, now, by, note=None)`, which builds `{status, at, by, note}` (`by` and `note` left out
when not known or not given), and `history_status(entry)`, which reads the status of a plain or a mapping entry. `set_status` and
`verify_doc` append through `history_entry`, so `ackit status` and `ackit verify --status` both write a dated mapping; `set_status`
keeps the earlier entries as written (before the fix it rewrote mapping entries as plain strings) and checks the last entry through
`history_status`. `ackit status` takes `--by` (default `$ACKIT_AUTHOR`) and, from T-024, `--note`. Re-attesting a document already at
the status (`verify --status`) records the signature only. SPEC section 4 (`history`) and section 6 describe the entry; the
validator needed no change because it already read mapping entries. Tests: `tests/test_i004_status_history.py` (date and actor,
actor from flag then environment, earlier entries kept, history ending in a mapping entry, written history validates, verify records
the move once) and `tests/test_status_note.py`. Evidence: `docs/evidence/EV-I-004-status-history.md`.
