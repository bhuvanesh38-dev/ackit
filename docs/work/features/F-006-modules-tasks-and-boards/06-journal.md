---
type: journal
title: 'Journal: Modules, basic tasks and boards'
status: draft
about: F-006
generated:
  by: ackit/1.4.0
  at: '2026-11-27T14:45:41Z'
---

# Journal: Modules, basic tasks and boards

Append-only. Newest entry first. Never edit a past entry; correct it with a new one. Kinds: decision, correction, finding, note.

## 2026-12-01 - decision: owner answers to the open questions

The owner's words: "all go with your suggestions. but the 2.0 version should be adopted by others who follow this. so do prepare plan 1st fully test the 2.0 then adapt with others". The suggestions put to the owner, now decisions:

- 02-design 1: no `on-hold` in the core `work` set; a project adds it to its own set.
- 02-design 2: one `project` per item, not a list.
- 02-design 3: module parts are the type `module-part`; a one-file module keeps them as sections of the same names.
- 02-design 4: items closed before the migration are exempt, not rewritten.
- 02-design 5: the status gate's default `on` is `[in-review, done]`; a project overrides it with `status_gate.on`.
- 02-design 6: `tools/history-from-git.py` stays in the repository, outside the package (ADR-0016).
- 02-design 7: gates and rules read categories and transitions (confirmed).
- Boards and backlogs list tasks and issues, not features, for now.
- Module duties: the support role gets them (it reads Limitations, `rules-and-traps` and blocking unknowns of the modules a ticket names); security later.
- A lone `none` or `none known` under Known or Unknown is allowed; an empty section stays an error.
- The start gate looks for blocking unknowns down to `max_depth - 1` levels of sub-modules.
- Dot files count as sources.
- Template changes from the pilots: each part carries its own sourced Known facts and `module.md` keeps cross-cutting ones; a known product defect is an issue (`I-…`) that the module's Limitations links; `path_exclude` is added; tests are a list in `module.md`, per-environment configuration goes to the `environments` part, and doc-versus-code disagreements go to `rules-and-traps` with an issue to fix the doc.
- Before publishing: a consumer product name in README, SPEC and `registry.py` becomes "an orchestrator" (ADR-0014 to ADR-0018 stay as written); the version becomes 2.0.0.
- `~/.venvs/ackit` is not pointed at this clone yet.
- Order: a plan first (F-007), then a full test of 2.0, then adoption by others.

Also decided: the kit's development context lives in this repository only. Material taken from private code is kept in `.local/`, which git ignores, because this repository is public.

## 2026-12-01 - note: owner signed off; tasks moved to done

The owner ran, as human:kit-owner: stages 01 to 05 signed off, task sign-off on T-025, T-027, T-028, T-029, T-031, T-032 and T-034, and ADR-0022 to ADR-0033 accepted. On the owner's word ("you can move it correct?"), the agent (agent/claude) then moved T-024 to T-034 to `done` and I-004 to `done`. Three things surfaced. (1) T-029 and T-030 closed with only a `partial` test-evidence record (the partial was the kit's own bundle before the migration record, not the code), so ACF054 fired; new records `EV-T-029-known-unknown-limitations-rerun` and `EV-T-030-evidence-at-close-and-capture-rerun` give a `pass` from a rerun on 2026-12-01, and the first records are left as written. (2) I-004 closed with no review naming it; `REV-T-024` reviewed its fix (title and acceptance criteria), so its `item` became `[T-024, I-004]`. (3) `tests/test_review_fixes_round4.py` assumed no F-006 item was closed; it now leaves out F-006 work by `feature` and I-004 by id, and checks that they are not exempt. Full suite 882 passed, 1 skipped; `ackit validate docs --strict` 214 documents 0/0; both examples 0/0. The feature F-006 itself is still `draft`.

## 2026-11-28 - correction: validation rules read categories too

The round 5 entry left ACF027, ACF032 and the large-feature stage order on status names and listed them for the owner. They now read the document's resolved status set (`statuses.set_for`), so a project with renamed statuses (`todo, doing, qa, shipped, dropped`) no longer escapes them. Helpers in `src/ackit/statuses.py` (the hand-off helpers moved there from `gates.py`, which re-exports them): `left_initial` (any status but the set's `initial`, a closed status with `evidence: none`, or a pause status), `is_pause` (an `in-progress` category status that `handoff_status_ok` refuses: core `blocked`), `finishing` (closed with `evidence: required`, or a direct transition into one: core `in-review`, `done`). ACF027 (points above `auto_start_max`, and a small feature) fires on `left_initial`; ACF032 on `left_initial` and not closed and not `finishing` (core: `ready`, `in-progress`; `in-review`, `done`, `blocked` stay allowed as before); the stage order reads `left_initial` for "started" and `finishing` for "needs test-plan". Reading narrowly: a pause is detected by the hand-off rule, not by a name, so a custom pause status that can reach a closed status is not exempt; the ACF032 message text is unchanged (it still says draft, blocked or cancelled) because the guard baseline test pins it. Also converted: the ACF012 done-requirements test (`status == done` became closed with `evidence: required`). Left on names, as data and not lifecycle logic: `PAST_DRAFT_OFF` (the statuses at which any document type may have an empty Limitations section, across all sets), the `accepted` decision in `prompt.py`, `stable` rules in the gate, `signed-off` stages, and the OKF status map in `okf.py`.

## 2026-11-28 - correction: gates read categories and transitions

The earlier decision of this day ("gates keep status names, boards read the category") is replaced. It was taken so that `blocked` (in-progress category) could not pass a hand-off, but it broke project-defined statuses: with a project set `draft, ready, in-progress, qa, done, cancelled` and `status_gate.on: [qa, done]`, `in-progress -> qa` passed and `qa -> done` was refused for ever (REV-F-006 finding 1), which defeats owner round 2 decision 1 and acceptance criterion 4. The owner then decided that each project defines its own statuses mapped to open, in-progress and closed, so no gate may test a status name. Rules now (`src/ackit/gates.py`, from `statuses.set_for`): the start gate passes the `in-progress` category, or `open` with a legal transition into an `in-progress` status (a planner may also start the set's initial status); the hand-off gate passes an `in-progress` status that has a legal transition into a closed status with `evidence: required`, into a status of the effective `status_gate.on`, or into another `in-progress` status that moves straight into such a closed status; a dependency is done when closed with `evidence: required`. The category alone is not the test, so `blocked` (it only returns to `in-progress`) and an `on-hold` of that shape still fail a hand-off, while the core set gives the same results as before. Open question 7 of 02-design is resolved by category + transitions; SPEC sections 6 and 10, ADR-0022 and the CHANGELOG say so. Status names that remain in `validate.py` are not gates: ACF032 and ACF027 (points limits on `ready` and later statuses, a size rule on the core ordering) and the feature stage order for a large feature (`signed-off` belongs to the stage set); they are left as written and listed for the owner. Other round 5 fixes from REV-F-006: a warning block after `ackit status` into a closed status, `ackit new module` id default and pattern, session `author`, the rule message in the hand-off scoped-validation failure, `limitations: (empty)`, and the sibling product name removed from ADR-0023, 0024, 0027, 0031 and 0032.

## 2026-11-28 - decision: gates keep status names, boards read the category

D1 said that gates, boards and backlogs all read the category and never the name. The build did not do that for gates: the start gate tests the status names `ready` and `in-progress` and the hand-off gate `in-progress` and `in-review` (`src/ackit/gates.py`). Decision: keep the gate code on names, because a category test would let `blocked` (category in-progress) pass a hand-off. `02-design.md` was edited (it is a draft stage): D1 now says "boards and backlogs read the category; gates keep explicit status names (ADR-0022)", and the choice is open question 7 for the owner. SPEC and ADR-0022 already state the status names.

## 2026-11-28 - decision: a consumer's fix is not part of F-006

The owner decided, as recorded in the handoff of 2026-11-27 (evening), that changing a consumer of the kit comes later. A consumer that reads plain history entries or requires `feature` on a task breaks until it changes; ADOPTION (section 11) lists those breaks as facts. No change to the kit is made for it in F-006.

## 2026-11-28 - note: T-024 to T-034 built; what is pending for the owner

All eleven tasks are built in the working tree and nothing is committed: T-024 history `note`; T-025 categories, projects, `statuses.set_for`, ACF046, ACF047; T-026 the status gate and `verify --status` checking transitions; T-027 module hub and parts, ACF048; T-028 trees, task fields, `task for-branch`, ACF049; T-029 Known, Unknown, Limitations, ACF050 to ACF053; T-030 evidence at close and knowledge capture, ACF054, ACF055; T-031 `module show`, `board`, `backlog`; T-032 epic removed, ACF 2.0, `ackit migrate`, the history tool; T-033 role prompts; T-034 ADR-0022 to ADR-0033 (all `proposed`), SPEC as one 2.0 document, the user documents, and the T-032 review fixes. New rule codes ACF046 to ACF055 each have a SPEC row, a `RULE_TEXT` entry and a test, and `tests/test_spec_agree.py` now keeps those lists equal. Tasks above 2 points (T-025, T-027, T-028, T-029, T-031, T-032, T-034, which need the owner's `signoff`) and every stage and ADR stay `draft` or `proposed`: no sign-off, waiver or acceptance was written by an agent. The owner's instruction for this task also says that changing a consumer that reads plain history entries or requires `feature` on a task comes later; until then the kit does not guard it and ADOPTION (section 11) lists the breaks as facts.

Pending for the owner: accept, change or reject ADR-0022 to ADR-0033; sign off the stages and the tasks above 2 points; the six open questions at the end of 02-design; whether the importer should carry the root `migrated` record through an OKF import (today a documented limit, docs/INTEROP.md); what to do with the dates the history tool wrote on the one-commit clone (finding 5 of REV-T-032, publish dates and not close dates); the three reviews that arrived while T-034 was built (REV-T-031 approve with minor findings 1 to 6, REV-T-033 approve with minor findings 1 to 5, REV-round3-fixes changes-requested) and a later fix round for their findings, among them the major finding 1 of REV-round3-fixes (the history tool follows a copied file with `git log --follow`, so one `draft` date in the kit's own bundle is wrong), the status moves of tasks whose evidence says pass, and the code and wording gaps they list (SPEC and gates differ on whether gates read the category: the gates test the status names `ready`, `in-progress`, `in-review` and `done`); changing a consumer that reads plain history entries or requires `feature` (ADOPTION, section 11); then commit, a release, and the migration of the other bundles on their owners' word.

## 2026-11-28 - finding: second pilot module (a large one, with sub-modules)

A large module was written as a parent and four sub-modules (27 documents, depth 2). It
confirms most first-pilot findings and adds: the parent holds only what no child owns, and the per-environment matrix
lives in the parent only; a parent should show its children's open unknowns and limitations (the module show command,
D9, computes this); a change history taken from file paths fails where one concern spreads over shared files, so
cross-child change entries go in the parent; a concern can differ from its package, so `path` needs an exclude or a
file list besides directories; ids `M-<folder>` need folder names unique across the tree (ACF009 already enforces
unique ids). Template changes beyond the `path` list are left for the owner to decide after reading both pilots.

## 2026-11-28 - finding: first pilot module (a small one) against the template

A real module was written to the D4 and D7 template by an agent from code and existing notes
(outside this repository). Findings fed back: `path` must accept a list (the module spans two packages and part of a
third class), taken into D4 now. Left for the owner after the second pilot: whether parts carry their own sourced
Known bullets so `module.md` keeps only cross-cutting facts; whether known product defects need a home apart from
`Limitations` (limits of the document); where tests, per-environment configuration and doc-versus-code disagreements
live. The rest of the template fitted (nine documents, 38 to 169 lines each).

## 2026-11-27 - decision: build before the analysis sign-off, on the owner's word

The owner wrote (verbatim, 2026-11-27, while the analysis was still unsigned): "Proceed fully am going out do implement
all this based on the things we discussed. do test and do it properly and fully.use sub agent if needed". The rest of
the feature is therefore designed, planned and built in one go, against the owner decisions of rounds 1 to 3 and the
handoff of 2026-11-27. This is not a sign-off: every stage stays `draft`, every new decision record stays `proposed`,
and no `human:` verification or sign-off is written by an agent. Open questions the analysis leaves are answered with
the narrowest reading and listed in 02-design, "Open questions for the owner", for confirmation. The working copy is
a clone of the published repository on branch `f-006-modules-tasks-boards`; nothing is committed or pushed.

## 2026-11-27 - decision: round 3 answers and the module template

Trees are checked with a depth limit; closed statuses are defined by the project, each saying whether it needs
evidence; the assignee is the current user (set by the adopter as the actor); the hedge-word list is kept. The module
template gives each fact one home: module, architecture, flows, interfaces, data, dependencies, environments, rules and
traps, changes. "Pages" as a UI document is replaced by interfaces (all entry points). Change design stays in the task;
the module keeps current truth per environment plus a dated change log with version and environment.

## 2026-11-27 - decision: round 2 answers from the owner

Three base statuses (open, in-progress, closed) that each project extends; one generic term, project (a repository or a
group of them); `ackit init` keeps drafting modules; sub-tasks and sub-modules; dated backlogs per module and per
person, linked to task and reason; ACF 2.0 only, every bundle and module rewritten, no compatibility mode; a standard
module template (module, pages, flows, dependencies, api, data, rules and traps) piloted on one real module; the kit is
published from the owner's GitHub and adopted here. Earlier analysis text that differs is replaced by this.

## 2026-11-27 - decision: finish this feature, then run real work on it

The owner keeps this plan and adds the role prompts that drive work, a branch-to-task link for a pre-push check, and
evidence that points at proof stored elsewhere. Order: finish the kit (this feature), then a one-month trial on real
code-base work, measured, with a keep / shrink / drop decision at the end. Finding: the two real bundles were documented
after the work, not driven by the kit (tasks left in draft, evidence outside the bundle).

## 2026-11-27 - finding: the spec-per-module pattern already failed once in practice

In real use, module specifications were not updated after they were written, no change was ever merged back into
them, and the surrounding workflow was dropped as unused. Updating module knowledge must be part of finishing
a task and checked, not a separate step. This raises the weight of rule 6 (knowledge capture at done).

## 2026-11-27 - correction: analysis rewritten after deeper research

The first research round used search snippets only. A second round read the documentation of project-management tools
(Azure Boards, Jira, Linear, GitHub), knowledge tools (Notion, Obsidian, Logseq) and in-repository agent tools
(Backlog.md, Taskmaster, Spec Kit, Kiro, OpenSpec, Conductor, BMAD, git-bug). The analysis was rewritten from scratch:
epic and module are different axes (delivery versus structure) and cannot be linked; removing epic is confirmed; status
categories, tool-set dates, computed hubs and knowledge capture into the module on finish are added. One term,
"repository", replaces "project". Earlier entries stand as written.

## 2026-11-27 - finding: research for the overall plan

Kit impact map, consumer survey and published practice (details in 01-analysis, Findings). Removing epic is a major
version (CHANGELOG 1.0.0 promised the type names). Making feature optional stops a consumer whose schema check requires it until that check changes. The I-004 history shape breaks a consumer that reads plain statuses. `ackit init` drafts modules, against the
owner's answer. Trackers fit every method with fixed status categories; the plan adopts that. The analysis now carries
a step plan (0: I-004; 1: ACF 1.5 additive; 2: ACF 2.0 breaking; 3: skills and adoption) and 7 open questions.

## 2026-11-27 - decision: answers to the analysis questions

"Project" means the repository a bundle serves. Epic is removed from the kit entirely; feature stays optional. The board
user is the task's assignee. Only a person may give the reason for done without test evidence. One shared bundle serves
many repositories. Modules are defined by a person. `ackit status` records date and actor now, as issue I-004.

## 2026-11-27 - decision: scope set by the kit owner

The module becomes the overall unit: it stands for a real code module, with sub-modules, and gathers everything about it.
Release, sprint and epic are out of this feature; work is one basic task that fits agile, kanban and waterfall and can be
linked or extended. The gate-checked status move is turned on per project. A task needs test evidence before done, or a
recorded valid reason. Boards are per user, per module and per repository over the last week, the last month or a custom
range. The feature was renamed from "Optional planning records and enforced execution capture"; the draft epic E-004 was
removed.

## 2026-11-27 - finding: trial of ackit 1.4.0

A task moved to done while its hand-off gate failed, and validate did not flag it. The index lists tasks without status.
History entries carry no date or actor, though the validator already accepts mapping entries.

## 2026-11-27 - note: journal started

Created for F-006.
