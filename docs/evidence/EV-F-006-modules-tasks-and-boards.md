---
type: test-evidence
title: 'Evidence for F-006: modules, basic tasks and boards'
item: F-006
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T14:30:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q
ackit validate docs --strict
ackit validate examples/small/context --strict
ackit validate examples/large/context --strict
```

## Results

Every task of F-006 is done, each with its own passing evidence:

- T-024: [EV-T-024-history-note](EV-T-024-history-note.md)
- T-025: [EV-T-025-status-categories-and-projects](EV-T-025-status-categories-and-projects.md)
- T-026: [EV-T-026-status-gate](EV-T-026-status-gate.md)
- T-027: [EV-T-027-module-hub-and-parts](EV-T-027-module-hub-and-parts.md)
- T-028: [EV-T-028-trees-and-task-fields](EV-T-028-trees-and-task-fields.md)
- T-029: [EV-T-029-known-unknown-limitations-rerun](EV-T-029-known-unknown-limitations-rerun.md), [EV-T-029-known-unknown-limitations](EV-T-029-known-unknown-limitations.md)
- T-030: [EV-T-030-evidence-at-close-and-capture-rerun](EV-T-030-evidence-at-close-and-capture-rerun.md), [EV-T-030-evidence-at-close-and-capture](EV-T-030-evidence-at-close-and-capture.md)
- T-031: [EV-T-031-module-show-board-backlog](EV-T-031-module-show-board-backlog.md)
- T-032: [EV-T-032-remove-epic-and-migrate](EV-T-032-remove-epic-and-migrate.md)
- T-033: [EV-T-033-role-prompts](EV-T-033-role-prompts.md)
- T-034: [EV-T-034-spec-docs-and-kit-migration](EV-T-034-spec-docs-and-kit-migration.md)

The F-006 work was then exercised again as part of the ACF 2.0 release (F-007): the migration rehearsals ([EV-T-040](EV-T-040-migration-rehearsals.md)), the clean install and smoke run, and the release reviews.

- The full suite in the working repository: 1050 passed, 1 skipped. `ackit validate docs --strict`, `examples/small/context` (16) and `examples/large/context` (27), each strict: 0 errors, 0 warnings.
- The final wheel installed (not editable) in `python:3.12-slim` and `python:3.13-slim`: `SMOKE OK: 170 commands` and 1050 passed, 1 skipped in each ([EV-T-041](EV-T-041-clean-install-smoke.md), note after the final release review).

## Coverage

Feature-level summary: the acceptance criteria of F-006 are covered by the task evidence listed above; this record adds no new test. The review findings of F-006 are rechecked separately (see the F-006 recheck review).
