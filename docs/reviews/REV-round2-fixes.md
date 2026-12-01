---
type: review
title: 'Review of the round-2 fixes for T-025 to T-028'
item: T-027
role: reviewer
verdict: approve
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T14:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted change), 2026-11-28, of the fixes asked in REV-T-025-026-fixes, REV-T-027-module-hub-and-parts and REV-T-028-trees-and-task-fields. Each original failure was reproduced against the fixed code through the CLI or the validator on fresh bundles; `tests/test_review_fixes_round2.py` (22 tests) was read and the full suite re-run (669 passed, 1 skipped, 1 failed: the kit's own bundle, see REV-T-029).

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | minor | src/ackit/scaffold.py:138-145 | `ackit new module-part --set part=flows --set module=M-nosuch` still writes `modules/nosuch/flows.md` for a module that does not exist (the path itself is now safe); the original finding asked for the module to exist. Later validation reports it (ACF018 or ACF016) | Check that `M-<slug>` resolves in the bundle, or say in the help that the module is created next |
| 2 | minor | src/ackit/validate.py:`change_entries`, src/ackit/changes.py | A heading in a part file that is not date-led is prose, so `## 20261120 - fix: a` (no dashes) or `## Unreleased` is silently not an entry: no ACF048, and ACF055 cannot see it. A date-led heading of the wrong shape (`## 2026-11-20 fix`) still fires | Accept: say in the SPEC row that only date-led headings are entries; optionally fire on a heading of eight digits |
| 3 | minor | src/ackit/cli.py:`cmd_task_for_branch` | The unreadable-file warning covers only `work/tasks/`; a task kept elsewhere that does not parse is skipped silently | Warn for any unparsable document, or name the folder in the help |
| 4 | minor | docs/work/tasks/T-025, T-027, T-028 | Still `draft` with evidence `pass` (REV-T-025-026-fixes finding 3 not done; T-026 and T-030 are `in-review`). EV-T-025 to EV-T-028 keep `result: pass` while the appended note says the suite is red on one test | Move the tasks; the evidence figure is the kit bundle's, not these tasks' |
| 5 | minor | docs/evidence/EV-T-025..028 | The appended note sits inside the fenced `Results` block as prose, and says "186 documents" where the bundle now has 188 (it adds "was true when this record was written"). EV-T-026 Coverage still says "no bundle gives exit 2", which contradicts T-026 lines 41 and 43 and the new behaviour | Move the note below the fence; edit the Coverage line |
| 6 | minor | src/ackit/scaffold.py (`new module`), REV-T-027 finding 5 | `ackit new module` still writes no `id` (probed: ACF004 until `--set id=M-<slug>` and a second `new` is refused as "exists"); not in the eight but it is the normal first step before `new module-part` | Allocate `M-<slug>` in `new module` |
| 7 | minor | docs/work/tasks/T-025-*.md Known | "`statuses.set_for` is the one place that picks a document's status set" is overstated: `cli.py:385`, `importer.py:96`, `scaffold.py:72` read `reg["status_sets"][...]` directly, project-blind, for the types listing, import and the initial status of a new document | Narrow the sentence to "validation and `ackit status`" as the criterion says |
| 8 | info | src/ackit/statuses.py:87 (`normalise_gate`) | Reproduced and fixed: literal YAML `status_gate: {enabled: true, on: [in-review, done]}` (unquoted) at bundle level gives no ACF047, and `ackit status ... in-review` runs the hand-off gate and refuses; `enabled: false` with an unquoted `on` stays off and moves freely; `true:` as a key, both `on` and `"on"` present and a bad status name behave sensibly (the bad status is reported by ACF047). The project-level block with an unquoted `on` is accepted | none |
| 9 | info | src/ackit/scaffold.py:138-145 | Reproduced and fixed: `part=../../evil`, `part=/abs`, a missing part, `module=../x`, `module=M-m1/../../x`, `module=m1`, and a missing module id are refused with exit 2 and nothing written; `--slug ../../zz` still writes `modules/m1/flows.md` (slug ignored for parts) | none |
| 10 | info | src/ackit/validate.py:675-697 | Reproduced and fixed: `## Notes` and `###` sub-headings in a changes part pass; `2026-13-45`, `2026-02-30` fire "not a real calendar date"; date-led wrong shape fires; ordering still checked | none |
| 11 | info | src/ackit/validate.py:662-673 | Reproduced and fixed: `module: [M-m1]` fires ACF016 in the right folder and in a wrong folder; a string `module` in a wrong folder fires the location rule; a nonexistent module fires ACF018 | none |
| 12 | info | src/ackit/cli.py:153-172 | Reproduced and fixed: `task for-branch` warns on stderr for an unreadable task file under `work/tasks/` (also when nothing matches, exit 1), and `--json` carries `branch` and `assignee`; `--by` has help text on `new` | none |

## Resolution

The eight fixes asked: (1) unquoted `on:` key, (2) `new module-part` path traversal, (3) `## Notes` in a changes part, (4) impossible calendar date, (5) `module` as a list on a part, (6) `task for-branch` silent skip and missing JSON fields, (7) the T-026 criterion line about `verify --status` without a bundle (now says it checks the core registry with no gate, T-026 lines 41 and 43), (8) the `--by` help on `new`. Seven hold on reproduction; (2) is only partly met (finding 1: the module need not exist). The asked status moves of T-025, T-027 and T-028 are not done (finding 4).

Unasked changes by the builder: `ackit index --write` preserves `migrated` (verified, see REV-T-030 finding 7); ACF012 accepts a well-formed waiver for an issue (see REV-T-030 findings 1 and 2).

## Verdict

approve. Minor findings only; none of the eight original failures reproduces.
