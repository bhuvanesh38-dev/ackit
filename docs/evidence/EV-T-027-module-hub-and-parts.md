---
type: test-evidence
title: 'Evidence for T-027: module hub, module parts, ACF048'
item: T-027
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-11-28T12:00:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_module_hub.py tests/test_validate.py tests/test_examples.py tests/test_support_types.py
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
```

## Results

```
tests/test_module_hub.py: 36 passed
full suite: 560 passed, 1 skipped (baseline before F-006 work: 438 passed, 1 skipped)
ackit validate docs --strict: 183 documents, 0 errors, 0 warnings
```

## Coverage

Covered: folder module id and folder match (ACF016), one-file module, module fields and path as string or list, bad path shapes (ACF029), the five module sections (ACF005), module-part file name, folder and part enum (ACF016, ACF026, ACF018), `modules` reference on the five types (ACF018), ACF048 firing on kind, heading, label and order in a part file and in a one-file module and passing on valid entries, the eight part templates through `ackit new module-part`, the module template, `ackit init` modules from the new template, the large example bundle migrated to the new sections, DOC-TYPES.md regenerated. Not covered: Known/Unknown/Limitations rules (later task); a module folder deeper than one level.

## Note 2026-11-28: state after the third review fixes (a new note; the figures above are as written)

Later runs of the same checks: full suite 791 passed, 1 skipped, 0 failed; `ackit validate docs --strict`: 193 documents, 0 errors, 0 warnings, because the kit's own bundle is migrated to ACF 2.0 (T-032). Between the figures above and these, the bundle gained the migration record, the three required sections on every open task, and re-dated history entries (EV-T-032-remove-epic-and-migrate). The third review's fixes to this task are in `tests/test_review_fixes_round3.py` (38 tests).

## Note 2026-11-28: round 5 fixes after REV-F-006 (a new note; the figures above are as written)

Runs after the round: full suite 873 passed, 1 skipped, 0 failed (856 before the round, 17 new in tests/test_gates_categories.py); `ackit validate docs --strict`: 212 documents, 0 errors, 0 warnings after `ackit index --bundle docs --write`; examples/small and examples/large strict 0 errors; `ackit migrate --bundle docs --dry-run`: nothing to migrate. Task: T-027, see its "Review fixes (round 5)".
