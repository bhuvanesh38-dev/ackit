---
type: review
title: 'Review of T-024: history note and I-004'
item: [T-024, I-004]
role: reviewer
verdict: approve
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T09:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted change), 2026-11-28, against `02-design.md` and the acceptance criteria of T-024. The reviewer re-ran the full suite (467 passed, 1 skipped) and `ackit validate docs --strict` (178 documents, 0 errors, 0 warnings), and ran adversarial probes through the test fixtures.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | minor | docs/evidence/EV-T-024-history-note.md, EV-I-004-status-history.md | Both claim 174 documents validated; the copy validates 178 (the T-027 to T-034 task files were added after) | Re-run and correct the count, or say it was measured at an earlier point |
| 2 | info | src/ackit/scaffold.py:`history_entry` | `note` is stripped and a blank one is left out; matches the criteria and D3 | none |
| 3 | info | src/ackit/cli.py:`cmd_status` | `by` comes from `--by`, then `$ACKIT_AUTHOR`; `verify --status` writes `by` from its required `--by` and no note, as the criteria say | none |

## Resolution

Acceptance criteria: note written and left out when absent or blank (met, scaffold.py `history_entry`); earlier plain and mapping entries kept and history validates (met, `set_status` appends to the original list, tests/test_i004_status_history.py); verify writes no note (met); I-004 Fix section and EV-I-004 (met, EV claims match: 4 + 7 tests pass); SPEC, CHANGELOG and full suite (met). T-024 and I-004 status fields (in-review, in-progress) agree with an unmerged review.

## Verdict

approve. Only the evidence document count is stale.
