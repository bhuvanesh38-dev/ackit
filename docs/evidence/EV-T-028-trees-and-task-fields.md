---
type: test-evidence
title: 'Evidence for T-028: trees, task fields, tracker_refs, task for-branch'
item: T-028
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-11-28T12:00:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_trees_task_fields.py tests/test_validate.py
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
```

## Results

```
tests/test_trees_task_fields.py: 35 passed
full suite: 560 passed, 1 skipped (baseline before F-006 work: 438 passed, 1 skipped)
ackit validate docs --strict: 183 documents, 0 errors, 0 warnings
```

## Coverage

Covered: ACF049 for a missing, non-string, other-type, self and indirect-loop parent, depth over the default and a configured max_depth, five unusable `trees` blocks with no traceback, module trees; task without `feature`; the new fields accepted; seven bad `tracker_refs` shapes and the feature case (ACF034); bad `branch` (ACF029); `new --by` and `$ACKIT_AUTHOR` on task and issue, none on feature; `task for-branch` exit codes 0, 1 and 2 and `--json`. Not covered: the shape of `evidence_waiver` (later task).

## Note 2026-11-28: state after the third review fixes (a new note; the figures above are as written)

Later runs of the same checks: full suite 791 passed, 1 skipped, 0 failed; `ackit validate docs --strict`: 193 documents, 0 errors, 0 warnings, because the kit's own bundle is migrated to ACF 2.0 (T-032). Between the figures above and these, the bundle gained the migration record, the three required sections on every open task, and re-dated history entries (EV-T-032-remove-epic-and-migrate). The third review's fixes to this task are in `tests/test_review_fixes_round3.py` (38 tests).

