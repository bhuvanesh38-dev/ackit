---
type: task
id: T-035
title: Parts state their own facts
status: done
feature: F-007
points: 3
assignee: agent/claude
history:
- draft
- status: ready
  at: '2026-12-01T09:05:01Z'
  by: agent/claude
  note: 'F-007 T-035 parts state their own facts: ready'
- status: in-progress
  at: '2026-12-01T09:05:02Z'
  by: agent/claude
  note: 'F-007 T-035 parts state their own facts: started'
- status: in-review
  at: '2026-12-01T09:16:48Z'
  by: agent/claude
  note: 'F-007 T-035 parts state their own facts: built, evidence EV-T-035-parts-state-their-own-facts'
- status: done
  at: '2026-12-01T09:46:18Z'
  by: agent/claude
  note: 'T-035 done: REV-T-035-040 approve; findings fixed (F-007 journal 2026-12-01)'
generated:
  by: ackit/1.4.0
  at: '2026-12-01T07:55:11Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T09:03:44Z'
signoff:
  by: human:kit-owner
  at: '2026-12-01T09:03:44Z'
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

Every `module-part` carries `## Known` and `## Unknown` (both required), checked by ACF050 to ACF052 as on a module; `module.md` guidance keeps only cross-cutting Known facts; `ackit module show` rolls up Unknown (blocking first) and Limitations of the module, its parts and its sub-modules. ADR-0034 (proposed). Modules touched: `src/ackit/validate.py`, `src/ackit/knowledge.py`, `src/ackit/views.py`, `src/ackit/data/types.yaml`, `src/ackit/data/templates/module-part-*.md.j2`, `module.md.j2`, SPEC, examples.

## Acceptance criteria

- A part without `## Known` fails; a part Known bullet without a source or `@ <commit or date>` fails ACF050; hedge words fail ACF051; an Unknown bullet without `find:`/`blocking:` fails ACF052
- `ackit module show <id> --with-sub` lists Unknown and Limitations of parts and sub-modules, blocking first, each with its document
- The start gate also stops on a `blocking: yes` unknown in a part of a module the task names
- ADR-0034 written as `proposed`; SPEC, DOC-TYPES and the templates agree (`tests/test_spec_agree.py`)
- Both examples updated and strict 0/0; full suite passes

## Known

- ACF050 to ACF052 are applied in `knowledge_rules`: `src/ackit/validate.py:722`
- `module_show` collects unknowns only from modules today: `src/ackit/views.py:123`
- The eight part templates are `src/ackit/data/templates/module-part-*.md.j2` (checked: ls @ 2026-12-01)
- Owner decision: F-006 journal, 2026-12-01 entry `owner answers to the open questions`

- The start gate reads sub-modules with `views.subtree(b, m.id, max_depth - 1)`; the parts of those modules are read from the same module-id set, so parts of sub-modules need no deeper walk (checked: `src/ackit/gates.py` start gate @ 2026-12-01)

## Unknown

none

## Limitations

The two local pilots are updated in a separate task (step 8). Neither example carries a `module-part` document (the large example's modules are single files), so neither changed. A part has no `Limitations` section, so the rollup lists Limitations only where a part happens to carry one; the limits of a description stay on the module. A 2.0 part written before this change fails ACF005 until it gets `## Known`. ADR-0034 is `proposed` until the owner accepts it.
