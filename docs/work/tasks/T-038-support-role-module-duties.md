---
type: task
id: T-038
title: Support role module duties
status: done
feature: F-007
points: 1
assignee: agent/claude
history:
- draft
- status: ready
  at: '2026-12-01T08:12:19Z'
  by: agent/claude
  note: 'F-007 T-038 support duties: ready'
- status: in-progress
  at: '2026-12-01T08:12:19Z'
  by: agent/claude
  note: 'F-007 T-038 support duties: started'
- status: in-review
  at: '2026-12-01T08:19:29Z'
  by: agent/claude
  note: 'F-007 T-038 support duties: built, evidence EV-T-038-support-role-module-duties'
- status: done
  at: '2026-12-01T08:49:30Z'
  by: agent/claude
  note: 'T-038 done: REV-T-036-039 approve; minor findings fixed (F-007 journal 2026-12-01)'
generated:
  by: ackit/1.4.0
  at: '2026-12-01T07:55:13Z'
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

The support role prompt gains module duties: read Limitations, `rules-and-traps` and blocking unknowns of the modules a ticket names; say when a ticket shows a module doc is wrong. Modules touched: `src/ackit/data/roles/support/`, `tests/test_role_prompts_modules.py`.

## Acceptance criteria

- `ackit prompt support --item <ticket naming a module>` includes that module's Limitations, traps and unknowns, and the duties text
- The role test covers support; full suite passes

## Known

- Support role files: `src/ackit/data/roles/support/prompt.md.j2`, `src/ackit/data/roles/support/rules.md`
- Module duties for other roles were added in T-033

## Unknown

none

## Limitations

The security role gets no module duties (owner, 2026-12-01: later). The duties are prompt text and checklist items: nothing checks that a support resolution mentions a limit or trap, or that an issue was raised for a wrong module document.
