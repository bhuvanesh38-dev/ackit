---
type: feature-stage
title: 'Analysis: Shared store: design and build'
status: signed-off
signoff:
  by: human:kit-owner
  at: '2026-11-20T11:42:43Z'
feature: F-002
stage: analysis
generated:
  by: ackit/1.2.1
  at: '2026-11-20T10:43:49Z'
---

## Problem

The kit's default is a bundle that lives **inside** the repository it describes (`ackit init <repo>` writes `<repo>/context`). Many teams keep context differently: in one repository **outside** the code repositories, serving several code repositories, many code lines (branch families, tenants) and several developers and agents at once. Such a store is usually grown by hand: conventions, shell scripts and a numbered commit and push gate, with no framework that defines or checks it. The kit had no model for what makes a shared store work, so a store of this kind could not be maintained with it.

## Findings

Sources: the design documents, entry file and scripts of a typical shared store, its environment registry, the kit's `SPEC.md` and docs, and a read-only evaluation of such a store against the kit on 2026-11-20 (a sample of files read in full; the rest by counts and grep; token numbers are characters divided by 4). SPEC.md was not read in full: every statement that the kit "has no concept of X" comes from searching the spec and docs, not from reading every line.

### F1. Why a store is a separate repository

Knowledge must not depend on which code branch is checked out; session logs would pollute the code history; the store has its own clean git log. Each tracked code repository gets a project folder in the one store, with a shared folder of per-file symlinks for what all projects share. The wiring into a code clone is per-subpath symlinks into the folder the AI tool reads, installed by a script.

### F2. A branch per code line

The store has one branch per code base line, named like it (`develop/...`, `release/...`); a post-checkout hook switches the store to the branch matching the code branch's base; every other code line reads the store's `main`. A developer writes on a context branch `{git-user}-{code-branch}` and opens a store pull request. Practice moved on from the design document, which still called the store "branch-independent"; the kit's design has to start from the practice.

### F3. The kit lacks the generic registry shape, the branch policy and line scoping

Correction (developer, 2026-11-20): environments and tenants are usually already solved in the adopter's own registry, and the first version of this finding wrongly treated the registry as missing. A registry typically carries a `code_line` per environment, with stages, code repositories, a branch per repository and stage, tenants with domains, and an infrastructure block, and a pluggable reader answers `branch(env_id, repo, stage)`; its default yaml adapter takes the key paths from configuration, so a given file is read without code changes.

Developer direction (2026-11-20): the kit is a generic framework like OKF. Everything an adopter may want differently is configuration, and the kit enforces the adopter's configuration. The kit still ships a basic default: a generic registry shape (default stage, repositories, environments with a branch per repository and stage) and a default branch policy (take an environment, create the work branch from its UAT branch; the store does the same, creating the context branch from the store branch of that environment and stage). An adopter accepts that policy or replaces it, and may map its own registry file onto the generic shape with key paths.

What the kit lacks: the generic registry shape and the default branch policy; and a way to say a document or rule applies to one code line (for example an older and a newer language level), with `validate` and `prompt` able to be asked about a line.

### F4. Process gates

A shared store usually runs numbered commit and push checks. Typically a minority are about context documents (session entry updated, links, journal, index freshness, staleness, entry size, local-only leakage). The rest are about code and process: protected-branch guard, migration naming, immutability of applied migrations, store pull request before the code push, no replacing remote commits. The kit's validator rules are all about documents. The kit's stated position is that process rules belong in `rule` documents, not in tooling. A rule such as "store pull request before code push" is enforced in tooling in practice and is among the most important.

### F5. Developer workspaces

A store keeps a folder per developer with branch context, plans, reviews and samples (in a typical store, nearly half of the Markdown files). The kit has `sessions/<author>/<branch>.md` (SPEC section 3), which covers session logs only.

### F6. Concurrent writers

A store separates writers by developer namespace, a context branch per developer and a pull request, and forbids replacing remote commits. The kit allocates ids in `ackit new` from the current bundle, so two writers on different branches can both create the next id (the round-2 plan accepts a clash "only when bundles merge"). This was not tested.

### F7. Consumers that must keep working

AI tools read fixed paths: Claude Code reads `.claude/CLAUDE.md`, and a store may link `AGENTS.md` there and `rules/` as another folder. The kit's entry cap is 150 lines; a store's entry may be longer.

### F8. What the kit already gives

A per-author, per-branch session layout; `applies_to` and `modules`; an external bundle path; an import mapping layer with an example; role prompts with a token budget; the adopter layer (ADR-0012) that keeps organisation specifics out of the core. The core also never reads outside the bundle and never uses the network (architecture document), which constrains how a registry or a store-to-code pairing check may look at git.

### F9. Conversion data (evaluation, 2026-11-20)

In a typical store a large share of the Markdown maps to ACF types without rewriting; a smaller share needs rewriting and is the highest-value part (the entry, the rules, staged feature folders); the rest is not context (dumps, reports, scripts, personal work product). A pilot import of a small sample gave errors and warnings and invented section stubs. A store's stage names may not match the kit's (analysis, design, plan, tasks, test-plan, journal), so a stage-name mapping is needed.

### Requirements derived

- R1. Code lines and a basic registry, all configurable: a generic registry shape (stages, repositories, environments with a branch per repository and stage, optional extension keys such as tenants) with key-path mapping so an adopter can point it at its own file; a default branch policy (work branch from the environment's UAT branch; store context branch from the matching store branch); documents and rules that can be scoped to lines; `validate` and `prompt` that accept a line. The adopter may replace the policy; the kit enforces what the adopter configured.
- R0. Configuration first: id strategy, paths, line values, gates and the registry mapping are adopter configuration in `ackit.yaml`; no organisation-specific value is in the core.
- R2. A defined pairing between a store branch and a code branch, and a way to express "store pull request before code push" without the core touching the network.
- R3. Developer workspaces that are owned by one author, kept out of shared-knowledge checks and index budgets, and still covered by the append-only rules.
- R4. An id allocation scheme and a duplicate-id check that make concurrent writers safe.
- R5. An extension point for adopter-supplied gates, with levels (block, warn), declared in configuration; every existing check of an adopter mapped to an ACF rule or an adopter gate.
- R6. A compatibility layer: the same `AGENTS.md`, `rules/` and `.claude/` paths for existing consumers; a migration path from an existing layout, including a stage-name mapping.
- R7. Additive change only: existing bundles validate unchanged; version 1.3; everything organisation specific stays under the adopter's overlay in `adopters/`.

## Naming (decided by the developer's rule, 2026-11-20: separate configs, names say the purpose)

Two separate configurations, each its own block in `ackit.yaml` and optionally its own file, so an adopter can change one without touching the other:

- `environment_registry` (file `environment-registry.yaml`): where code lives. Keys: `default_stage`, `repositories`, `environments` (id, repository, per-stage branches), and a free `extensions` map for adopter data such as tenants. Key-path mapping (`source_file`, `key_paths`) lets an adopter point it at its own file.
- `branch_policy` (file `branch-policy.yaml`): how branches are created. Keys: `work_branch.base_stage` (default: the registry's `default_stage`; for example `uat`), `context_branch.base` (`matching-line-branch`), `context_branch.fallback` (`main`), `context_branch.name_pattern` (`{author}-{code_branch}`), `context_branch.required_before_code_push` (true or false).

Other names: a document field `code_lines` (the code lines it applies to; named like a registry's `code_line`; not `lines`, which would read as text lines next to `agents_md_max_lines`; separate from the existing `applies_to`, which narrows by module or role); `id_allocation` (`strategy`: `sequential`, `author-prefixed`, `reserved-range`); `author_workspace` (the per-author area); `consumer_layout` (entry file, rules folder and links that tools such as Claude Code read); `process_checks` (adopter commands with a level, block or warn). Rule: no organisation word (a company, a tool or a customer name) appears in a core name; those live in `adopters/<name>/`. To check in design: `gates` already has a meaning in the kit, so `process_checks` avoids a clash.

## Open questions

Each question has the answer proposed for the design stage; the developer decides.

1. **What is a code line, and who resolves it?** Answered (developer, 2026-11-20): a registry names it (`code_line` on each environment), and a registry reader resolves environment and stage to a branch. The kit takes a code line as an id that documents can be tagged with (`code_lines`) and that `validate` and `prompt` can be given, and ships the generic `environment_registry` shape (R1). Tenants are an adopter extension, not a kit concept. Still to settle in the design: free text or checked against the registry (ADR in `02-design`).
2. **One store branch per line, or one branch with line tags on documents?** Answered: the kit's default policy is branch-per-line (the store branch for an environment and stage, created like the code branch is created from UAT); `lines:` tags on documents are an option an adopter may use instead or in addition.
3. **Registry in the core or in the adopter?** Answered (developer, 2026-11-20): the core ships a basic generic registry shape and the default branch policy; the content and any replacement policy belong to the adopter. An adopter maps its own registry file onto the shape; an existing registry reader that reads the generic shape is the reference for the key-path mapping.
4. **Process gates: how far should the core go?** Proposed: the core defines the gate contract (name, level, command as an argument list, exit-code meaning) and runs adopter-supplied commands; the core itself stays offline and has no organisation-specific check. The code and process checks become the adopter's checks; the document checks become ACF rules or are already covered by them.
5. **Id scheme for concurrent writers.** Proposed: keep readable ids but make `ackit new` take an author prefix or a reserved range from configuration, and add a duplicate-id check that runs when branches merge. The alternative (random ids) loses readability. Decide in the design stage with a test.
6. **Must `AGENTS.md` and `rules/` stay exactly where they are?** Proposed: yes. The kit already uses `rules/<slug>.md`; the entry moves to the 150-line budget by splitting rows into rule documents, and `.claude/` symlinks remain adopter-wired.
7. **Order of delivery.** Proposed: R7 and R4 first (additive, small), then R1 and R3, then R5, then R6, so that a pilot can start on a useful subset before the compatibility work is done.
