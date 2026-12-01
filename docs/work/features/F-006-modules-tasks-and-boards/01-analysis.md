---
type: feature-stage
title: 'Analysis: Modules, basic tasks and boards'
status: signed-off
feature: F-006
stage: analysis
generated:
  by: ackit/1.4.0
  at: '2026-11-27T14:45:40Z'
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

## Problem

What is the kit for, where work is concerned? Three answers were possible: a planner of its own; a copy of the team's
tracker taken now and then; or a knowledge base that keeps the why and the what-was-done of work, enforces that executed
work leaves that knowledge, and leaves planning to the tracker. The owner also asked whether `epic` should stay, how it
relates to `module`, and how the knowledge tools (Notion, Obsidian) and project-management tools handle tasks together
with knowledge. This analysis answers from research and proposes the plan.

Terms. **Repository**: the code repository a bundle serves; one shared bundle may serve several repositories. The kit
uses this one word (its environment registry already does) for what the owner also calls the project. **Module**: a
real module of the code in one repository. **Tracker**: the team's planning tool (Jira, Linear, Zoho Sprints, or
another).

## Directions from the kit owner (2026-11-27)

- The module is the overall unit: a real code module with sub-modules, gathering everything about it. Modules are
  defined by a person; `ackit` does not draft them.
- No release and no sprint. `epic` is removed from the kit. `feature` stays, optional above tasks.
- One basic `task` fits agile, kanban and waterfall; a team links it to anything or extends it.
- One shared bundle serves several repositories; no board across bundles.
- The status gate is turned on per repository (in the bundle's `ackit.yaml`).
- A task needs test evidence before done, or a valid reason given by a person.
- Boards by assignee, by module (with sub-modules) and by repository, for the last week, the last month or a custom range.
- `ackit status` records the date and actor of each move (issue I-004, built; see State).

## Findings

Research of 2026-11-27.

Method: official documentation and project READMEs read in full with a web fetch, each claim marked verified or not;
the kit's code, the products that use it and two real bundles read directly. Pages that could not be read are listed
under Gaps. Only verified points are used below unless marked.

**Project-management tools**
- Azure Boards keeps three independent axes: the hierarchy (epic, feature, requirement, task), the **area path** (the
  code or product area, hierarchical, one per work item, a team "includes sub-areas") and the iteration path (time).
  Custom state names map to fixed categories; the resolved and activated dates are set automatically when an item enters
  the category. Reports run by area path.
- Jira: epic is a work item above stories and tasks; **components** group work by product area within one space. That
  an epic spans several components and a component sees many epics comes from community answers only (unverified).
- Linear: teams, projects (an issue is in at most one), initiatives above projects, cycles for time, sub-issues; no
  epic on the pages read, and no component concept (labels and teams stand in).
- Self-hosted trackers: an epic is a work item type one level above tasks. Some also have a **Module** that groups work
  by a shared goal (a feature, release or campaign); that is a delivery grouping, not a code module, so the same word
  means a different thing from the kit's module.
- GitHub: nested sub-issues (8 levels), issue types, milestones, iterations; no epic, no component.

**Knowledge tools**
- Notion: projects and tasks are databases joined by a relation (task to one project); views filter by assignee
  ("Mine", "People") and date; rollups summarise. A done date is not built in: it is an opt-in automation or typed by
  hand. Teams add an "Areas" database by convention (PARA: a project has a finish line, an area continues; unverified
  for Notion's templates).
- Obsidian Tasks: status **types** (TODO, IN_PROGRESS, ON_HOLD, DONE, CANCELLED) under custom symbols; the done date is
  added automatically when a task enters a DONE-type status and removed when it leaves. Queries filter `done after last
  week`, by month or quarter, and by path or tag; a hub note can list the tasks under its own folder. Bases (core plugin)
  gives table and kanban views over frontmatter properties. No assignee field (tags or fields stand in).
- Confluence pages embed tracker queries; the tracker stays the source of truth for the work.
- None of these enforces evidence or a definition of done.

**In-repository and agent tools**
- No epics: Backlog.md (tasks with parent and subtasks, milestones, a terminal and web board, filters by status and
  assignee, a definition-of-done checklist copied into tasks but not enforced, no status history), Taskmaster (task and
  subtask, a test strategy per task as guidance), GitHub Spec Kit (feature folders with spec, plan, tasks; the strongest
  written gates, a constitution and a justification when a gate fails), Kiro (requirements, design, tasks; steering files
  matched to code paths), OpenSpec, Conductor (tracks with plan and phases).
- Epics kept: BMAD only (program, initiative, epic, story); it separates `built` (the build's claim) from `done` (a
  person's acceptance) and gives each ticket a `verify` field.
- **OpenSpec is the closest model to this feature:** durable specifications per capability (domain, component or
  bounded context) are the source of truth; a change is transient, and archiving it merges its spec changes into the
  capability and keeps the change folder, dated, as history.
- git-bug records every status change as an operation with author and time, append-only.

**What the research shows**
1. Delivery grouping (epic, project, initiative, tracker module) and structural grouping (area path, component) are
   separate axes wherever both exist. An epic is time-bound and ends; a module lasts and never ends; one epic touches
   several modules and one module sees many epics. **An epic cannot be expressed as a link to a module.**
2. The tools that keep epics are planners (Jira, Azure, BMAD). The knowledge and in-repository tools do without
   them. A knowledge base that leaves planning to the tracker has no knowledge for an epic to hold that a feature (or the
   tracker) does not already hold.
3. Fixed status categories with team-named statuses is the universal pattern (Jira 3, Azure 4, Linear 5, Obsidian 5).
   Reports, dates and automation read the category, never the name. This is how one task fits every method.
4. Dates come from transitions recorded by the tool (Azure, Obsidian, git-bug), not typed by hand (Notion's weakness).
5. The hub pattern: the link is stored on the task (task to module) and the reverse view is computed (Notion relation,
   Obsidian folder query, Azure area with sub-areas).
6. Knowledge capture on finish: OpenSpec merges the finished change into the durable capability. Nobody else does it.
7. No tool examined enforces evidence before done. The kit's gate with a person's waiver would be new; the closest
   practice is Spec Kit's written justification and BMAD's built-then-done.

**What the kit learned from real use (read 2026-11-27)**
- Module specifications written once, in one batch, were not updated as the code changed, and some of the classes they
  named no longer existed. The step that merges a finished change back into a specification was a separate step people
  must remember to run, and it was skipped every time; a heavyweight command workflow around it was later dropped as
  unused, and the code was declared the authority when a specification disagrees.
- Lesson for this feature: durable module documents rot unless updating them is part of finishing work and is checked.
  Rule 6 (knowledge capture checked at done) and `review_by` staleness on modules address exactly this; keep the module
  document small and owned.
- The kit was also tried on task-heavy and design-only bundles. Tasks were written after most of the work was done and
  left in `draft`, and proof stayed outside the bundle: the kit was used to **document work after it was done**, not to
  **drive** it. For the kit to drive work, moving a task and recording evidence must be part of the normal flow (the
  role prompt, the skills, the gate) and cheap, and an evidence record must be able to point at proof that lives
  elsewhere.

**The kit and its users today** (code read 2026-11-27)
- Epic is on about 84 lines in 45 files of the kit; removing it is a major version (CHANGELOG 1.0.0 promised the type
  names). The kit's own bundle uses epics (E-001 to E-003), and so may any consumer's.
- `module` has `path` only (no parent, no repository) and no module-specific checks; `ackit init` drafts modules from
  build files, against the owner's direction. Module documents written by a person
  (Responsibility, Public surface, Dependencies, Owners, Sources) have nested paths that map directly onto `parent`.
- `feature` is required on a task only in `types.yaml`; a consumer's schema check may also require it and would refuse a task without one if it became optional
  without a change in the consumer.
- The hand-off gate must run on the current status before a move is written; `ackit verify --status` moves status with
  no checks. A consumer that writes status directly bypasses it. Task done needs no evidence today (the kit's own T-006 is
  done with partial evidence).
- `history` entries carry no date or actor before I-004; a consumer may read them as plain statuses.

## Decisions this research supports

- **Remove `epic`** (owner's direction, confirmed by the research): it is a planning concept, kept by planners and
  dropped by knowledge and agent tools; the tracker keeps it. A task or feature may carry the tracker's epic key in an
  optional `tracker_refs` list (for example `{kind: epic, key: PROJ-12}`), so nothing is lost and nothing is checked.
- **Epic and module are not linked**: they are different axes. The module is the kit's structural axis; delivery
  grouping lives in the tracker and, where its knowledge matters, in an optional `feature`.
- **The plan is right in direction; four changes come from the research:** status categories (point 3), dates set only
  by the tool (point 4), knowledge capture into the module when a task finishes (point 6, new), and the hub computed
  from links stored on the task (point 5).

## Proposed plan

**Step 0: finish I-004.** `ackit status` and `ackit verify --status` record `{status, at, by}` (built, tests pass,
uncommitted). A consumer must read both history shapes before this ships, because one that reads plain statuses fails on a bundle the
kit has written to.

**Step 1: ACF 1.5, additive (a bundle that turns nothing on validates as before)**
1. Status categories: `todo`, `active`, `on-hold`, `review`, `done`, `cancelled`. The core `work` set maps its statuses
   (`blocked` to `on-hold`); a bundle's own set must map every status. Gates and boards read the category.
2. Module hub: optional `parent` (one module id; tree checked, no cycle) and `repository` (checked against the
   environment registry when there is one); `modules` as a link on decision, rule, incident and ticket-resolution;
   `ackit module show M-x [--with-sub] [--json]` lists sub-modules and everything linked. `ackit init` stops drafting
   module documents.
3. Basic task: `feature` optional (released together with any consumer's schema change); optional `assignee`,
   `repository` (falls back to the task's modules' repository) and `tracker_refs`.
4. Status gate, opt-in per repository: `status_gate: {enabled: true, on: [review, done]}` (categories). `ackit status`
   and `ackit verify --status` run the hand-off gate on the current status and refuse on fail.
5. Evidence or waiver: a task in the `done` category needs a passing `test-evidence` record or
   `evidence_waiver: {reason, by: human:<id>, at}`. New rule code, a warning in 1.5.
6. Knowledge capture: on a move to done, each module the task names has a journal entry or a "Sources" line naming the
   task, or the task says why no module knowledge changed. New rule code, a warning in 1.5.
7. `ackit board`: filters `--assignee`, `--module [--with-sub]`, `--repository`; periods `--last week|month` or
   `--since/--until`; modes done, started, touched in the period (from dated history); an undated count; `--group-by`
   status, assignee, module or repository; `--json`. Read-only, no state of its own.

8a. Role prompts that drive the work: `ackit prompt <role> --item <id>` gives each role what the step needs.
   - developer: the task, its modules (and sub-modules) with their rules, traps and decisions; the duty to back every
     claim about data or code with its check (query, test, trace) in a `test-evidence` record; the duty at hand-off to
     add what changed to each module, or say why nothing changed.
   - reviewer and tester: check the evidence against the acceptance criteria and that the module was updated.
   - planner: write the task with modules and acceptance criteria and pass the start gate before any code.
   - security and support: unchanged, plus the item's modules.
8b. Branch to task: optional `branch` on a task, so an adopter's pre-push check (`process_checks`) can find the task of
    the branch being pushed and run its hand-off gate. The kit declares it; the adopter's hook enforces it.
8c. Evidence may point at proof stored elsewhere (a log, a trace, a CI run) through `sources`, so it is recorded where
    the work happens without copying it.

**Step 2: ACF 2.0, breaking**
8. Remove `epic` (type, template, reference on feature, role ownership, SPEC, docs, examples). A bundle that still
   wants epics declares its own type under `types:`. `ackit migrate` moves `epic:` values into `tracker_refs` and moves
   epic documents aside.
9. Rules 5 and 6 become errors for tasks moved after the bundle turns them on.
10. Migrate the kit's own bundle; any other bundle only on its owner's word.

**Step 3: agent skills and adoption**
11. Generic skills that create, move and queue tasks through `ackit` only; the adopter's setup links them; the adopter's
    copy of the kit is re-synced after each release.

**Not in this feature:** release, sprint, milestones, due dates, capacity, burndown, sub-task trees, two-way tracker
sync. They stay in the tracker.

## Owner decisions, round 2 (2026-11-27). These replace earlier text where they differ.

1. **Base statuses:** the kit provides three base categories, `open`, `in-progress`, `closed`. Each project defines its
   own statuses on top and maps each onto one base category. Gates and boards read the base category.
2. **One generic term:** the kit says **project**, meaning one code repository or a group of them; an adopter may call it
   repository. Fields are `project` (on module and task); the environment registry's repositories are its values.
3. **`ackit init` keeps drafting module documents by default** (as today); the drafts start as `draft` and a person
   completes and verifies them.
4. **Sub-tasks and sub-modules:** `parent` on a task (a sub-task) and on a module (a sub-module), each a checked tree.
5. **Backlogs:** a backlog per module (open tasks that name the module or its sub-modules) and per person (by
   `assignee`), each line dated and linked to its task and the reason (`note` on the history entry). Read-only, computed.
6. **ACF 2.0 only, no support for older versions:** every existing bundle is rewritten in the 2.0 format (the kit's own first, then each
   adopter's), and every module is
   rewritten to the new module template. `ackit migrate` helps once; there is no compatibility mode.
7. **The kit is generic and published from the owner's own GitHub;** the adopter uses it here, with its overlay kept on
   the adopter's side.

## Owner decisions, round 3 (2026-11-27). These replace earlier text where they differ.

1. **Trees are checked with a depth limit:** `parent` on tasks and modules must exist, must not loop (a visited set
   walks the chain) and must not exceed `max_depth` (configurable, default 5).
2. **Closed has project-defined outcomes:** a project defines its closed statuses (for example done and cancelled); each
   closed status says whether it needs evidence (`evidence: required` for done, `none` for cancelled).
3. **Module change history:** frequent change (development, enhancement, refactor) and the same repository built for
   several environments, each with its own implementation or features of the same module, and ports between them.
   Living documents state the current truth for each environment; `changes.md` keeps the dated history (below).
4. **Assignee is the current user:** `ackit new` and `ackit status` take the assignee and actor from `--by` or
   `$ACKIT_AUTHOR`; the adopter's setup sets that to the git user. The core still runs no git (ADR-0016).
5. **Hedge-word list kept** as proposed.

## Module template: one home for each fact (proposal; built on a small module first)

A module is the hub for one real part of the code. A small module is one `module.md` holding the same sections; a large
module is a folder. Each document has one responsibility; a fact lives in exactly one of them, and the others link to it.

| Document | Holds (only) | Does not hold |
|---|---|---|
| `module.md` | identity and scope (what it is and is not), `layer`, `project`, `path`, parent and sub-modules, owners, the module's Known / Unknown / Limitations summary, links to the rest | any detail that has a document below |
| `architecture.md` | static structure: components, packages and classes, how they fit, patterns used, the accepted decisions (links to ADRs) | runtime steps, endpoints, tables |
| `flows.md` | dynamic behaviour: each main flow step by step, with the components and tables it touches (links, not copies) | structure, endpoint contracts |
| `interfaces.md` | every entry point: REST endpoints (method, path, permission, request, response, errors, handler), screens, jobs, events, scripts | how they work inside (that is flows) |
| `data.md` | tables and columns owned or read, keys, relations, the migrations that created them | business flow |
| `dependencies.md` | modules it uses and that use it (by layer), external services and vendors, configuration it reads | its own internals |
| `environments.md` | per environment or code line: which implementation and features it has, differences, and the port status of each change between environments | history (that is changes) |
| `rules-and-traps.md` | never-break rules and known traps, each with its source | anything else |
| `changes.md` | append-only, newest first: date, kind (develop, enhance, refactor, fix, port), version, environment(s), task id, what changed and which document was updated | current truth (that is the living documents) |

Design of a **change** lives in its task or feature (analysis, design stages), not in the module. When the change is
done, the living documents are updated to the new truth and `changes.md` gets the entry: that is the knowledge capture
checked at done. Backlog is not a document: it is computed from the tasks that name the module.

**Pilot:** a small, recent, tested module first, then a large one to prove the large case and sub-modules;
fix the template after both, then rewrite every module.

## Known, unknown and limitations: no assumptions (owner, 2026-11-27)

Every task and every module states what is known, what is not, and its limits; nothing is assumed. Proposed
enforcement, in layers, so that no single layer has to be perfect:

1. **Required sections** on `task` and `module`: `Known`, `Unknown`, `Limitations` (ACF005 already fails a missing
   section).
2. **A fact needs its source.** Each bullet under `Known` carries a source: a repository path (with line), a document id
   (`EV-…`, `ADR-…`, `T-…`), a URL, or a recorded check (`checked: <query, test or trace> @ <commit or date>`). A
   bullet without one is an error (new rule).
3. **No hedged facts.** Words that mark a guess ("assume", "probably", "likely", "should be", "I think", "seems")
   inside `Known` are an error (new rule, word list configurable per bundle). A guess belongs under `Unknown`.
4. **Unknowns are owned.** Each `Unknown` bullet says how it will be found out and whether it blocks
   (`blocking: yes|no`). The start gate fails while a blocking unknown remains; the hand-off gate fails while any
   blocking unknown remains, and warns for the others. Resolving an unknown moves it to `Known` with its source.
5. **Limitations are explicit.** `Limitations` may be "none known", but never empty; a module's limitations are read
   into every task that names the module (role prompt).
6. **Facts go stale.** A module's `Known` facts carry the commit or date they were checked at; `review_by` marks the
   module stale; an adopter check may compare the module's `path` with commits since (the core reads no git).
7. **The role prompts say it.** Every role: never state a fact without its source; anything not checked goes under
   `Unknown`. The reviewer checks the sources of the task's new facts.

Limits of this enforcement: a source can be cited and still be misread, and the word list can be avoided. The rules
make a missing source visible; only a reviewer catches a wrong one. That is why the reviewer step stays.

## Change list: what is added, removed and kept, and why

| Change | Kind | Why (evidence) |
|---|---|---|
| `history` entries `{status, at, by, note}` | add (I-004 built without `note`) | boards and person backlogs need date, actor and why |
| Base status categories `open`, `in-progress`, `closed`; each project maps its own statuses onto them | add | one task fits every method; every tracker does this (owner chose three) |
| `module.parent` (sub-module), `module.project`, `module.layer`, tree check | add | module hub; real modules nest by path and by layer |
| `modules` link on decision, rule, incident | add | everything about a module reachable from it |
| `ackit module show` | add | the hub view, computed from links stored on items |
| Task `parent` (sub-task), `assignee`, `project`, `branch`, `tracker_refs` | add | sub-tasks; backlogs; pre-push check finds the task; tracker keys kept |
| `Known`, `Unknown`, `Limitations` with the rules above | add | no assumptions (owner); most past corrections were unchecked claims |
| Status gate (opt-in per repository) | add | a task reached done while its hand-off gate failed |
| Evidence or a person's reason at done | add | task done needed no evidence (T-006) |
| Knowledge capture into modules at done | add | the spec-per-module pattern failed when this step was optional |
| Evidence pointing at proof stored elsewhere (`sources`) | add | a real bundle kept all proof outside the kit |
| Role prompts that drive the work | change | the kit documented work after the fact instead of driving it |
| `ackit board` and backlogs per module and per person, dated, each line linked to its task and reason | add | per assignee, module, project and period, from dated history |
| `ackit migrate` (one-time rewrite of a bundle to 2.0) | add | 2.0 drops old-version support; every bundle is rewritten |
| `epic` type, template, `epic` reference, children-done check, business-analyst ownership of epics | remove | delivery grouping belongs to the tracker; only planners keep epics |
| `feature` required on a task | remove (becomes optional) | one basic task; teams without a feature layer |
| `ackit status` writing plain history strings | remove (old entries stay readable) | replaced by dated entries |
| `feature`, `issue`, decisions, journals, sessions, reviews, evidence, support types, gates, trust and staleness | keep | in use; unchanged except where listed |
| Release, sprint, milestones, due dates, sub-task trees, board state, two-way tracker sync | not added | planning stays in the tracker |

## Research gaps and how to close them

- Not read (JavaScript pages, missing pages or too large): Linear workflow categories, Jira status categories and report
  internals, Notion status groups, Logseq, Obsidian Kanban plugin. None of the decisions above depends on them alone.
  A browser session on public documentation pages would close them.
- Field names came through a page summariser; exact names should be checked on raw files before the design copies any.
- Real data would test two assumptions: how a real tracker actually uses epics and modules (read-only), and whether
  module hubs and boards work on a real bundle (a real bundle with 14 modules is the natural pilot).

## State (2026-11-27)

I-004 built and tested (477 passed, 7 skipped), uncommitted, in progress; a consumer that reads plain statuses fails with it until
it reads both history shapes. All F-006 stages are draft; no F-006 code before this analysis is signed off.

## Open questions

1. Step 0: may a consumer be changed to read both history shapes (recommended), or should the kit keep plain entries?
2. Epic: removed directly in 2.0 with `ackit migrate` (proposed), or a warning in 1.5 first?
3. Rules 5 and 6: warnings in 1.5 and errors in 2.0 (proposed), or errors at once when the status gate is on?
4. Categories: accept `todo`, `active`, `on-hold`, `review`, `done`, `cancelled`?
5. Knowledge capture (new, rule 6): wanted, and in what form (journal entry, Sources line, or a section on the task)?
6. `assignee`: free text, or checked against a list the bundle declares?
7. Moves recorded before I-004: undated on a board (proposed)?
