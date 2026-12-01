---
type: review
title: 'Final review of F-006 (ACF 2.0): modules, basic tasks and boards'
item: F-006
role: reviewer
verdict: changes-requested
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T18:00:00Z'
---

## Scope

An independent read-only review of the whole of F-006 in the frozen copy (f1589f7 plus the uncommitted change), 2026-11-28, against the owner decisions (01-analysis rounds 2 and 3, the module template, Known/Unknown/Limitations), 06-journal, 02-design D1 to D12 and the feature acceptance criteria. Checks run: the full suite, strict validate of the kit's own bundle and both examples, `ackit migrate --dry-run` on the kit's bundle, a fresh-bundle walk-through of every command named in the brief, a migration of the 1.4 bundle of the previous commit (with its three epics), greps over the whole diff (modified and untracked files) for `human:` actors, sign-offs and waivers, product and host names and new subprocess or network imports, and path-traversal probes of `new`.

## Results

- `pytest -q`: 856 passed, 1 skipped, 0 failed (363 s).
- `ackit validate docs --strict`: 211 documents, 0 errors, 0 warnings. Examples strict: 25 and 16 documents, 0 errors.
- `ackit migrate --bundle docs --dry-run`: "already at ACF 2.0; nothing to migrate".
- Previous-commit docs bundle (155 documents, 71 errors under 2.0): `ackit migrate` gave 10 changes (5 features: epic to `tracker_refs`; 3 epics to `reference/epics/`; 1 task headings; index), then 155 documents, 0 errors; a second run changes nothing.
- No `human:` actor, signoff, verification or waiver was added to any document by this change (the `human:` lines in F-002 to F-004 are unchanged; the diff touches them only for `tracker_refs` and history). All ADR-0022 to ADR-0033 are `proposed`.
- No new `subprocess`, socket or network import in `src/ackit` (the two uses, `init.py` and `checks.py`, existed before). DOC-TYPES is compared with `ackit types --markdown` by `tests/test_support_types.py` (passes).

## Decision coverage

| Decision | Code | SPEC | Test | Status |
|---|---|---|---|---|
| R2.1 three base categories, project statuses | statuses.py, validate.py (ACF046) | 6 | test_status_categories | partial: boards and backlogs read the category; gates read status names (finding 1) |
| R2.2 one term `project` | statuses.py, validate.py (ACF047) | 4, 6 | test_status_categories | done |
| R2.3 init keeps drafting modules | init.py | 5 | test_init* | done (draft modules in the new template) |
| R2.4 sub-tasks and sub-modules | validate.py (ACF049) | 5 | test_trees_task_fields | done |
| R2.5 backlogs per module and person, dated, with reason | views.py, cli.py | 10 | test_views | done |
| R2.6 2.0 only, `migrate`, kit bundle migrated | migrate.py, tools/history-from-git.py | 13 | test_migrate, test_history_from_git | done for the kit; other bundles on their owners' word |
| R2.7 generic kit | no names in src or SPEC | all | leakage greps | done |
| R3.1 trees, depth limit, visited set | validate.py | 5 | test_trees_task_fields | done |
| R3.2 closed outcomes with evidence per status | statuses.py, validate.py (ACF046, ACF054) | 6 | test_knowledge_close | done (walk-through: `cancelled` closes with no evidence) |
| R3.3 module change history, per-environment | module parts, changes.py (ACF048) | 5 | test_module_hub | done |
| R3.4 assignee and actor from `--by` / `$ACKIT_AUTHOR` | scaffold.py, cli.py | 5 | test_status_note, test_trees_task_fields | done (walk-through: `--by bob` writes `assignee: bob`) |
| R3.5 hedge words kept | knowledge.py (ACF051) | 5 | test_knowledge_close | done |
| Module template (9 documents) | scaffold.py, templates | 5 | test_module_hub | done |
| Known/Unknown/Limitations, 7 layers | knowledge.py (ACF050 to ACF053), gates.py | 5, 10 | test_knowledge_close | partial: layer 6 (staleness against commits) is left to an adopter check, by design; prose under Unknown is reported |
| D1 / ADR-0022 | statuses.py `set_for` | 6 | test_status_categories | partial, see finding 1 |
| D2 / ADR-0023 status gate, verify bypass closed | gates.py, cli.py | 6, 10 | test_status_gate | done (walk-through: refused with output, file unchanged) |
| D3 / ADR-0024 history `note` | cli.py | 6 | test_status_note, test_i004 | done |
| D4 / ADR-0025 hub, parts | validate.py, scaffold.py | 5 | test_module_hub | done |
| D5 / ADR-0026 trees | validate.py | 5 | test_trees_task_fields | done |
| D6 / ADR-0027 basic task, `for-branch` | cli.py | 5 | test_trees_task_fields | done |
| D7 / ADR-0028 | knowledge.py, gates.py | 5, 10 | test_knowledge_close | done |
| D8 / ADR-0029 ACF054, ACF055 | validate.py | 5, 6 | test_knowledge_close | done (walk-through: ACF055 fires without a changes entry, clears with one) |
| D9 / ADR-0030 module show, board, backlog | views.py | 10 | test_views | done |
| D10 / ADR-0031 epic removed | registry, roles | 13 | test_migrate, test_examples | done |
| D11 / ADR-0032 migrate | migrate.py | 13 | test_migrate | done |
| D12 / ADR-0033 role prompts | prompt.py, roles | 7 | test_role_prompts_modules | done |
| Acceptance criteria 1 to 8 of feature.md | as above | | | met, with finding 1 against criterion 4 and 5 in combination |

Deviation recorded: gates on status names (journal 2026-11-28, open question 7 of 02-design). Unrecorded deviations: none found beyond finding 2.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | major | src/ackit/gates.py:88-137, SPEC section 6 and 10 | The headline combination (a project with its own statuses plus the status gate) does not work when the project renames `in-review`. Reproduced on a fresh bundle: a project set `draft, ready, in-progress, qa, done, cancelled` with `status_gate.on: [qa, done]`: moving `in-progress -> qa` passes once evidence and session exist, but `qa -> done` is refused for ever (`FAIL status: status is 'qa', need in-progress or in-review`). Owner round 2 decision 1 says gates read the base category; this is a recorded deviation (journal, open question 7) taken to stop `blocked` passing a hand-off, but the result is that a project cannot rename its review status and keep the gate, which round 2 decision 1 and the feature criterion 4 promise. SPEC section 6 only warns | Owner to decide: gate on the category plus an explicit excluded list, or a `gate_statuses` map per project, or accept and say it in the CHANGELOG "Breaking" and ADOPTION |
| 2 | minor | src/ackit/cli.py (`status`), validate.py ACF054/055 | A move to a closed status that needs evidence succeeds when the gate is off (or the project is not gated) and leaves the bundle with ACF054 or ACF055 errors (reproduced: done with no evidence, gate off: move written, validate 2 errors). Design D8 puts the check in validate, so this is as designed, but `ackit status` prints nothing about it | Print the ACF054/ACF055 result of the moved item after the move, or say it in SPEC |
| 3 | minor | src/ackit/scaffold.py (`new module`) | `ackit new module "X"` without `--set id=` writes `id: ''` and `validate` then fails ACF004; ADOPTION shows `--set id=M-core`, README does not. Also `--set id=M-../../q` is accepted and written (no file escape: the path comes from the slug, and `new module-part --set module=M-../../q` is refused by the id pattern; probed), but the module id pattern `^M-[a-z0-9][a-z0-9-]*$` is not applied to a module's own `id` | Derive `M-<slug>` when the id is not given; apply the pattern to a module's `id` |
| 4 | minor | pyproject.toml, src/ackit/__init__.py | `ackit --version` and `generated.by` of every new document say 1.4.0 while the format is 2.0 (the CHANGELOG says the package version is not bumped and no release is cut, so recorded) | Bump with the release |
| 5 | minor | src/ackit/scaffold.py (`new session`) | `ackit new session` writes `author: ''`; validate then fails ACF004 until a person edits it (the `--author` flag is for id ranges, so the obvious flag does not help). Probably older than F-006, not regressed here | Set the session author from `--by` / `$ACKIT_AUTHOR` |
| 6 | minor | docs/work/features/F-006-modules-tasks-and-boards/01-analysis.md, 03-plan.md, 06-journal.md, ADR-0023/24/27/31/32, EV-T-034, REV-T-032, REV-round3-fixes, docs/reference/epics/E-002 | One consumer product name (about 30 hits) appeared in added work records, ADRs and a converted epic. SPEC, README, CHANGELOG, DOC-TYPES, ADOPTION and `src/` have none (grep) | Accepted at the time; the ADRs are the part a published copy would carry, so reword them (done in T-044) |
| 7 | info | docs/ADOPTION.md:130-140 | The projects example gates `in-review` and `done` and keeps the core `work` set, so it works as written; the finding 1 case is not shown | Add one sentence once the owner decides finding 1 |
| 8 | info | module part, `ackit module show --with-sub` | A module with an empty (draft) `Limitations` section shows `limitations: none` without saying it is empty rather than `none known` | none |

## Walk-through (fresh bundle, /tmp)

Worked as written: `init --yes`; project with its own statuses (`cancelled`, evidence none) and the gate; folder module with parts (`flows`, `changes`) and a sub-module; task with `--by`, naming the module; start gate FAIL on a blocking unknown, PASS after it moved to `Known`; moves with notes; hand-off FAIL (no evidence, no session) with the file unchanged; evidence added; close; ACF055 without and none with a changes entry; `board --last week` (with `--mode done --group-by assignee`, `--json`), `backlog --person` and `--module --with-sub`, `module show --with-sub`, `prompt developer --item`, `task for-branch` (exit 0). Cancelled task with a module and no evidence: 0 errors (as designed).

Frictions: findings 1, 2, 3, 5 above; also the hand-off gate prints `scoped-validation` failures as a bare rule code (`ACF053 work/tasks/...`) without the message; `ackit new test-evidence` needs `--set item=... --set result=pass` (not in the README example).

## Safety

Network and no-git tripwires pass in the suite. No new git, subprocess, socket or network import in `src/ackit`; `tools/history-from-git.py` is outside the package. `new` writes only under the bundle (slug sanitised: `--slug ../../escape` wrote `T-004-escape.md` in the bundle). `migrate` rewrites files found by walking the bundle and moves epics to `reference/epics/` by the epic's file name; no probe escaped the bundle. No company, product, host or person names in `src`, SPEC, README, CHANGELOG, DOC-TYPES or ADOPTION. The only external URLs added are examples (`https://x/SHOP-2` in a test).

## Resolution

Lead, 2026-12-01: findings 1 to 5 were fixed in the later fix rounds; a separate read-only recheck on the final tree confirmed each one and accepted 6 to 8 ([REV-F-006-recheck](REV-F-006-recheck.md), approve).

Open: finding 1 (owner decision), findings 2, 3, 5 (small fixes), finding 4 (at release). Findings 6 to 8 accepted or informational. The record is not yet listed in `docs/index.md` (run `ackit index --write` when the owner takes it in).

## Verdict

changes-requested. The delivered 2.0 matches the owner decisions in every row but one, is coherent end to end, and the checks are green; finding 1 is a design decision for the owner (gates on names or on categories) that should be made before sign-off because it defeats project-defined statuses together with the gate. Findings 2, 3 and 5 are small and can be done in one round. If the owner accepts finding 1 as a limit, state it in the CHANGELOG "Breaking" and the verdict becomes approve.
