---
type: feature-stage
title: 'Test-Plan: Modules, basic tasks and boards'
status: signed-off
feature: F-006
stage: test-plan
generated:
  by: ackit/1.4.0
  at: '2026-11-27T14:45:41Z'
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

## Cases

Every new rule has a test that makes it fire and one that shows a valid document passes (kit rule
`spec-registry-tests-agree`). Per design decision:

- D1: an unmapped status and a closed status without `evidence` fire ACF046; a project's own set is used for a task in
  that project and the bundle set for the rest; an unknown project fires ACF047 with a `projects` block and with a
  registry, and nothing fires without either.
- D2: with the gate on, a move to `in-review` with a failing hand-off gate is refused and the file is unchanged; with
  the gate off it is allowed; `verify --status` refuses an illegal transition.
- D3: `--note` is written; no `note` key without it; earlier entries unchanged.
- D4: a folder module and a one-file module both resolve to `M-<slug>`; a `module-part` with an unknown module or part
  fails; a changes entry with a bad kind, missing labels or out of date order fires ACF048.
- D5: a missing parent, a parent of another type, a loop and a chain deeper than `max_depth` each fire ACF049.
- D6: a task without `feature` validates; `tracker_refs` with an empty key fires ACF034; `ackit new task` writes the
  assignee from `$ACKIT_AUTHOR`; `task for-branch` exits 0 with a match and 1 without.
- D7: a Known bullet without a source, a hedge word, an Unknown without `find:` or `blocking:`, and an empty
  Limitations past draft each fire their rule; the start gate fails on a blocking unknown of the item or its module.
- D8: a task closed as done without passing evidence or a human waiver fires ACF054; an agent-signed waiver fires it;
  a task naming a module without a changes entry or knowledge capture fires ACF055; items closed before `migrated.at`
  do not fire.
- D9: board counts done, started and touched moves in a fixed period from dated history, counts undated apart, and
  filters by assignee, module with sub-modules, and project; backlog lists open tasks with the last note; module show
  lists sub-modules and linked documents; all with `--json`.
- D10 and D11: no `epic` in the registry; a 1.4 bundle fails ACF014 naming migrate; `ackit migrate` on a copy of a
  1.4 bundle with epics gives a bundle that validates (bar the K/U/L content left for a person), a second run changes
  nothing, `--dry-run` writes nothing, `--history-dates` dates matching entries and keeps the rest plain; the git tool
  dates a throwaway repository's statuses.
- D12: each role's prompt for a task naming a module shows the module's limitations and the duties.
- Whole: the full suite passes; the leakage test passes; `ackit validate docs --strict` reports 0 and 0 on the
  migrated kit bundle; the network tripwire still passes.

## Environments

Linux, Python of the clone's `.venv` (`.venv/bin/python -m pytest`); no network, no git in the core. The git history
tool is tested against a throwaway repository made in a temporary folder.
