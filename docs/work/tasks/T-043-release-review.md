---
type: task
id: T-043
title: Independent release review
status: done
feature: F-007
points: 2
assignee: agent/claude
history:
- draft
- status: ready
  at: '2026-12-01T10:00:56Z'
  by: agent/claude
  note: 'T-043 ready: T-035..T-042 built'
- status: in-progress
  at: '2026-12-01T10:00:56Z'
  by: agent/claude
  note: T-043 release review started on a frozen copy
- status: in-review
  at: '2026-12-01T13:32:03Z'
  by: agent/claude
  note: three review rounds; final round approve
- status: done
  at: '2026-12-01T13:32:03Z'
  by: agent/claude
  note: REV-F-007-release-final approve; findings resolved (EV-T-043)
generated:
  by: ackit/1.4.0
  at: '2026-12-01T07:55:15Z'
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

A separate read-only reviewer on a frozen copy reads the full diff from `f1589f7`, SPEC, ADOPTION and the rehearsal evidence; findings are fixed with tests and re-reviewed. Modules touched: review record, whatever the findings touch.

## Acceptance criteria

- A review record `REV-F-007-*` with a verdict; no open `blocking` finding after the re-review
- Full suite, kit strict and both examples strict pass after the fixes

## Known

- Base commit `f1589f7`: checked: `git log -1` @ 2026-12-01

## Unknown

none

## Limitations

Runs after T-035 to T-042.
