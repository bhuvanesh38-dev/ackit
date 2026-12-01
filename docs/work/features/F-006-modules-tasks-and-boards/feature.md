---
type: feature
id: F-006
title: Modules, basic tasks and boards
status: done
tier: large
history:
- draft
- status: ready
  at: '2026-12-01T17:59:59Z'
  by: human:kit-owner
  note: release
- status: in-progress
  at: '2026-12-01T17:59:59Z'
  by: human:kit-owner
  note: release
- status: in-review
  at: '2026-12-01T17:59:59Z'
  by: human:kit-owner
  note: release
- status: done
  at: '2026-12-01T18:00:00Z'
  by: human:kit-owner
  note: release
generated:
  by: ackit/1.4.0
  at: '2026-11-27T14:45:40Z'
---

## Goal

Make the kit a knowledge base organised by code module, with one basic task as its only work unit and a check that work
leaves its knowledge behind. A `module` stands for a real module of the code (with sub-modules) and is the hub where
everything about it is found. A `task` fits agile, kanban and waterfall; the team's tracker keeps planning (epics,
sprints, releases, dates). Boards show what moved, by assignee, module or project, over a date range. This ships
as ACF 2.0, a breaking release with no compatibility mode: a bundle below 2.0 moves once with `ackit migrate`.

## Acceptance criteria

- A module names its parent module and its project; the tree is checked (parent exists, same type, no cycle, within the depth limit).
- One read-only command shows everything about a module, with its sub-modules when asked.
- Every status belongs to one of three base categories (open, in-progress, closed); a project names its statuses freely and says which closed statuses need evidence.
- Every status move is recorded with its date and actor.
- With the status gate turned on for a project, a move to a configured status (review or done by default) is refused when the hand-off gate fails.
- A task reaches a closed status that requires evidence only with passing test evidence or a reason given by a person, and leaves a changes entry in each module it names (or says why not).
- `ackit board` shows work by assignee, module (with sub-modules) and project, for the last week, the last month or a
  custom range.
- `epic` is no longer a kit type (ACF 2.0), with a migration path (`ackit migrate`).

## Stages

Signed off in order: 01-analysis, 02-design, 03-plan, 04-tasks, 05-test-plan, 06-journal.
