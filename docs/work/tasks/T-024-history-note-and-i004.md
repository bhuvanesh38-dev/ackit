---
type: task
id: T-024
title: History note on status moves, and finish I-004
status: done
feature: F-006
points: 1
history:
- draft
- status: ready
  at: '2026-11-28T02:59:56Z'
  by: agent/claude
  note: T-024 ready
- status: in-progress
  at: '2026-11-28T02:59:56Z'
  by: agent/claude
  note: T-024 in-progress
- status: in-review
  at: '2026-11-28T02:59:57Z'
  by: agent/claude
  note: T-024 in-review
- status: done
  at: '2026-12-01T07:10:38Z'
  by: agent/claude
  note: T-024 done (built and reviewed; owner signed off 2026-12-01)
generated:
  by: ackit/1.4.0
  at: '2026-11-27T18:16:57Z'
---

## Goal

Design D3 (ADR-0024): `ackit status <id> <status> --note "<why>"` writes `note` on the new history entry, and issue I-004 is finished (its Fix section and evidence). Modules touched: `src/ackit/scaffold.py` (`history_entry`, `set_status`), `src/ackit/cli.py` (the `status` parser and `cmd_status`), SPEC sections 4 and 6, CHANGELOG, `tests/test_status_note.py`.

## Acceptance criteria

- `ackit status ... --note "why"` writes `{status, at, by, note}`; with no note, or a blank one, `note` is left out
- Earlier history entries, plain or mapping, are kept as written, and the written history validates (no ACF007)
- `ackit verify --status` still writes entries without a note
- I-004 has its Fix section filled from the code and tests, and `docs/evidence/EV-I-004-status-history.md` records the real run
- SPEC sections 4 and 6 and the CHANGELOG describe `note`; the full suite and `ackit validate docs --strict` pass


## Review fixes

Third review (REV-round2-fixes and after): the Known bullet that earlier history entries, plain or mapping, are kept as written now has a test that starts from a plain entry and a mapping entry with an extra key and moves the document: `tests/test_review_fixes_round3.py` (`test_plain_and_mapping_entries_are_kept_as_written`).

## Known

- `history_entry` writes `{status, at}` and adds `by` and `note` only when given: `src/ackit/scaffold.py`, EV-T-024-history-note
- Earlier history entries, plain or mapping (including extra keys), are kept as written: `tests/test_review_fixes_round3.py`, `tests/test_status_note.py`, EV-T-024-history-note
- The missing date and actor on status moves was the defect: I-004

## Unknown

none

## Limitations

`note` is free text; no rule reads it (ACF007 reads only `status`).
