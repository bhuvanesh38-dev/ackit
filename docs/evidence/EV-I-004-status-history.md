---
type: test-evidence
title: 'Evidence for I-004: status moves record date and actor'
item: I-004
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-11-28T08:00:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_i004_status_history.py
.venv/bin/python -m pytest -q
.venv/bin/ackit validate docs --strict
```

## Results

```
tests/test_i004_status_history.py: 7 passed
full suite: 467 passed, 1 skipped (baseline before F-006 work: 438 passed, 1 skipped)
ackit validate docs --strict: 174 documents, 0 errors, 0 warnings
```

## Coverage

Covered: date and actor on a move, no `by` without an actor, actor from `--by` then `$ACKIT_AUTHOR`, earlier entries kept as written, a history ending in a mapping entry, written history validates, `verify --status` records the move once. Not covered: concurrent edits of one file.
