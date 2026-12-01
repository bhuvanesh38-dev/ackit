---
type: task
id: T-036
title: Module path_exclude
status: done
feature: F-007
points: 2
assignee: agent/claude
history:
- draft
- status: ready
  at: '2026-12-01T07:56:05Z'
  by: agent/claude
  note: 'F-007 T-036 path_exclude: ready'
- status: in-progress
  at: '2026-12-01T07:56:05Z'
  by: agent/claude
  note: 'F-007 T-036 path_exclude: started'
- status: in-review
  at: '2026-12-01T08:04:00Z'
  by: agent/claude
  note: 'F-007 T-036 path_exclude: built, evidence EV-T-036-module-path-exclude'
- status: done
  at: '2026-12-01T08:49:29Z'
  by: agent/claude
  note: 'T-036 done: REV-T-036-039 approve; minor findings fixed (F-007 journal 2026-12-01)'
generated:
  by: ackit/1.4.0
  at: '2026-12-01T07:55:12Z'
---

<!-- ACF task: A unit of work, small enough for one agent session; usually under a feature, and it may have a parent task.
  writes: planner or developer | reviews: reviewer | signs off: reviewer
  update when: status changes
  rules:
  - Names the module(s) it touches.
  - `feature` is optional; `parent` (optional) is another task, within `trees.max_depth` and without a loop (ACF049).
  - `assignee` is the person or agent doing it; `branch` the work branch; `tracker_refs` a list of `{kind, key}` (ACF034).
  - Acceptance criteria are checkable.
  - `points` (optional) is in the configured scale; above `signoff_max` it is split before it is ready, above `auto_start_max` it needs `signoff`.
  - `runs` (optional) records each run: id, at, outcome, and optionally tokens, turns, commit, by.
  - `Known` bullets each carry a source and no hedge word; `Unknown` bullets each say `find:` and `blocking: yes|no`; `Limitations` is not empty past draft (ACF050 to ACF053). A `blocking: yes` unknown stops the start gate.
  - Closed with evidence required: a passing test-evidence for the task, or `evidence_waiver: {reason, by: human:<id>, at}` (ACF054); for each module it names, a changes entry whose Task label names it or a `## Knowledge capture` section (ACF055). Tasks closed before the bundle's migration are exempt.
-->

## Goal

A module may carry `path_exclude: [glob, ...]`; ACF029 checks its shape (a non-empty list of non-empty relative strings, no `..`), `ackit module show` prints it, SPEC and the module template describe it. ADR-0035 (proposed). Modules touched: `src/ackit/validate.py`, `src/ackit/views.py`, `src/ackit/data/types.yaml`, `src/ackit/data/templates/module.md.j2`, SPEC.

## Acceptance criteria

- `path_exclude` as a string, an empty list, a list with an empty or absolute string or one with `..` fails ACF029; a valid list passes
- `ackit module show` text and JSON include `path_exclude`
- ADR-0035 written as `proposed`; SPEC and template agree; full suite passes

## Known

- The `path` shape check is ACF029 at `src/ackit/validate.py:376`
- Module `path` is read only by the shape check and `module_show` (checked: grep of `src/ackit` for path readers @ 2026-12-01)

## Unknown

none

## Limitations

The kit runs no git, so no command uses `path_exclude` to select commits; adopter scripts may (ADR-0016). It checks only the shape of the list, not that a glob is valid or matches a file, and `tools/history-from-git.py` does not read module paths, so it does not apply the exclusion. ADR-0035 is `proposed` until the owner accepts it.
