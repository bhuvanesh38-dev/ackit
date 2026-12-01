---
type: task
id: T-045
title: 'Module structure: brief intro and part boundaries'
status: done
feature: F-007
points: 3
assignee: agent/claude
history:
- draft
- status: ready
  at: '2026-12-01T11:51:32Z'
  by: agent/claude
  note: owner signed; design settled
- status: in-progress
  at: '2026-12-01T11:51:33Z'
  by: agent/claude
  note: start
- status: in-review
  at: '2026-12-01T12:40:33Z'
  by: agent/claude
  note: built; review approve (REV-T-045-module-structure); final wheel and containers pass (EV-T-045)
- status: done
  at: '2026-12-01T12:55:41Z'
  by: human:kit-owner
  note: reviewed
generated:
  by: ackit/2.0.0
  at: '2026-12-01T10:49:30Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T10:51:50Z'
signoff:
  by: human:kit-owner
  at: '2026-12-01T10:51:50Z'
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

A module reads as a short intro plus files that each own one clear responsibility: `module.md` opens with a brief intro and a map of its parts (one line per part: what it owns); every part states its boundary (what it covers and what it does not, naming the part that does); the kit defines each part's responsibility once. Templates, types, validation, SPEC, ADOPTION, the examples and the two local pilots follow it; existing modules are rewritten where needed. Modules touched: `src/ackit/data/types.yaml`, `src/ackit/data/templates/module*.md.j2`, `src/ackit/validate.py`, `src/ackit/views.py`, SPEC, ADOPTION, examples.

## Acceptance criteria

- `module.md` template: a brief intro section and a parts map; a part template: its fixed responsibility line and a boundary section (covers / not here -> other part)
- Each part's responsibility is defined once in the kit and is what the templates, SPEC and `module show` print
- Validation checks the new required sections (a missing intro, parts map or boundary is an error); a new `proposed` ADR records the design
- Both examples and the two local pilots are rewritten to the structure and validate strict 0/0
- Full suite passes; clean install smoke passes on the final wheel

## Known

- Owner decision: `docs/journals/f-007-journal.md`, entry `decision: owner, generic names in records and a clear module structure`
- Parts today: eight `module-part-*.md.j2` templates (checked: ls @ 2026-12-01)

## Unknown

none

## Limitations

The pilots stay local (`.local/`); public evidence gives counts only.
