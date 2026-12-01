---
type: feature-stage
title: 'Design: Modules, basic tasks and boards'
status: signed-off
feature: F-006
stage: design
generated:
  by: agent/claude-opus-5-5
  at: '2026-11-27T18:10:00Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:05:55Z'
history:
- draft
- status: signed-off
  at: '2026-12-01T07:05:55Z'
  by: human:kit-owner
signoff:
  by: human:kit-owner
  at: '2026-12-01T07:05:55Z'
---

## Approach

ACF 2.0 is one breaking release built on the owner decisions recorded in 01-analysis (rounds 1 to 3) and 06-journal.
There is no 1.5 and no compatibility mode: a bundle below 2.0 fails ACF014 with "run `ackit migrate`". Everything below
is the contract the build follows; the decisions D1 to D12 are written as `proposed` ADRs (ADR-0022 to ADR-0033) for
the owner to accept or reject.

### D1. Base statuses and project statuses (ADR-0022)

- Three base categories: `open`, `in-progress`, `closed`. Boards and backlogs read the category, never the name.
- A status set gains `category: {<status>: open|in-progress|closed}` and, for closed statuses only,
  `evidence: {<status>: required|none}`. In 2.0 every status of a set used by a work type MUST be mapped, and every
  closed status MUST have an `evidence` entry (new rule ACF046).
- Core `work` set 2.0: `draft`, `ready` -> open; `in-progress`, `in-review`, `blocked` -> in-progress; `done`,
  `cancelled` -> closed; `evidence: {done: required, cancelled: none}`. Transitions unchanged.
- A **project** is one repository or a group of them. `ackit.yaml` may carry
  `projects: {<id>: {repositories: [..], status_sets: {..}, status_gate: {..}}}`. A project's `status_sets` replace sets
  by name for documents whose `project` is that id (same schema as the bundle level). Without a `projects` block the
  project ids are the environment registry's repository ids when a registry is configured, otherwise free text.
  A `project` value that is not a known project, when projects or a registry are configured, is ACF047.
- One resolver, `statuses.set_for(doc, config)`, is the only place that picks the set; validate, status, gates and
  boards call it (one owner of the rule).
- Boards, backlogs and gates read the resolved set (ADR-0022): the start gate passes the `in-progress` category, or `open` with a legal
  transition into `in-progress`; the hand-off gate passes `in-progress` with a legal transition into a closed status with `evidence: required`,
  into a `status_gate.on` status, or into another `in-progress` status that moves straight into such a closed status (so `blocked` fails and a
  renamed `qa` passes); a dependency is done when closed with `evidence: required`.

### D2. Status gate and the verify bypass (ADR-0023)

- `status_gate: {enabled: false, on: [in-review, done]}` at bundle level and per project (project wins). When enabled
  for the document's project, `ackit status` and `ackit verify --status` run the hand-off gate on the item before the
  move and refuse the move (exit 1, gate output printed) when the gate fails.
- `ackit verify --status` now checks the transition table like `ackit status` (the bypass is closed). It still writes
  the `verified` entry and requires a `human:` actor where it did before.

### D3. History entries with a note (ADR-0024; extends I-004)

- `{status, at, by, note}`; `ackit status <id> <status> --note "<why>"` writes `note` (left out when not given).
  `by` comes from `--by` or `$ACKIT_AUTHOR`. Earlier entries are kept as written.

### D4. Module hub and module template (ADR-0025)

- `module` gains optional `parent` (a module id), `project`, `layer` (free text). `path` stays required and may be
  one path or a list of paths (a real module can span several packages; pilot finding, journal 2026-11-28).
- A module is either one file `modules/<slug>.md` or a folder `modules/<slug>/module.md`; both have id `M-<slug>`.
- The folder's other documents are a new type `module-part` (dir `modules/`, no id) with required `module` (the module
  id, a reference) and `part` (enum: `architecture`, `flows`, `interfaces`, `data`, `dependencies`, `environments`,
  `rules-and-traps`, `changes`). The file name equals the part (`modules/<slug>/flows.md`). One home per fact, as in
  the 01-analysis table; the kit ships one template per part.
- `module.md` required sections (2.0): `Scope`, `Known`, `Unknown`, `Limitations`, `Owners`. The 1.4 sections
  `Responsibility`, `Public surface`, `Dependencies` move to the parts (`Scope` replaces `Responsibility`); a one-file
  module may hold any part as a section with the part's name (`## Changes`, `## Interfaces`, ...).
- `changes` part (or `## Changes` section of a one-file module): entries `### YYYY-MM-DD - <kind>: <title>` in a
  section, or `## YYYY-MM-DD - <kind>: <title>` in the part file, kind one of `develop`, `enhance`, `refactor`, `fix`,
  `port`; under each entry the bold labels `Version`, `Environments`, `Task`, `Docs updated`. Newest first,
  append-only (new rule ACF048).
- `ackit init` keeps drafting module documents (round 2, decision 3); drafts are `draft` and use the new template.
- `modules` becomes a reference on `decision`, `rule`, `incident`, `ticket-resolution` and `test-evidence` too.

### D5. Trees (ADR-0026)

- `parent` on `task` (a sub-task) and on `module` (a sub-module): the parent must exist and be of the same type, the
  chain must not loop (visited set), and the depth must not exceed `trees: {max_depth: 5}` (configurable). ACF049.

### D6. The basic task (ADR-0027)

- `feature` becomes optional on `task`. New optional fields on `task`: `parent`, `assignee`, `project`, `branch`,
  `tracker_refs`, `evidence_waiver`. `issue` gains `assignee`, `project`, `tracker_refs`, `evidence_waiver`;
  `feature` gains `project`, `tracker_refs`.
- `tracker_refs`: a list of `{kind, key}` (both non-empty strings; other keys kept), checked by ACF034 (extended).
  `external_id` stays.
- `assignee` = the current user: `ackit new task|issue` writes `assignee` from `--by` or `$ACKIT_AUTHOR` when set;
  free text, checked against a vocabulary only when the bundle binds one (`vocab: {assignee: people}`).
- `branch`: a non-empty string. `ackit task for-branch <branch> [--json]` prints the task(s) whose `branch` equals the
  argument (exit 0 with one or more, 1 with none). The kit declares; an adopter's pre-push check enforces (ADR-0016).

### D7. Known, Unknown, Limitations (ADR-0028)

- Required sections `Known`, `Unknown`, `Limitations` on `task` and `module` (2.0; ACF005).
- ACF050 (error): each bullet under `Known` carries a source: a URL, a markdown link, a backticked repository path
  (optionally `:line`), a document id (`ADR-NNNN`, `EV-…`, `REV-…`, `T-NNN`, `F-NNN`, `I-NNN`, `INC-NNN`, `M-…`,
  `R-…`), or `checked: <check> @ <commit or date>`. On a `module`, each `Known` bullet also carries
  `@ <commit 7-40 hex | YYYY-MM-DD>` (the point it was checked at).
- ACF051 (error): a hedge word inside `Known` (`knowledge: {hedge_words: [...]}`, default `assume`, `assumed`,
  `probably`, `likely`, `should be`, `I think`, `seems`; whole word or phrase, case-insensitive).
- ACF052 (error): each bullet under `Unknown` says how it will be found (`find: …`) and `blocking: yes|no`.
- ACF053 (error past `draft`): `Limitations` is not empty (`none known` is allowed).
- Gates: start fails while a `blocking: yes` unknown remains on the item or on a module it names; hand-off fails on
  a blocking unknown on the item and warns on the other unknowns.
- Applies to items not closed before the bundle's migration to 2.0 (D11).

### D8. Evidence or a person's reason at close, and knowledge capture (ADR-0029)

- ACF054 (error): a `task` or `issue` in a closed status whose `evidence` is `required` has a `test-evidence` record
  with `result: pass` whose `item` is the task, or `evidence_waiver: {reason, by: human:<id>, at}` (non-empty reason,
  `human:` actor). An agent never writes a waiver.
- ACF055 (error): the same closed task, when it names `modules`, has for each module a changes entry (D4) whose
  `Task` label names the task, or a non-empty `## Knowledge capture` section saying why no module knowledge changed.
- Evidence may point at proof kept elsewhere through `sources` on the `test-evidence` record (a log, a trace, a CI run).
- Both apply only to items whose move into the closed status is dated after the bundle's migration (D11), or that
  have no dated close at all while the bundle has no `migrated` record (a bundle created at 2.0).

### D9. Module show, board and backlogs (ADR-0030)

All read-only and computed; no state of their own. The project, module and assignee of a task are its own fields
(`project` falls back to the project of its modules when they all name the same one).

- `ackit module show <M-id> [--with-sub] [--json]`: the module, its parent, sub-modules (with `--with-sub`, the whole
  subtree), its parts, and every document that names it in `modules` (tasks by status category, decisions, rules,
  incidents, evidence), plus its open unknowns and limitations.
- `ackit board [--assignee A] [--module M [--with-sub]] [--project P] [--last week|month | --since D [--until D]]
  [--mode done|started|touched] [--group-by status|category|assignee|module|project] [--json]`. Done = entered a
  closed status in the period; started = entered an in-progress status in the period; touched = any dated move in the
  period. Undated moves are counted apart ("undated: N"). Last week = the 7 days ending now; last month = 30 days.
- `ackit backlog (--module M [--with-sub] | --person P) [--json]`: open and in-progress tasks and issues, each line
  with the date of its last move, id, title, status, and the reason (`note` of the last move, or "-").

### D10. Remove epic (ADR-0031)

- The `epic` type, its template, the `epic` reference on `feature`, the `children-done` completeness check and the
  business-analyst ownership of epics are removed from the kit (registry, SPEC, DOC-TYPES, roles, docs, examples,
  tests). A bundle that wants epics declares its own type under `types:`.

### D11. ACF 2.0 and `ackit migrate` (ADR-0032)

- `acf_version: "2.0"` for new bundles; ACF014 fails a lower version with a message naming `ackit migrate`.
- `ackit migrate [--bundle B] [--history-dates FILE] [--dry-run] [--json]` rewrites a bundle once:
  sets `acf_version: "2.0"` and `migrated: {from, at}` in the root index; moves each `epic:` value on a feature to
  `tracker_refs: [{kind: epic, key: <the epic's external_id, else its id>}]`; turns each epic document into a
  `reference` document under `reference/epics/` (body kept, `former_type: epic`, `former_id`); renames the 1.4 module
  section Responsibility to Scope and adds empty `Known`, `Unknown`, `Limitations` headings to modules and to open or
  in-progress tasks (a person or agent fills them; an empty section past draft is reported); writes nothing it cannot
  derive. A second run changes nothing.
- **Old undated history (option B):** the core runs no git (ADR-0016). `tools/history-from-git.py` (outside
  `src/ackit`, run by the adopter) reads each work item's git log and writes a JSON file
  `{<bundle-relative path>: [{status, at, by, note}]}`: for each status in the item's history, the commit date at
  which the file first showed that status; `by: process:git-history`, `note: "dated from commit <sha>"`.
  `ackit migrate --history-dates FILE` replaces plain entries with these mappings where the status sequence matches;
  entries git cannot date stay plain strings ("undated").
- Items closed before `migrated.at` are exempt from ACF050 to ACF055 (they are history, not new work).

### D12. Role prompts that drive the work (ADR-0033)

- developer: the task's modules (and sub-modules) with their `Limitations`, rules-and-traps and open unknowns; duty to
  back every claim with its check in a `test-evidence` record; duty at hand-off to add a changes entry to each module
  or write `## Knowledge capture`.
- reviewer and tester: check the evidence against the acceptance criteria, the sources of new `Known` facts, and the
  module update.
- planner: write the task with modules, acceptance criteria, `Known`/`Unknown`/`Limitations`, and pass the start gate
  before code.
- every role: never state a fact without its source; anything not checked goes under `Unknown`.

## Alternatives

- **Additive 1.5 then 2.0** (01-analysis, steps 1 and 2): rejected by the owner (round 2, decision 6: 2.0 only).
- **Epic as a link to module:** rejected; different axes (01-analysis, Findings point 1).
- **Statuses per bundle only:** rejected; the owner wants each project to define its own (round 2, decision 1).
- **Git inside `ackit migrate`:** rejected; the core runs no git (ADR-0016). A separate tool produces the dates.
- **All module parts as sections of one file:** kept only for small modules; one file per part keeps one home per fact.
- **A waiver written by an agent:** rejected; only a person may give the reason (journal, answers to the analysis).

## Decisions

D1 to D12 above, recorded as ADR-0022 to ADR-0033 with status `proposed`.

New rule codes: ACF046 status categories and closed evidence mapped; ACF047 project known; ACF048 changes entries;
ACF049 trees; ACF050 Known sources; ACF051 hedge words; ACF052 Unknown find and blocking; ACF053 Limitations not
empty; ACF054 evidence or waiver at close; ACF055 knowledge capture at close. Each lands with its SPEC section 9 row,
`RULE_TEXT` and a test that makes it fire, in the same change (kit rule `spec-registry-tests-agree`).

## Open questions for the owner

Answered here with the narrowest reading so the build could proceed (journal, 2026-11-27); confirm or correct.

1. The core `work` set keeps `blocked` and has no `on-hold`; a project adds `on-hold` itself (SPEC section 6 block).
2. `project` on a module and on a task is one id, not a list.
3. `module-part` is a new type; the parts of a one-file module are sections with the same names.
4. Items closed before the migration are exempt from the 2.0 work rules (D11) instead of being rewritten.
5. The status gate's default `on` list is `[in-review, done]` (status names, not categories).
6. `tools/history-from-git.py` ships in the kit repository but outside the package.
7. Gates and status names: answered, resolved by category + transitions (D1, ADR-0022, round 5; the earlier choice to keep names broke project-defined statuses, REV-F-006 finding 1).
