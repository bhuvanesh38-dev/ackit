---
type: test-evidence
title: 'Evidence for T-026: status gate and the verify transition check'
item: T-026
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-11-28T08:00:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_status_gate.py tests/test_review_fixes_t024_026.py
.venv/bin/python -m pytest -q
.venv/bin/ackit validate docs --strict
```

## Results

```
tests/test_status_gate.py: 10 passed (the no-bundle case now asserts the core-registry check)
tests/test_review_fixes_t024_026.py: 20 passed (review fixes: verify --status refuses unknown type, unparsable file, illegal move in and out of a bundle; bad gate config exits 2; bundle discovery)
full suite: 560 passed, 1 skipped (baseline before F-006 work: 438 passed, 1 skipped)
ackit validate docs --strict: 183 documents, 0 errors, 0 warnings
```

## Re-run after the review

The counts above were re-run after the review fixes (2026-11-28); the earlier figure of 174 documents was for the bundle before the F-006 task, evidence and review documents were all present.

## Coverage

Covered: gate off by default, a failing gate exits 1 with checks printed and the file byte-identical, a passing item moves, `on` list respected, project gate wins, non-work documents skipped, `verify --status` refuses an illegal transition and an unknown status and runs the gate, same-status re-verify is signature only, with no bundle found the move is still checked against the core registry and no gate runs (exit 0 or 1, not 2), `verify_doc` without a bundle unchanged.

## Note 2026-11-28: state after the third review fixes (a new note; the figures above are as written)

Later runs of the same checks: full suite 791 passed, 1 skipped, 0 failed; `ackit validate docs --strict`: 193 documents, 0 errors, 0 warnings, because the kit's own bundle is migrated to ACF 2.0 (T-032). Between the figures above and these, the bundle gained the migration record, the three required sections on every open task, and re-dated history entries (EV-T-032-remove-epic-and-migrate). The third review's fixes to this task are in `tests/test_review_fixes_round3.py` (38 tests).

## Note 2026-11-28: round 5 fixes after REV-F-006 (a new note; the figures above are as written)

Runs after the round: full suite 873 passed, 1 skipped, 0 failed (856 before the round, 17 new in tests/test_gates_categories.py); `ackit validate docs --strict`: 212 documents, 0 errors, 0 warnings after `ackit index --bundle docs --write`; examples/small and examples/large strict 0 errors; `ackit migrate --bundle docs --dry-run`: nothing to migrate. Task: T-026, see its "Review fixes (round 5)".
