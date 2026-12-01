---
type: reference
title: Adopting ACF in a repository
description: Step-by-step adoption guide for a new project
status: draft
generated:
  by: ackit-dev/agent
  at: '2026-11-17T15:14:03Z'
---

# Adopting ACF in a repository

For any repository, any host, any team size. Time to a valid bundle: minutes. Time to a trusted one: as long as the humans take to review.

## 1. Install

```bash
python3 -m venv .venv && .venv/bin/pip install "git+https://github.com/bhuvanesh38-dev/ackit@v2.0.0"
```

The name `ackit` on PyPI belongs to another project: do not run `pip install ackit`. Install from the repository (tag `v2.0.0`) or a checkout.

## 2. Scaffold

```bash
ackit init . --yes                  # accept inferred answers
ackit init . --answers my-answers.yaml    # or answer non-interactively (see adopters/example/answers.yaml)
ackit init .                        # on a terminal: asks only what it cannot infer
```

`init` detects the stack (java-spring, node-react, python, go, otherwise generic), discovers modules (Gradle, Maven, npm workspaces, or directories with a manifest), picks small or large, and writes `context/` with the entry, index, log, product, tech-stack, workflow, architecture, responsibilities, the pack's default rules, and an ADR for adopting ACF. Everything is `draft`.

## 3. Make it true

Edit the drafts. Each type has a template with a guide comment and rules (`docs/DOC-TYPES.md`). In order of value:

1. `workflow.md`: run every command and fix it. Wrong commands are the commonest way context misleads an agent.
2. `AGENTS.md` and `rules/`: keep the never-break rules, each with its Why; delete the pack rules you do not hold.
3. `product.md`, `architecture.md`, and (large repos) one `modules/<name>.md` each.
4. `responsibilities.md`: put real people against roles.

## 4. Verify

```bash
ackit verify context/rules/no-secrets-in-repo.md --by human:alice --status stable
ackit index --bundle context --write
ackit validate context --strict
```

A document is `stable` only when a human verified it (ACF011).

## 5. Enforce

- Pre-commit: see `hooks/pre-commit` and `.pre-commit-hooks.yaml`.
- CI: `ci/` has neutral snippets for common hosts; the one command is `ackit validate context --strict`.
- Tune: `context/ackit.yaml` (`agents_md_max_lines`, `links`, `severity: {CODE: error|warn|off}`).

## 6. Work with it

```bash
ackit new feature "Export to CSV" --tier small      # or --tier large for a staged folder
ackit check --gate start --item F-001 --role developer
ackit prompt developer --item F-001                 # role prompt; add --explain to see what was pulled in
ackit check --gate handoff --item F-001
```

Per work item, write what the role's `outputs.md` lists: test evidence, review, journal entries, a session entry. A session entry heading is `## YYYY-MM-DD (Day, Www) - branch @ sha - title` (`@ none` when no commit); ACF045 warns on a different shape, and `severity: {ACF045: error}` in `ackit.yaml` makes it an error.

If you need an `on-hold` status next to `blocked`, add this block to `ackit.yaml` (it replaces the `work` set; `in-progress -> on-hold -> in-progress` is legal, `on-hold -> done` is not):

```yaml
status_sets:
  work:
    values: [draft, ready, in-progress, on-hold, blocked, in-review, done, cancelled]
    initial: draft
    transitions:
      draft: [ready, cancelled]
      ready: [in-progress, draft, cancelled]
      in-progress: [in-review, on-hold, blocked, cancelled]
      on-hold: [in-progress, cancelled]
      blocked: [in-progress, cancelled]
      in-review: [done, in-progress]
      done: []
      cancelled: []
    category: {draft: open, ready: open, in-progress: in-progress, on-hold: in-progress, blocked: in-progress, in-review: in-progress, done: closed, cancelled: closed}
    evidence: {done: required, cancelled: none}
    human_verified: []
```

## 7. Roles

Use the built-in roles (`ackit role list`) as they are; override a part in `context/roles/<role>/` (for example `rules.md`); or `ackit role new <name>` for a new role (fill `role.yaml`, then `ackit validate`). Read `prompt-guide.md` of a role before tuning its prompt.

### Suggested agent per role

Each built-in role has an optional `suggested_agent: {capability: high|standard|fast, reasoning: deep|normal, independent_of: <role>}` in its `role.yaml`. It is vendor-neutral on purpose: map the tiers to real models in your own configuration (see `adopters/example/agent-map.yaml`). Override a role's suggestion for your repository with a `context/roles/<role>/role.yaml` containing just the key. `ackit role list` and `ackit prompt <role> --explain` show it; `ackit role list --json` is for tools. `independent_of` asks for a different agent than the one that played that role, for example the reviewer other than the developer.

## 8. Migrating an existing store

Write a mapping file (see `adopters/example/mapping.yaml`) and run `ackit import <source> --mapping map.yaml --dest context --dry-run`, then without `--dry-run`. Imported documents are drafts; the report lists placeholders to fill. The source is only read. In a mapping's `dest`, `{stem}`, `{parent}` (the source folder name), `{rel}` and `{id}` are available, and relative markdown links to imported files are rewritten to the new places.

## 9. Keep it alive

Each document type names who updates it and when. Stale documents warn (`review_by`); a maintainer runs `ackit prompt maintainer` for a periodic pass. History goes in journals and ADRs, never into living documents.

## 10. Moving a bundle to ACF 2.0

ACF 2.0 is a major version: a bundle with a lower `acf_version` fails ACF014 and names `ackit migrate`. There is no compatibility mode. Move once, in this order:

`tools/history-from-git.py` is not part of the installed package (standard library only): take it from the repository at the release tag (`tools/history-from-git.py` at `v2.0.0`, or a checkout) and run it from your code repository.

```bash
python3 tools/history-from-git.py --bundle context --out /tmp/dates.json   # optional: dates old history entries from git (the core runs no git)
ackit migrate --bundle context --dry-run                                     # lists what would change; writes nothing
ackit migrate --bundle context --history-dates /tmp/dates.json               # the one rewrite (leave the option out if you skipped the step above)
ackit index --bundle context --write
ackit validate context --strict
```

What `ackit migrate` does and does not do: it sets `acf_version: "2.0"` and `migrated: {from, at, closed_without_history}` in the root index (the last key lists the closed tasks and issues that have no `history`; `--dry-run` shows it); turns `epic:` on a feature into `tracker_refs: [{kind: epic, key}]`; turns epic documents into `reference` documents under `reference/epics/`; renames the module section `Responsibility` to `Scope`; and adds empty `Known`, `Unknown`, `Limitations` headings to modules and to tasks that are not closed. It writes no content it cannot derive, and it keeps line endings and the rest of each file. Anything that needs a person is listed (a file the parser cannot read included) and the exit code is 1; a write that fails part-way ends with a message and exit 2, and a rerun is safe; run it again after fixing by hand and it lists what is still open (on a bundle already at 2.0 it rewrites nothing). Entries that git cannot date stay plain strings and show as "undated" on a board.

After it, a person does the rest:

1. Fill `Known`, `Unknown` and `Limitations` on every open or in-progress task and on every module (they fail ACF053 past `draft` while `Limitations` is empty); a module part (step 4) needs `## Known` and `## Unknown` too. A `Known` bullet carries its source (a repository path written in backticks, such as `` `package.json` `` or `` `src/app.py:12` ``; a document id, a link or `checked: <check> @ <commit or date>`, and on a module or a module part also `@ <commit or date>`) and no word like "probably"; an `Unknown` bullet says `find: ...` and `blocking: yes|no`. Anything not checked goes under `Unknown`.
2. Closed tasks and issues dated before `migrated.at`, and the closed ones with no `history` at all (listed in `migrated.closed_without_history`), are history and are exempt from the new work rules (a closed item with a history that does not end in its status is not exempt: add a history ending in that status, or an `evidence_waiver`); from now on a closed task needs a passing `test-evidence` or an `evidence_waiver` a person wrote, and, when it names modules, a changes entry per module or a `## Knowledge capture` section.
3. If the bundle replaced the `work` status set under `status_sets`, add its `category` and `evidence` maps (section 6 shows the shape); every status must be mapped (ACF046).
4. Rewrite each module to the new template: one file for a small module, or `modules/<slug>/module.md` with parts (`architecture`, `flows`, `interfaces`, `data`, `dependencies`, `environments`, `rules-and-traps`, `changes`) for a large one; `ackit new module "Core" --set path=src --set id=M-core` then `ackit new module-part "Flows" --set module=M-core --set part=flows` write them from their templates (`module` is the module's id, not its path); `## Scope` is the module's brief intro (what it is, why it exists, what it is not); every part needs `## Boundary` (a `- Covers:` bullet and at least one `- Not here:` bullet naming the part that owns it, ACF056; the template writes it from the kit's definition of each part, SPEC section 5), `## Known` (bullets with a source and `@ <commit or date>`, or `none`) and `## Unknown` (bullets with `find:` and `blocking:`, or `none`), and a part without them fails ACF005; a folder module with parts lists them in `## Parts`, one `- [<part>](<part>.md): <what it owns>` bullet per part file (ACF057; `ackit new module-part` adds the line, so a part made by hand needs its line added); a module with parts must be a folder, so move `modules/core.md` to `modules/core/module.md` first (ACF016; `ackit new module-part` refuses a one-file module and says so). A new module that will have parts is created as a folder: `ackit new module <title> --folder`.
5. A consumer that reads `history` entries as plain strings, or requires `feature` on a task, must be changed first (section 11 lists what 2.0 changes for a tool that reads or writes the bundle).
6. Rehearsed on copies of eight real bundles (1.1, 1.3 and 1.4; `migrate` takes any of them directly, no intermediate step): the errors left after `ackit migrate` were ACF053 on tasks that are `in-progress` or `in-review` (step 1: write `none known` under `Limitations`; under `Known` and `Unknown` write `none` when there is nothing to state, else the bullets) and ACF046 on a bundle that replaced the `work` status set (step 3). Every other error the 1.x bundle showed, ACF005 (the new headings) and ACF054 (closed before the migration, a close with no `history` included: it is named in `migrated.closed_without_history`), went away with `ackit migrate` alone; so did the ACF003 warning (the removed `epic` type).
7. Warnings that the bundle already had before the move are not caused by it, but `--strict` fails on them: ACF008 for a link whose target is not in the bundle (a path that left the bundle, such as `../README.md`, or a file never written): point the link at an existing file, remove it, or set `links: off` in `ackit.yaml`; ACF045 for a session heading of another shape: rewrite it as `YYYY-MM-DD (Day, Www) - branch @ sha - title` (`@ none` when there is no commit), or set `severity: {ACF045: off}`. ACF025 on an open task whose `Known` or `Unknown` is still empty goes with step 1.

### Projects and the status gate

One bundle may serve several repositories. Name them as projects in `ackit.yaml`; each project may replace the status sets and turn the status gate on for itself (a project's keys win over the bundle's):

```yaml
projects:
  web:
    repositories: [web-app]
    status_gate: {enabled: true, on: [in-review, done]}
  batch:
    repositories: [batch-jobs]
status_gate: {enabled: false, on: [in-review, done]}
```

A document names its project with `project: web` (a module, a task, an issue or a feature). With the gate enabled, `ackit status <id> in-review` runs the hand-off gate first and refuses the move when it fails. Without a `projects` block, project ids are the repository ids of the `environment_registry`, else free text.

### Branch to task: a pre-push check

The kit declares the link, your hook enforces it (the core runs no git). A task carries `branch: <its work branch>`; `ackit task for-branch <branch>` prints the tasks that name it and exits 1 when none does. Run it from a `process_checks` entry so a push from a branch with no task is refused:

```yaml
process_checks:
  - name: branch-has-task
    level: block
    when: pre-push
    run: [sh, -c, 'ackit task for-branch "$(git branch --show-current)" --bundle "{bundle}"']
    description: the branch being pushed names a task
```

Then `ackit checks run --when pre-push --bundle context` from the pre-push hook runs it. To also run the task's hand-off gate, follow it with `ackit check --gate handoff --item <id>` for the id `ackit task for-branch --json` printed.

### Boards and backlogs

Read-only, computed from the bundle: `ackit module show M-core --with-sub`, `ackit board --last week --group-by assignee`, `ackit board --module M-core --with-sub --mode done --last month`, `ackit backlog --person alice`. Moves recorded before 2.0 without a date are counted apart ("undated: N"); record new moves with `ackit status <id> <status> --note "<why>"` (the actor comes from `--by` or `$ACKIT_AUTHOR`).

## 11. Driving the kit from a tool

A tool that starts agent jobs (an orchestrator, a CI job, a bot) uses the kit through its CLI only; the kit never imports or calls the tool.

| Step | Call | On failure |
|---|---|---|
| Intake (work item known) | `ackit check --gate start --item <id> --role developer --json` | park the job; surface the failed checks |
| Prepare / code | `ackit prompt developer --item <id> --budget <chars>` (`--explain` logs which documents shaped it) | use the output as the system prompt; add the code-task text |
| Test | `ackit prompt tester --item <id>`; write `test-evidence` | `result: fail` blocks the hand-off |
| Review | `ackit prompt reviewer --item <id>` and, when the change touches auth, input or data, `ackit prompt security --item <id>`; write `review` records | `verdict: blocked` stops the job |
| Hand-off | `ackit check --gate handoff --item <id> --json`, then `ackit validate <bundle> --strict` | do not open the pull request; list the failed checks under "Needs a person" |

Exit codes: 0 pass, 1 fail, 2 usage error. `--json` gives `{gate, item, passed, checks: [{name, level, detail}]}`. A team that wants a different reviewer drops `roles/reviewer/rules.md` into the bundle; custom roles work the same way (`ackit role new`).

**What the tool writes.** At the end of a job: the session entry, test evidence, review records, a journal entry for each decision and a hand-off, plus status moves through `ackit status <id> <status> --bundle <path>`, which checks the transition and records `history`. Rendering through `ackit new <type>` keeps frontmatter and sections valid. A session entry lives in `sessions/<author>/<branch>.md` (the file carries `item:` in its frontmatter), under the heading `## YYYY-MM-DD (Day, Www) - branch @ sha - title`, with the labels Done, Faced, Decisions, Build, Next and Blockers; environment and setup facts go under Build. A job's own status maps onto the work status set (draft, ready, in-progress, in-review, done, blocked, cancelled), and a job id goes in `sources` or a custom key (unknown keys are kept). A tool records itself as `generated: {by: <tool>/<version>, at}`; it writes verification as `verified: [{by, at}]` (there is no `last-verified`) and never writes `verified` or `signoff` for a `human:` actor, and leaves committing the context to a person unless configured otherwise. An existing store is brought in with `ackit import` (section 8).

**Stable contract.** The kit keeps these stable: the calls `init`, `new`, `index --write`, `validate [--strict]`, `check --gate start|handoff --json`, `prompt` and `types --markdown`, their exit codes and output shapes (for the types listing: a `## \`type\`` heading per type, `- Required frontmatter:` with backticked keys, `- Statuses:`). A tool keeps the field names it uses in one place and checks them against `ackit types --markdown` at start-up; renames between versions are listed with old and new names in CHANGELOG.md.

**Suggested agent.** `ackit role list --bundle <path> --json` gives each role's `suggested_agent: {capability, reasoning, independent_of}`. Use it as the role default when choosing an agent, below an explicit user choice, mapping `capability` to a model through your own map; honour `independent_of` by not reusing the agent that played that role on the same item.

**Work tracking.** A ticket in any tracker is `external_id` or a `tracker_refs` entry on a feature, task or issue. One run of a task by an agent is an appended `runs` record `{id, at, outcome, tokens?, turns?, commit?, by?}` on that task, not a new document. `points` (scale and limits in `ackit.yaml`) says how to start: at or below `points.auto_start_max` start by itself, up to `points.signoff_max` wait for `signoff`, above it split the item (ACF032).

**What 2.0 changes for a tool written against 1.x.**

- `history` entries written by `ackit status` and `ackit verify --status` are mappings `{status, at, by, note}` (ADR-0024); old entries stay plain strings, so a reader must accept both shapes.
- `feature` is optional on a `task` (ADR-0027); a schema check that requires it rejects a task without one.
- There is no `epic` type (ADR-0031): after `ackit migrate` an epic is a `reference` document under `reference/epics/` and a `tracker_refs` entry `{kind: epic, key}` on the feature.
- A task needs the sections `Known`, `Unknown` and `Limitations`, a module `Scope`, `Known`, `Unknown`, `Limitations` and `Owners` (ADR-0025, ADR-0028), a module part `Boundary`, `Known` and `Unknown`, and a folder module with parts a `## Parts` map (ADR-0036); a record written without them fails ACF005, ACF056 or ACF057.
- A closed task or issue whose status needs evidence needs a passing `test-evidence` or a person's `evidence_waiver` (ACF054); setting `status: done` directly, without a record, is an error. With the status gate enabled for the item's project, `ackit status` refuses a move to a configured status when the hand-off gate fails; writing the status directly bypasses the gate.
- A bundle below 2.0 fails ACF014 until `ackit migrate` moves it (ADR-0032).

## Who does what

| Document | Writes | Reviews | Signs off |
|---|---|---|---|
| product, feature requirements | business analyst | human owner | human owner |
| architecture, module, ADR, tech stack | architect | code reviewer | human owner |
| workflow, runbook, incident | devops | developer | human owner |
| design spec | designer | developer, business analyst | human owner |
| tasks, sessions, handoff | developer | code reviewer | code reviewer |
| test evidence, issues | tester | code reviewer | code reviewer |
| security review | security reviewer | developer | code reviewer |
| rules, responsibilities | maintainer | human owner | human owner |
