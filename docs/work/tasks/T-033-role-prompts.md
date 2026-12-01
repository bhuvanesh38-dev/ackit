---
type: task
id: T-033
title: Role prompts that drive the work
status: done
feature: F-006
points: 2
history:
- draft
- status: ready
  at: '2026-11-28T09:50:36Z'
  by: agent/claude
  note: 'T-033 role prompts: ready (tests and evidence EV-T-033)'
- status: in-progress
  at: '2026-11-28T09:50:37Z'
  by: agent/claude
  note: 'T-033 role prompts: in-progress (tests and evidence EV-T-033)'
- status: in-review
  at: '2026-11-28T09:50:37Z'
  by: agent/claude
  note: 'T-033 role prompts: in-review (tests and evidence EV-T-033)'
- status: done
  at: '2026-12-01T07:10:39Z'
  by: agent/claude
  note: T-033 done (built and reviewed; owner signed off 2026-12-01)
generated:
  by: ackit/1.4.0
  at: '2026-11-27T18:17:00Z'
---

## Goal

Design D12 (ADR-0033): the role prompts drive the work. `ackit prompt <role> --item <task>` shows, for each module the task names and for each of its sub-modules, the Limitations, the rules and traps (the `rules-and-traps` part, else a section of the module file) and the open unknowns, the blocking ones first. The developer, reviewer, tester and planner roles gain their duties from D12 as rules and checklist items, and every role prompt carries the rule that a fact is never stated without its source and that what was not checked goes under `Unknown`. Modules touched: `src/ackit/prompt.py` (`module_context`), `src/ackit/data/roles/_base.md.j2`, the rules, checklist and outputs of the developer, reviewer, tester and planner roles, SPEC section 7, `docs/CHANGELOG.md`, `tests/test_role_prompts_modules.py`.

## Acceptance criteria

- The prompt of a task that names a folder module shows that module and each sub-module (any depth) with its Limitations, its rules and traps and its open unknowns, a `[BLOCKING]` marker on a `blocking: yes` unknown, blocking ones first; a module with none of them says so; a module the task names that does not exist is left out and `--explain` says so
- The rules and traps come from the module's `rules-and-traps` part, else from a `Rules and traps` section of the module file
- Every kit role prompt carries the line that a fact is never stated without its source and that unchecked claims go under `Unknown`
- Developer: evidence record for every claim, a changes entry per named module or a `## Knowledge capture` at hand-off, no start while a blocking unknown remains; reviewer and tester: evidence against the acceptance criteria, the sources of new `Known` facts, the module update; planner: the task with modules, acceptance criteria and Known/Unknown/Limitations, and the start gate before code
- Checklist items keep the `- [ ] **ID-NN**` form with consecutive numbers; ACF030 still passes for every kit role; `--budget` still fits and keeps the unknowns
- The full suite and `ackit validate docs --strict` pass

## Review fixes (round 4)

Fourth review (REV-T-033 findings 1, 3, 4 and 5): a module the task names that is also a sub-module of another named module is shown once, with its body, whichever order they are named in (named modules first, then the sub-modules not named); a `Rules and traps` section of the module file is shown once, under that label, and dropped from the body; the start gate reads the blocking unknowns of the named modules' whole subtree, bounded by `trees.max_depth` (developer rule 9 and DEV-11 stand as written); the `outputs.md` row says level 2 in a `changes` part and level 3 under a one-file `## Changes`; `none known` is hidden as in `module show`. Not changed: `--budget` still trims bodies only. Tests: `tests/test_review_fixes_round4.py`.

## Known

- D12 lists the duties per role: `docs/work/features/F-006-modules-tasks-and-boards/02-design.md`
- The roles, their parts and the checklist form `- [ ] **ID-NN**` are defined and checked (ACF030) in `src/ackit/roles.py`
- The module context is built in `src/ackit/prompt.py` (`module_context`) and rendered in `src/ackit/data/roles/_base.md.j2`
- The sub-modules of a module are read from `parent` by `views.subtree`: `src/ackit/views.py`
- The prompts for a fixture task that names a folder module with a sub-module are tested: `tests/test_role_prompts_modules.py`, EV-T-033-role-prompts

## Unknown

- Whether the security and support roles should name the module duties too, find: ask the owner at the review of T-033, blocking: no

## Limitations

The universal source rule is one line in the shared template; the roles other than developer, reviewer, tester and planner gain no module duties of their own. A module body is still shown in full (trimmed by `--budget`), so a module's own sections appear twice in the prompt for the named module (not for sub-modules). Whether a role follows its prompt is not checked by the kit.
