---
type: feature-stage
title: 'Tasks: Modules, basic tasks and boards'
status: signed-off
feature: F-006
stage: tasks
generated:
  by: agent/claude-opus-5-5
  at: '2026-11-27T18:20:00Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:05:56Z'
history:
- draft
- status: signed-off
  at: '2026-12-01T07:05:56Z'
  by: human:kit-owner
signoff:
  by: human:kit-owner
  at: '2026-12-01T07:05:56Z'
---

## Tasks

| Task | Points | Depends on | Summary |
|---|---|---|---|
| [T-024](/work/tasks/T-024-history-note-and-i004.md) | 1 | none | history `note`, finish I-004 |
| [T-025](/work/tasks/T-025-status-categories-and-projects.md) | 3 | T-024 | categories, projects, resolver, ACF046, ACF047 |
| [T-026](/work/tasks/T-026-status-gate.md) | 2 | T-025 | status gate, verify checks transitions |
| [T-027](/work/tasks/T-027-module-hub-and-parts.md) | 3 | T-025 | module fields, folder modules, parts, ACF048 |
| [T-028](/work/tasks/T-028-trees-and-task-fields.md) | 3 | T-027 | trees ACF049, task fields, task for-branch |
| [T-029](/work/tasks/T-029-known-unknown-limitations.md) | 3 | T-027 | ACF050 to ACF053, gate checks |
| [T-030](/work/tasks/T-030-evidence-at-close-and-capture.md) | 2 | T-025, T-027 | ACF054, ACF055 |
| [T-031](/work/tasks/T-031-module-show-board-backlog.md) | 3 | T-028 | module show, board, backlog |
| [T-032](/work/tasks/T-032-remove-epic-and-migrate.md) | 5 | T-024 to T-031 | remove epic, 2.0, migrate, git history tool |
| [T-033](/work/tasks/T-033-role-prompts.md) | 2 | T-029, T-030 | role prompts |
| [T-034](/work/tasks/T-034-spec-docs-and-kit-migration.md) | 3 | all | SPEC and docs, ADRs, the kit bundle on 2.0 |

Tasks above 2 points need the owner's `signoff` before they leave `draft` (ACF027); they were built on the owner's
instruction of 2026-11-27 and stay `draft` until signed off.
