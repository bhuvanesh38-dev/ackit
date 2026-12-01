---
type: test-evidence
title: 'Evidence for T-024: history note on status moves'
item: T-024
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-11-28T08:00:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_status_note.py tests/test_i004_status_history.py
.venv/bin/python -m pytest -q
.venv/bin/ackit validate docs --strict
```

## Results

```
tests/test_status_note.py: 4 passed; tests/test_i004_status_history.py: 7 passed
full suite: 467 passed, 1 skipped (baseline before F-006 work: 438 passed, 1 skipped)
ackit validate docs --strict: 174 documents, 0 errors, 0 warnings
```

## Coverage

Covered: `--note` written on the new entry beside `by`, left out when absent or blank, earlier entries untouched, history still validates, `history_entry` shape. Not covered: a `--note` on `ackit verify` (it has none).
