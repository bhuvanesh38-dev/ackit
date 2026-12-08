---
type: reference
title: Changelog
description: Version history and the field rename map for consumers
status: draft
generated:
  by: ackit-dev/agent
  at: '2026-11-17T15:44:50Z'
---

# Changelog

## Unreleased

- `ackit close-out <feature>` (ADR-0037): folds a done feature's tasks, named issues, evidence, reviews and hand-offs into one journal entry and removes them; dry run by default, refuses every unsafe case.
- ACF058 (a done feature still has tasks in the tree) and ACF059 (a module document over `module_lint.max_lines`, default 200, or a run of `max_inventory_run`, default 8, file-only bullets), both warnings.
- Feature hand-off gate: new `module-record` check (every task is recorded in the module documents).
- `status_gate.skip_small`: a task at or below `points.auto_start_max` needs no hand-off gate.

## 2.0.0 - 2026-12-01 (F-006, F-007)

Format ACF 2.0. A major bump: the guarantee that a 1.0 to 1.4 bundle validates unchanged ends here. The package version is 2.0.0. The decisions are ADR-0022 to ADR-0036, all accepted; a bundle below 2.0 moves with `ackit migrate` (SPEC section 13, docs/ADOPTION.md).

### Breaking

- The start and hand-off gates, and the "dependency is done" test, no longer test the status names `ready`, `in-progress`, `in-review` and `done`: they read the category, `evidence` and `transitions` of the document's resolved status set (SPEC section 10, ADR-0022), so a project that renames its statuses keeps working gates. Core-set results are unchanged (`ready`, `in-progress`, `in-review` pass; `blocked` and `draft` do not). A `cancelled` dependency is not done. A gate failure for the scoped validation prints the rule message, not only the code.
- ACF027, ACF032 and the stage order of a large feature (ACF017) no longer test the status names `ready`, `in-progress`, `in-review` and `done`: they read the category, `evidence` and `transitions` of the document's resolved set (SPEC sections 6 and 9), through `statuses.left_initial`, `is_pause` and `finishing`. Core-set results are unchanged; the ACF012 done-requirements likewise apply to a feature or issue in any closed status whose `evidence` is `required`.
- `ackit status` into a closed status now prints the validation errors of the moved document (ACF054, ACF055 and others) as a warning block; the move is kept and the exit code stays 0. `ackit new module` defaults `id` to `M-<slug>` and refuses an id that does not match `^M-[a-z0-9][a-z0-9-]*$` (exit 2); `ackit new session` writes `author` from `--by` or `$ACKIT_AUTHOR`; `module show` prints `limitations: (empty)` for an empty draft section.

- A root index with `acf_version` below 2.0 fails ACF014 with a message that names `ackit migrate`. A value that is not `MAJOR.MINOR` numerics (`1.4.0`, `v1.4`, `abc`) is also an ACF014 error; `2` and `2.0` read as 2.0. `ackit init` writes `"2.0"`; `ackit index --write` keeps the version it finds, so only `ackit migrate` raises it.
- The `epic` type is removed: the registry entry, template, the `epic` reference on `feature`, the `children-done` completeness check of ACF012, the business-analyst ownership, and the SPEC, DOC-TYPES and example references. An epic of an external tracker is a `tracker_refs` entry `{kind: epic, key}`; a bundle that wants epic documents declares its own type under `types:` (ADR-0031).
- `module` sections are `Scope`, `Known`, `Unknown`, `Limitations`, `Owners` (1.4: Responsibility, Public surface, Dependencies, Owners); `task` requires `Known`, `Unknown`, `Limitations`. A 1.4 module or task fails ACF005 until `ackit migrate` adds the headings, and fails ACF053 past draft until a person fills `Limitations` (ADR-0025, ADR-0028).
- Rules ACF046 to ACF055 are errors from the start: every status set a work type uses must map its statuses to a `category` and its closed statuses to `evidence` (a bundle that replaces the `work` set must add the maps; the documented on-hold block does); a closed task or issue needs passing test evidence or a person's `evidence_waiver`; a closed task that names modules leaves a changes entry per module or a `## Knowledge capture` section. Items closed before `migrated.at` are exempt from the 2.0 work rules (ADR-0022, ADR-0029).
- `ackit verify --status` checks the transition table like `ackit status` and refuses an unknown type or an unparsable file; it no longer moves a status the table forbids (ADR-0023).
- `history` entries written by `ackit status` and `ackit verify --status` are mappings `{status, at, by, note}`; a consumer that reads each entry as a plain status string must read both shapes (ADR-0024).
- `feature` is optional on a task; a consumer that requires it must stop doing so (ADR-0027).
- The Python API `Bundle.status_set` is removed; `ackit.statuses.set_for(doc, config, registry)` is the one resolver of a document's status set.

### Fixed (final release review)

- `ackit migrate` writes `migrated.closed_without_history`: the ids of the closed tasks and issues that have no `history` (1.0 and 1.1 bundles closed items by hand). Those items are exempt from the 2.0 work rules while they stay closed and no `history` entry of them is dated at or after `migrated.at`; an item closed by hand after the migration is not exempt. `--dry-run`, `--json` and the text output report the list; `ackit index --write` keeps it.
- `ackit migrate` ends a failed write with a message and exit 2 (the root `index.md` is written last, so a rerun is safe), and lists a file it cannot parse as needing a person (exit 1) instead of skipping it.
- `ackit new module-part` refuses a one-file module (exit 2) and says to make it a folder module first.
- ACF054 counts only a `test-evidence` with `status: final`; a `draft` record no longer satisfies it.
- A wrongly shaped `types`, `status_sets`, `severity` or `agents_md_max_lines` in `ackit.yaml` is a validation error (ACF029, ACF046, ACF029, ACF013) and the default is used; it no longer raises a traceback.
- Documentation: install from the repository (the name `ackit` on PyPI belongs to another project); `tools/history-from-git.py` comes from the repository at the release tag; ADR status, role and type lists; a `Known` source that is a path is written in backticks.

### Added

- Status categories (`open`, `in-progress`, `closed`), `evidence` per closed status, `projects` (repositories, `status_sets`, `status_gate`) and `status_gate` (bundle level and per project): when enabled, `ackit status` and `ackit verify --status` run the hand-off gate before a move to a configured status and refuse it on failure. `ackit verify --bundle`. Rules ACF046, ACF047 (ADR-0022, ADR-0023).
- `ackit status --note "<why>"`; `--by` (default `$ACKIT_AUTHOR`); `ackit verify --status` records the same entry (ADR-0024).
- Module hub: a module may be a folder `modules/<slug>/module.md` (id `M-<slug>`) with parts of the new type `module-part` (`architecture`, `flows`, `interfaces`, `data`, `dependencies`, `environments`, `rules-and-traps`, `changes`; a template per part); optional `parent`, `project`, `layer`; `path` may be a list; `modules` is a reference on decision, rule, incident, ticket-resolution and test-evidence; ACF048 checks `changes` entries (ADR-0025).
- Trees: `parent` on a task (sub-task) and on a module (sub-module), within `trees: {max_depth: 5}`, without loops; ACF049 (ADR-0026).
- The basic task: optional `parent`, `assignee`, `project`, `branch`, `tracker_refs` (checked by ACF034), `evidence_waiver` as listed in SPEC section 4; `ackit new task|issue --by` writes `assignee`; `ackit task for-branch <branch> [--json]` finds the task of a branch (ADR-0027).
- Known, Unknown, Limitations: ACF050 (a source per `Known` bullet, and `@ <commit or date>` on a module), ACF051 (hedge words, `knowledge: {hedge_words}`), ACF052 (`find:` and `blocking: yes|no` per `Unknown` bullet), ACF053 (`Limitations` not empty past draft); the start gate fails on a blocking unknown on the item or a module it names, the hand-off gate fails on one on the item and warns on the others; one parser, `knowledge.py` (ADR-0028).
- Evidence or a person's reason at close, and knowledge capture: ACF054, ACF055; `test-evidence` may point at proof kept elsewhere through `sources` (ADR-0029).
- `ackit module show <M-id> [--with-sub] [--json]`, `ackit board` (`--assignee`, `--module [--with-sub]`, `--project`, `--last week|month` or `--since/--until`, `--mode done|started|touched`, `--group-by`, `--json`) and `ackit backlog (--module M [--with-sub] | --person P)`: read-only views computed from the bundle; moves without a date are counted apart as `undated: N` (ADR-0030).
- Role prompts that drive the work: the prompt of a task that names a module shows, for it and each sub-module, its Limitations, rules and traps and open unknowns (blocking first); every role carries the rule never to state a fact without its source; developer, reviewer, tester and planner gain duties and checklist items (DEV-11 to DEV-13, REV-12 to REV-14, TST-10 to TST-12, PLN-09 to PLN-11) (ADR-0033).
- `ackit migrate [--bundle B] [--history-dates FILE] [--dry-run] [--json]` (SPEC section 13): root index `acf_version` and `migrated: {from, at}`, `epic:` to `tracker_refs`, epic documents to `reference` documents under `reference/epics/` with their links, module `Responsibility` to `Scope`, empty `Known`/`Unknown`/`Limitations` headings on modules and on tasks that are not closed, optional dates for plain `history` entries. Idempotent; edits lines, not whole files; keeps CRLF line endings and a comment on a replaced `epic:` line; drops the kit's own epic type-guide comment; on a bundle already at 2.0 it still lists what a person has not yet done (exit 1), and a value such as `2.0.1` is listed for correction, never migrated again (ADR-0032).
- `tools/history-from-git.py` (outside the package, standard library only, runs `git` by argument list, handles non-ASCII file names): dates each work item's plain `history` entries from the first commit whose `status` was that status, for `--history-dates`.
- Fixes after the fourth review: the history tool follows renames, never copies; a plain-string close is exempt only while no history entry is dated after the migration; text under `Known` or `Unknown` that is not a list item is ACF050 or ACF052; a source needs a path shape or a known extension; `--until` is inclusive for dates and datetimes and `--since` ends at now; the start gate reads sub-modules' blocking unknowns; the OKF import keeps `migrated`; the owner text of `entry`, `architecture`, `feature` and `feature-stage` in DOC-TYPES is whole.
- The OKF adapter carries the 2.0 fields and `module-part` unchanged (a test covers it); see docs/INTEROP.md for the one thing that does not travel, the `migrated` record.
- A test (`tests/test_spec_agree.py`) keeps SPEC section 9, `RULE_TEXT`, `DEFAULT_SEVERITY` and the rule tests listing the same codes, in order.
- The kit's own bundle and `examples/` are on 2.0.

- A module may carry `path_exclude`, a non-empty list of relative globs left out of `path`; ACF029 checks its shape (no leading `/`, no `..` segment), `ackit module show` prints it, SPEC and the module template describe it; the kit evaluates no globs (ADR-0035, T-036).
- A `module-part` states its own facts: `## Known` and `## Unknown` are both required on every part (a lone `none` is allowed; `module` on a part must be the module's id, not its path), checked by ACF050 to ACF052 as on a module (with the `@ <commit or date>` marker); the eight part templates carry both sections; `ackit module show` rolls up the unknowns (blocking first) and limitations of the module, its parts and, with `--with-sub`, its sub-modules, each line naming its document; the start gate also stops on a `blocking: yes` unknown in a part of a named module or of its sub-modules; a 2.0 bundle whose parts lack `## Known` fails ACF005 (ADR-0034, T-035).
- A module reads as a brief intro plus parts that each own one responsibility (ADR-0036, T-045): `## Scope` is the module's intro; the kit defines what each part owns once (`parts` of `module-part` in `types.yaml`), and the part templates, `ackit new module-part`, `ackit module show` (`owns`) and `ackit types --markdown` print it; a part requires `## Boundary` with `- Covers:` and at least one `- Not here:` bullet naming another part (ACF056); a folder module with parts carries `## Parts`, one `- [<part>](<part>.md): <what it owns>` bullet per part file and no other (ACF057), and `ackit new module-part` adds the line. The `Unknown` guidance of the part templates no longer says the section is optional.
- Template text: the `module` template gains an optional `## Tests` list and says a known product defect is an issue (`I-...`) that Limitations links; the `rules-and-traps` part gains `## Doc disagreements`; the `environments` part names per-environment configuration (T-037).
- The `support` role gains module duties: it reads the Limitations, rules and traps and blocking unknowns of the modules a ticket names and says when a ticket shows a module document is wrong (rules 9 and 10, SUP-09 and SUP-10); the `security` role gains none (T-038).
- Release text: README, SPEC and `registry.py` describe any orchestrator; the integration guide is folded into ADOPTION section 11, "Driving the kit from a tool" (T-039, T-044); package version 2.0.0 (T-039).

### Fixed (review rounds of T-024 to T-033)

- `ackit status` no longer rewrites mapping history entries as plain statuses (I-004); an unusable project status set falls back to the bundle's set and is reported (ACF046, ACF047); an enabled status gate with a bad configuration refuses the move (exit 2) instead of switching off; `status_gate.on` naming a missing status and a non-mapping project entry are reported; bundle discovery prefers `ackit.yaml`, then an `index.md` with `acf_version`.
- The Known/Unknown parser reads numbered items and skips fenced code; `find:` is case-insensitive and a second `blocking:` in a bullet is ACF052 (and blocks); link text is not read for hedge words; a backticked source must be a real path (not `1.2`), `M-`/`R-` ids count only when backticked or existing, and a date after `@` must be real.
- The exemption needs a dated close before `migrated.at` or a plain-string close that history ends in; a missing issue evidence is reported once (ACF054, not also ACF012); `evidence_waiver` is declared on `feature`; `ackit new module-part` refuses a module that does not exist; `ackit task for-branch` warns for any unreadable file; a new document starts in the initial status of the set that governs it.
- `ackit migrate`: a malformed `acf_version` is an ACF014 error, not silently accepted; CRLF files stay CRLF; a trailing comment on `epic:` is kept; leftovers survive the first run; the epic type-guide comment is dropped from the three converted reference documents of the kit's own bundle. `tools/history-from-git.py` reads non-ASCII file names.
- `ackit migrate`: a converted epic's description joins the whole first paragraph of its Goal instead of its first line, so a hard-wrapped Goal is no longer cut mid-sentence (found in the T-040 rehearsals).
- `ackit new entry` and `ackit new workflow` no longer fail when no `commands` value is given (empty build, test, lint and run rows); `ackit import --okf … --dry-run` writes nothing to the destination (found by the T-041 smoke run).
- `ackit new module --folder` creates a module as a folder (`modules/<slug>/module.md`), the form that can have parts; the smoke script uses it and checks that a part on a one-file module is refused. `ackit new module` refuses (exit 2) an id the bundle already has, so a one-file and a folder module of one slug cannot both be created.

## 1.4.0 (F-004 support types, F-005 session heading)

Format ACF 1.4, package 1.4.0. Additive: a bundle that uses none of the new keys validates as before (guard test), with three exceptions to know: a session entry heading of another shape gets the new ACF045 warning (an error under `--strict`); and a bundle that already holds pages of the type names `ticket-resolution`, `issue-pattern` or `platform-behaviour` now gets those types' checks; and the enum check is type-strict and `ackit new` no longer defaults a numeric enum, for every type.

- Core types `ticket-resolution`, `issue-pattern` and `platform-behaviour` with templates; `resolution_type` is 1 to 6. The enum check now compares type and value (1.0 and true are not 1), and `ackit new` leaves a numeric choice empty instead of guessing the first value. A bundle that already had pages of these type names (an unknown type before) now gets the type's checks (T-018).
- `vocabularies` in `ackit.yaml` (a mapping of name to a source: a `values` list, a local source file with a key path, or the ids of the documents of a type) and `vocab: {field: vocabulary}` on a type; rules ACF043 (an unregistered value) and ACF044 (an unusable configuration). A bundle without the block is not checked (T-019).
- Rule ACF045: the session entry heading shape `YYYY-MM-DD (Day, Www) - branch @ sha - title`, the sha 7 to 40 hex characters or `none`. A warning by default; `severity: {ACF045: error}` makes it an error. ACF021 is unchanged, so a bundle written before this validates as before except for this new warning; `ackit validate --strict` fails on a warning, so a bundle with session entries of another shape fails under `--strict` until its headings are fixed or the rule is set to `off` with `severity: {ACF045: off}` (T-023).
- The `on-hold` status set is documented as a bundle-level `status_sets` block, with a test (T-023). The core `work` set is unchanged.

## 1.3.0 (F-002 shared store)

- `id_allocation` (`sequential` default, `reserved-range`), `ackit new --author` and `$ACKIT_AUTHOR`, rule ACF037, `ackit ids assign` (ADR-0018, ADR-0020, T-002).
- `environment_registry` (inline data or opt-in `source_file`, `key_paths` mapping onto one model, `extensions`), rule ACF038 (ADR-0015, ADR-0016, T-003). 
- `branch_policy` (work and context branch rules, defaults), the pure resolvers in `branchpolicy.py`, `ackit branch resolve [--json]`, rule ACF039 (ADR-0015, ADR-0016, T-004, T-005).
- `code_lines` on any document, `ackit validate --code-line`, `ackit prompt --code-line`, rule ACF035 (ADR-0017, T-006).
- `author_workspace` (a folder per author, `author` must equal the folder, workspace documents out of the generated index), rules ACF036 and ACF040 (ADR-0019, T-007).
- `process_checks` (adopter commands as argument lists), `ackit checks run --when`, rule ACF041; the core ships no check (ADR-0016, ADR-0019, T-008).
- `checks run` and `link --check` take `--json`. `consumer_layout` (entry file, rules folder and the links a consumer expects), `ackit link --check`, rule ACF042; nothing is created (ADR-0019, T-009).
- Import: `{parent}` and `{id}` placeholders in a mapping's `dest`, and relative markdown links to imported files follow the file to its new place (found on a migration rehearsal of a real store: link warnings 1153 to 142). `ackit verify --status X` on a document already at X records the signature and no longer adds a second history entry (that made the document fail ACF007).
- `ackit verify --signoff` records `signoff: {by, at}` for a person (this and `--status signed-off` are refused for any other actor or an empty id; an existing signoff is not overwritten), which a task above the auto-start limit needs before it starts (ACF027); before, it had to be written by hand.
- `ackit verify --status signed-off` now also writes `signoff: {by, at}` (the same person and moment), which ACF027 requires on a signed-off stage; before, it had to be added by hand.
- `process_checks`: `stdin: pass` (the hook's standard input reaches the command), `scope` with `ackit checks run --scope`, `{bundle}`, `{cwd}`, `{tmpdir}` (a fresh folder, removed after the run, also after a timeout) and `{git_command}` (the nearest `git` process above the hook, for checks that must tell an amend) in arguments; a failing check's own output is printed; a git hook can now call `ackit checks run` for push checks (T-012).
- Reserved-range now refuses every allocation while `id_allocation` is invalid (no sequential fallback); `ids assign` edits only the `id_allocation` block, keeps CRLF, needs an existing `ackit.yaml` and refuses authors YAML reads as numbers or booleans.
- Guard: `tests/test_guard_baseline.py` pins how bundles without any 1.3 key validate (T-001).
- ACF_VERSION 1.3, package 1.3.0. Additive: a 1.0 to 1.2 bundle validates exactly as before.

## 1.2.1

Patch release (ACF stays `acf_version: "1.2"`, package 1.2.1). No field is renamed, no rule added. Fixes I-003 items 19 and 20.

- `wrap-up` is a recognised role part (file `wrap-up.md` in a role directory or in the bundle overlay `roles/<role>/`). It is optional: the kit ships none, a role without one is complete, and `ackit role check` reports only an empty one. `ackit prompt <role> --part wrap-up` prints it (exit 1 when there is none); `--part` also takes rules, checklist, outputs and prompt-guide. The generated prompt is unchanged.
- New `ackit role path <role> [--bundle DIR]`: prints the overlay folder of a role (`<bundle>/roles/<role>`, which may not exist yet; a note goes to stderr when it does not).
- The `reviewer` and `security` roles now define a machine-readable findings object in `outputs.md` ("Findings (machine-readable)"): `verdict` approve | changes-requested | blocked and `findings[]` with `severity` blocking | major | minor | info, `file`, `line`, `title`, `detail`. It is part of the generated reviewer and security prompts, so an orchestrator can parse the answer.
- `SPEC.md` section 7 lists `wrap-up.md` and the findings format.

## 1.2.0

Additive release (ACF format `acf_version: "1.2"`, package 1.2.0). No field is renamed. A 1.1 bundle validates unchanged; the root index may keep `acf_version: "1.1"`. See ADR-0014.

- New optional `points` on task and issue: integer in the scale from `ackit.yaml` `points: {scale, auto_start_max, signoff_max}` (default `[1, 2, 3, 5, 8]`, 2, 5). ACF031 scale; ACF032 (error) points above `signoff_max` on a `ready` or `in-progress` item; points above `auto_start_max` need `signoff` before `ready` (ACF027).
- New optional `runs` on task and issue: ordered list of `{id, at, outcome, tokens?, turns?, commit?, by?}`, ids unique (ACF033).
- `external_id` is now a defined optional key on epic, feature, task and issue (ACF034: non-empty string). It was an unchecked pass-through key before; a ticket in any tracker maps through it.
- New `optional:` list per type in `types.yaml`; `ackit types --markdown` prints an extra `- Optional frontmatter:` line for types that have it (existing lines unchanged).
- `ackit new --slug NAME`; the default slug is the first 6 words, at most 40 characters, never a partial word. Before, the whole title was used.
- `ackit new` writes `history: [<initial status>]` for work types.
- New `ackit status <id-or-path> <new-status> [--bundle DIR]`: checks the transition (SPEC section 6), appends to `history` (created from the current status when missing), refuses an illegal move and lists the legal ones.
- Validator messages for ACF006, ACF007 and ACF026 now list the legal values or transitions.
- Root index `acf_version` is now "1.2" for new bundles.

## 1.1.0

Additive release (ACF format `acf_version: "1.1"`, package 1.1.0). No field is renamed and no existing call changes shape.

- New optional role-profile field `suggested_agent: {capability: high|standard|fast, reasoning: deep|normal, independent_of: <role>}`: a vendor-neutral hint for choosing the agent that plays a role. No vendor or model names in the core; adopters map tiers to models (`adopters/example/agent-map.yaml`).
- Built-in roles carry defaults (developer high; architect, security, planner high/deep; reviewer high independent of developer; tester, business-analyst, designer, devops standard; maintainer fast).
- ACF030 validates the field. `ackit role list` appends an `agent:` column at the end of each line (existing columns unchanged) and has `--json`; `ackit prompt <role> --explain` has a `suggested agent` line.
- Root index `acf_version` is now "1.1". Documents with `acf_version: "1.0"` stay valid.

## 1.0.0

ACF becomes its own format (ADR-0013). Package version 1.0.0, `acf_version: "1.0"`.

### Field rename map (old -> new)

| Where | Old (0.1) | New (1.0) |
|---|---|---|
| frontmatter | `stale_after` | `review_by` |
| frontmatter `sources[]` | `resource` | `ref` |
| root `index.md` frontmatter | `okf_version: "0.2"` and `acf_version: "0.1"` | `acf_version: "1.0"` |
| validator ACF010 | message about `stale_after` | same rule, about `review_by` |
| validator ACF014 | root index carries `okf_version` | root index carries `acf_version` |

Unchanged (consumers such as an orchestrator can rely on them): `type`, `title`, `id`, `status`, `history`, `feature`, `epic`, `item`, `result`, `verdict`, `role`, `about`, `author`, `tier`, `generated`, `verified`, `by`, `at`, `signoff`, `modules`, `depends_on`, all document type names, all status values, the gate names, and the CLI calls `init`, `new`, `index --write`, `validate [--strict]`, `check --gate ... --json`, `prompt`, `types --markdown` with their output shapes.

### Added

`ackit export --okf <out>` and `ackit import --okf <in> --dest <bundle>` (see INTEROP.md).

### Migrating a 0.1 bundle

Replace `stale_after:` with `review_by:` and `resource:` with `ref:` inside `sources`, set the root index to `acf_version: "1.0"` (or run `ackit index --write`).

## 0.1.0

First version.
