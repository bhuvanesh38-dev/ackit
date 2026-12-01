---
type: task
id: T-039
title: 'Release text: orchestrator name and version 2.0.0'
status: done
feature: F-007
points: 1
assignee: agent/claude
history:
- draft
- status: ready
  at: '2026-12-01T08:19:30Z'
  by: agent/claude
  note: 'F-007 T-039 release text: ready'
- status: in-progress
  at: '2026-12-01T08:19:31Z'
  by: agent/claude
  note: 'F-007 T-039 release text: started'
- status: in-review
  at: '2026-12-01T08:35:29Z'
  by: agent/claude
  note: 'F-007 T-039 release text: built, evidence EV-T-039-release-text-and-version'
- status: done
  at: '2026-12-01T08:49:30Z'
  by: agent/claude
  note: 'T-039 done: REV-T-036-039 approve; minor findings fixed (F-007 journal 2026-12-01)'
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

README, SPEC and `src/ackit/registry.py` (lines 75, 338 and 18) say "an orchestrator" for any tool that runs agent jobs; the version becomes 2.0.0 (`pyproject.toml`, `src/ackit/__init__.py`), the CHANGELOG entry is dated, the examples are regenerated where `generated.by` prints the version. Modules touched: README, SPEC, `src/ackit/registry.py`, `pyproject.toml`, `src/ackit/__init__.py`, `docs/CHANGELOG.md`, examples.

## Acceptance criteria

- `ackit --version` prints 2.0.0; CHANGELOG has `## 2.0.0 - <date>`
- No tracked living-text file names a consumer product (checked with the local terms file)
- Full suite, kit strict and both examples strict pass

## Known

- Version before this task: `pyproject.toml:7` and `src/ackit/__init__.py:2` say 1.4.0
- Name mentions: checked: `git ls-files | xargs grep -il -P -f <terms file>` @ 2026-12-01 (about 80 files, most of them records; count from the search as run then, for the product name)
- The examples need no regeneration: their `generated.by` reads `ackit/0.1.0` and no test or rule requires the current version (checked: grep of `examples` for `ackit/` @ 2026-12-01)

## Unknown

none

## Limitations

The records, the integration guide and ADOPTION were reworded separately in T-044. The CHANGELOG has no line for T-035 (not built). `ackit.egg-info` in the working tree still carries 1.4.0 until the package is reinstalled or built. Not proven: a wheel built from the tree prints 2.0.0 after a clean install (F-007 plan step 7).
