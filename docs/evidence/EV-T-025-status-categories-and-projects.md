---
type: test-evidence
title: 'Evidence for T-025: categories, projects, resolver, ACF046, ACF047'
item: T-025
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-11-28T08:00:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_status_categories.py tests/test_validate.py tests/test_acf045_session_heading.py tests/test_review_fixes_t024_026.py
.venv/bin/python -m pytest -q
.venv/bin/ackit validate docs --strict
```

## Results

```
tests/test_status_categories.py: 13 passed
tests/test_validate.py (with ACF046 and ACF047 cases in CASES): passed
tests/test_review_fixes_t024_026.py: 20 passed (review fixes: unusable project sets, set_for fallback, ACF046 over every work set, status_gate.on, non-mapping project)
full suite: 560 passed, 1 skipped (baseline before F-006 work: 438 passed, 1 skipped)
ackit validate docs --strict: 183 documents, 0 errors, 0 warnings
```

## Re-run after the review

The counts above were re-run after the review fixes (2026-11-28); the earlier figure of 174 documents was for the bundle before the F-006 task, evidence and review documents were all present.

## Coverage

Covered: core work set mapping, valid replacement passes, eight kinds of ACF046 gap, an old-style set without maps fires, project sets are checked and replace the set only for their documents (validation and `ackit status`), ACF047 for an unknown project, a registry without a projects block, a non-string project, seven unusable blocks with no traceback, key-by-key gate resolution. Not covered: categories on sets other than `work` (not checked by design).

## Note 2026-11-28: state after the third review fixes (a new note; the figures above are as written)

Later runs of the same checks: full suite 791 passed, 1 skipped, 0 failed; `ackit validate docs --strict`: 193 documents, 0 errors, 0 warnings, because the kit's own bundle is migrated to ACF 2.0 (T-032). Between the figures above and these, the bundle gained the migration record, the three required sections on every open task, and re-dated history entries (EV-T-032-remove-epic-and-migrate). The third review's fixes to this task are in `tests/test_review_fixes_round3.py` (38 tests).

## Note 2026-11-28: round 5 fixes after REV-F-006 (a new note; the figures above are as written)

Runs after the round: full suite 873 passed, 1 skipped, 0 failed (856 before the round, 17 new in tests/test_gates_categories.py); `ackit validate docs --strict`: 212 documents, 0 errors, 0 warnings after `ackit index --bundle docs --write`; examples/small and examples/large strict 0 errors; `ackit migrate --bundle docs --dry-run`: nothing to migrate. Task: T-025, see its "Review fixes (round 5)".

## Note 2026-11-28: round 6, validation rules read categories (a new note; the figures above are as written)

Runs after the round: full suite 882 passed, 1 skipped, 0 failed (873 before the round, 9 new in tests/test_validate_categories.py); `ackit validate docs --strict`: 212 documents, 0 errors, 0 warnings after `ackit index --bundle docs --write`; examples/small/context and examples/large/context strict 0 errors; `ackit migrate --bundle docs --dry-run`: nothing to migrate. Task: T-025, see its "Review fixes (round 6)".
