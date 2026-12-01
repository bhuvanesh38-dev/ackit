---
type: task
id: T-037
title: 'Module template text: tests, defects, doc disagreements'
status: done
feature: F-007
points: 1
assignee: agent/claude
history:
- draft
- status: ready
  at: '2026-12-01T08:04:04Z'
  by: agent/claude
  note: 'F-007 T-037 template text: ready'
- status: in-progress
  at: '2026-12-01T08:04:04Z'
  by: agent/claude
  note: 'F-007 T-037 template text: started'
- status: in-review
  at: '2026-12-01T08:12:15Z'
  by: agent/claude
  note: 'F-007 T-037 template text: built, evidence EV-T-037-module-template-text'
- status: done
  at: '2026-12-01T08:49:29Z'
  by: agent/claude
  note: 'T-037 done: REV-T-036-039 approve; minor findings fixed (F-007 journal 2026-12-01)'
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

`module.md` template gains `## Tests` (a list of test paths); Limitations guidance says a known product defect is an issue (`I-...`) linked from Limitations; the `rules-and-traps` part gains `## Doc disagreements`, each entry linking an issue to fix the doc; the `environments` part guidance names per-environment configuration. Modules touched: `src/ackit/data/templates/module.md.j2`, `module-part-rules-and-traps.md.j2`, `module-part-environments.md.j2`, SPEC module section, DOC-TYPES.

## Acceptance criteria

- `ackit new module` and `ackit new module-part --set part=rules-and-traps` produce the new sections; the produced documents validate
- SPEC states the defect-as-issue rule in one sentence; full suite passes

## Known

- Templates: `src/ackit/data/templates/module.md.j2`, `src/ackit/data/templates/module-part-rules-and-traps.md.j2`
- Pilot findings that ask for these homes: F-006 journal, 2026-12-01 entry `owner answers to the open questions`

## Unknown

none

## Limitations

Guidance and sections only; no new rule checks a `## Tests` list, a link to an issue under Limitations or the entries under `## Doc disagreements`. The guidance sits in template comments, so it shows only to a person or agent that creates the document from the template.
