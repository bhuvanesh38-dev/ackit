---
acf_version: "2.0"
migrated:
  from: '1.4'
  at: '2026-11-28T09:19:19Z'
---

# ackit - context index

Progressive disclosure: read `AGENTS.md` first, then only what the task needs. Regenerate with `ackit index --write`.

## Entry and core

- [ackit - agent entry](/AGENTS.md) - A tool-neutral standard, templates, validator and role-prompt generator for keeping agent context in any repository.
- [ackit architecture](/architecture.md) - Components and data flow
- [ackit](/product.md) - Why the kit exists and for whom
- [ackit responsibilities](/responsibilities.md) - Who is responsible for what (RACI)
- [ackit tech stack](/tech-stack.md) - Languages, frameworks and infrastructure
- [ackit workflow](/workflow.md) - Build, test and review flow

## Rules

- [R-blast-radius: Check callers before editing a shared symbol](/rules/blast-radius.md)
- [R-evidence-before-done: No work item is done without evidence](/rules/evidence-before-done.md)
- [R-no-adopter-specifics-in-core: No adopter specifics in the core](/rules/no-adopter-specifics-in-core.md)
- [R-no-secrets-in-repo: No secrets in the repository](/rules/no-secrets-in-repo.md)
- [R-no-shell-true: No shell=True with dynamic input](/rules/no-shell-true.md)
- [R-record-decisions: Record structural decisions with the reason](/rules/record-decisions.md)
- [R-spec-registry-tests-agree: SPEC, registry and tests change together](/rules/spec-registry-tests-agree.md)
- [R-surgical-changes: Change only what the work item needs](/rules/surgical-changes.md)
- [R-typed-boundaries: Validate data at the boundary](/rules/typed-boundaries.md)
- [R-validate-before-commit: Validate the bundle before committing](/rules/validate-before-commit.md)

## Work

- [F-001: Package and publish the kit](/work/features/F-001-pypi-packaging.md) - Installable wheel and a pre-commit hook entry
- [Analysis: Shared store: design and build](/work/features/F-002-shared-store/01-analysis.md)
- [Design: Shared store: design and build](/work/features/F-002-shared-store/02-design.md)
- [Plan: Shared store: design and build](/work/features/F-002-shared-store/03-plan.md)
- [Tasks: Shared store: design and build](/work/features/F-002-shared-store/04-tasks.md)
- [Test-Plan: Shared store: design and build](/work/features/F-002-shared-store/05-test-plan.md)
- [F-002: Shared store: design and build](/work/features/F-002-shared-store/feature.md) - Code lines and registry, store-to-code pairing, developer workspaces, concurrent writers, process gates, compatibility layer
- [Analysis: One owner for each gate check](/work/features/F-003-one-owner-for-each-gate-check/01-analysis.md)
- [Design: One owner for each gate check](/work/features/F-003-one-owner-for-each-gate-check/02-design.md)
- [Plan: One owner for each gate check](/work/features/F-003-one-owner-for-each-gate-check/03-plan.md)
- [Tasks: One owner for each gate check](/work/features/F-003-one-owner-for-each-gate-check/04-tasks.md)
- [Test-Plan: One owner for each gate check](/work/features/F-003-one-owner-for-each-gate-check/05-test-plan.md)
- [F-003: One owner for each gate check](/work/features/F-003-one-owner-for-each-gate-check/feature.md) - Give each check of an adopter's gate exactly one owner (kit core, adopter overlay or store script), build the generic checks, prove equivalence with the live gate
- [Analysis: Support and per-environment knowledge](/work/features/F-004-support-and-per-environment-knowledge/01-analysis.md)
- [Design: Support and per-environment knowledge](/work/features/F-004-support-and-per-environment-knowledge/02-design.md)
- [Plan: Support and per-environment knowledge](/work/features/F-004-support-and-per-environment-knowledge/03-plan.md)
- [Tasks: Support and per-environment knowledge](/work/features/F-004-support-and-per-environment-knowledge/04-tasks.md)
- [Test-Plan: Support and per-environment knowledge](/work/features/F-004-support-and-per-environment-knowledge/05-test-plan.md)
- [F-004: Support and per-environment knowledge](/work/features/F-004-support-and-per-environment-knowledge/feature.md) - Doc types and layout for ticket resolutions and per-environment, per-tenant feature documentation, validated against the environment registry
- [F-005: Session heading shape rule](/work/features/F-005-session-heading-shape-rule.md) - Enforce the session entry heading shape (date, day and week, branch, sha, title) as an opt-in-severity rule; document on-hold as a bundle-level status
- [Analysis: Modules, basic tasks and boards](/work/features/F-006-modules-tasks-and-boards/01-analysis.md)
- [Design: Modules, basic tasks and boards](/work/features/F-006-modules-tasks-and-boards/02-design.md)
- [Plan: Modules, basic tasks and boards](/work/features/F-006-modules-tasks-and-boards/03-plan.md)
- [Tasks: Modules, basic tasks and boards](/work/features/F-006-modules-tasks-and-boards/04-tasks.md)
- [Test-Plan: Modules, basic tasks and boards](/work/features/F-006-modules-tasks-and-boards/05-test-plan.md)
- [F-006: Modules, basic tasks and boards](/work/features/F-006-modules-tasks-and-boards/feature.md)
- [F-007: ACF 2.0 release: finish, prove, adopt](/work/features/F-007-acf-2-0-release.md)
- [I-001: Role profiles have no suggested agent or model](/work/issues/I-001-role-profiles-have-no-suggested-agent-or-model.md)
- [I-002: ACF 1.2: points, runs and four kit friction fixes](/work/issues/I-002-acf-1-2-points-runs.md) - ACF 1.2 adds optional points and runs; ackit gains --slug, status and history on create
- [I-003: Kit friction found while dogfooding (round 2)](/work/issues/I-003-kit-friction-round2.md)
- [I-004: Status moves record no date or actor](/work/issues/I-004-status-moves-record-no-date-or-actor.md)
- [I-005: Nested wrong config shapes raise a traceback](/work/issues/I-005-nested-wrong-config-shapes-raise-a.md)
- [T-001: Baseline and guard for old bundles](/work/tasks/T-001-baseline-and-guard.md)
- [T-002: id_allocation with reserved ranges](/work/tasks/T-002-id-allocation.md)
- [T-003: environment_registry model, reader and validation](/work/tasks/T-003-registry-model.md)
- [T-004: branch_policy model and pure resolvers](/work/tasks/T-004-branch-policy.md)
- [T-005: ackit branch resolve and an adopter mapping proof](/work/tasks/T-005-branch-resolve-command.md)
- [T-006: code_lines field, --code-line and ACF035](/work/tasks/T-006-code-lines.md)
- [T-007: author_workspace and ACF036](/work/tasks/T-007-author-workspace.md)
- [T-008: process_checks contract and ackit checks run](/work/tasks/T-008-process-checks.md)
- [T-009: consumer_layout and ackit link --check](/work/tasks/T-009-consumer-layout.md)
- [T-010: Adopter overlay content](/work/tasks/T-010-first-adopter-content.md)
- [T-011: Documentation and ACF 1.3 release](/work/tasks/T-011-docs-and-release.md)
- [T-012: Run the adopter's gate through process_checks (stdin pass, scope, placeholders)](/work/tasks/T-012-run-the-adopter-s-gate-through.md)
- [T-013: Ownership table and overlay configuration](/work/tasks/T-013-ownership-table-and-overlay.md)
- [T-014: Equivalence harness and safety](/work/tasks/T-014-equivalence-harness-and-safety.md)
- [T-015: Commit-mode cases](/work/tasks/T-015-commit-mode-cases.md)
- [T-016: Push-mode cases and wrapper limits](/work/tasks/T-016-push-mode-cases-and-wrapper-limits.md)
- [T-017: Results, evidence and criterion 3](/work/tasks/T-017-results-evidence-and-criterion-3.md)
- [T-018: Support types and templates](/work/tasks/T-018-support-types-and-templates.md)
- [T-019: Vocabularies and rules ACF043 ACF044](/work/tasks/T-019-vocabularies-and-rules-acf043-acf044.md)
- [T-020: Support role](/work/tasks/T-020-support-role.md)
- [T-021: Docs and format 1.4](/work/tasks/T-021-docs-and-format-1-4.md)
- [T-022: Pilot with real resolutions](/work/tasks/T-022-pilot-with-real-resolutions.md)
- [T-023: ACF045 session heading rule and the on-hold status documentation](/work/tasks/T-023-acf045-and-on-hold-docs.md)
- [T-024: History note on status moves, and finish I-004](/work/tasks/T-024-history-note-and-i004.md)
- [T-025: Status categories, projects and the status-set resolver](/work/tasks/T-025-status-categories-and-projects.md)
- [T-026: Status gate on moves, and the verify transition check](/work/tasks/T-026-status-gate.md)
- [T-027: Module hub: fields, folder modules, module parts and changes entries](/work/tasks/T-027-module-hub-and-parts.md)
- [T-028: Trees and the basic task fields](/work/tasks/T-028-trees-and-task-fields.md)
- [T-029: Known, Unknown and Limitations rules and gate checks](/work/tasks/T-029-known-unknown-limitations.md)
- [T-030: Evidence or a person's reason at close, and knowledge capture](/work/tasks/T-030-evidence-at-close-and-capture.md)
- [T-031: Module show, board and backlogs](/work/tasks/T-031-module-show-board-backlog.md)
- [T-032: Remove epic, ACF 2.0 and ackit migrate](/work/tasks/T-032-remove-epic-and-migrate.md)
- [T-033: Role prompts that drive the work](/work/tasks/T-033-role-prompts.md)
- [T-034: SPEC and docs for 2.0, decision records, migrate the kit bundle](/work/tasks/T-034-spec-docs-and-kit-migration.md)
- [T-035: Parts state their own facts](/work/tasks/T-035-parts-state-their-own-facts.md)
- [T-036: Module path_exclude](/work/tasks/T-036-module-path-exclude.md)
- [T-037: Module template text: tests, defects, doc disagreements](/work/tasks/T-037-module-template-text.md)
- [T-038: Support role module duties](/work/tasks/T-038-support-role-module-duties.md)
- [T-039: Release text: orchestrator name and version 2.0.0](/work/tasks/T-039-release-text-and-version.md)
- [T-040: Migration rehearsals on eight real bundles](/work/tasks/T-040-migration-rehearsals.md)
- [T-041: Clean install and smoke test in containers](/work/tasks/T-041-clean-install-smoke.md)
- [T-042: Pilots against the final template](/work/tasks/T-042-pilots-final-template.md)
- [T-043: Independent release review](/work/tasks/T-043-release-review.md)
- [T-044: Remove private names and reword the documents](/work/tasks/T-044-generic-names.md)
- [T-045: Module structure: brief intro and part boundaries](/work/tasks/T-045-module-structure.md)

## Decisions

- [ADR-0001: Adopt the Agent Context Format](/decisions/ADR-0001-adopt-the-agent-context-format.md) - Why this repository keeps agent context as ACF
- [ADR-0002: ACF is a profile of OKF v0.2](/decisions/ADR-0002-acf-is-a-profile-of-okf.md) - Define ACF as an OKF profile.
- [ADR-0003: A fixed type vocabulary with per-type sections and ownership](/decisions/ADR-0003-a-fixed-type-vocabulary-with-per-type.md) - A fixed vocabulary of 23 types, each with required frontmatter, required sections, a status set and an owner; extensible under `types:` in `ackit.yaml`.
- [ADR-0004: Three layers: small entry, generated index, records](/decisions/ADR-0004-three-layers-small-entry-generated-index.md) - AGENTS.md (budgeted, one row per document), a generated index.md, and records loaded on demand.
- [ADR-0005: Stack packs are data directories](/decisions/ADR-0005-stack-packs-are-data-directories.md) - A pack is a directory with `pack.yaml`, optional rules and template overrides; `--pack-dir` adds packs.
- [ADR-0006: Role profiles are separate from stack packs, with overlays and custom roles](/decisions/ADR-0006-role-profiles-are-separate-from-stack.md) - Roles are directories (`role.yaml`, prompt, rules, checklist, outputs, prompt-guide). A bundle's `roles/<role>/` overrides any single part; `ackit role new` defines a new role; `extends` inherits missing parts.
- [ADR-0007: Enforcement through coded rules and gates](/decisions/ADR-0007-enforcement-through-coded-rules-and-gates.md) - `ackit validate` with codes ACF001 upward; `ackit check --gate start|handoff`.
- [ADR-0008: Agent output is draft until a human verifies it](/decisions/ADR-0008-agent-output-is-draft-until-a.md) - `stable` and `accepted` require a `verified` entry by a `human:` actor (ACF011); editing drops it.
- [ADR-0009: History lives in journals and decision records, not in living documents](/decisions/ADR-0009-history-lives-in-journals-and-decision.md) - Living documents state current truth; journals (newest first, never edited) and ADRs (superseded, not edited) hold the why and the corrections.
- [ADR-0010: Python, argparse, Jinja2, PyYAML](/decisions/ADR-0010-python-argparse-jinja2-pyyaml.md) - Python 3.12, argparse, Jinja2 and PyYAML.
- [ADR-0011: Import through mapping files; imported documents stay draft](/decisions/ADR-0011-import-through-mapping-files-imported-documents.md) - `ackit import` maps files by glob, preserves unknown keys (clashes become `source_*`), stubs missing sections, records `sources`, and writes drafts.
- [ADR-0012: Agnostic core; adopter specifics only in adopters](/decisions/ADR-0012-agnostic-core-adopter-specifics-only-in.md) - The core (spec, templates, roles, packs, validator) names no company, repository, tool or host; hosts and ticket tools appear only as neutral examples. Adopter-specific rules, mappings, answers and overlays live under `adopters/<adopter>/`, marked as examples; `adopters/example/` is a starting point.
- [ADR-0013: Own format with an OKF adapter, superseding ADR-0002](/decisions/ADR-0013-own-format-with-an-okf-adapter.md) - ACF 1.0 stands alone; OKF v0.2 interop through an adapter
- [ADR-0014: Points and runs are optional fields, not new types](/decisions/ADR-0014-points-and-runs-are-optional-fields.md) - points and runs are optional validated fields on task and issue; a ticket is external_id; a job is a runs record
- [ADR-0015: The environment registry and the branch policy are two separate configurations](/decisions/ADR-0015-registry-and-branch-policy-are-two-configs.md) - The core ships a generic environment_registry shape (with key-path mapping onto an adopter's own file) and a separate branch_policy; adopters accept the defaults or replace them
- [ADR-0016: The core declares, validates and resolves; callers read git and act](/decisions/ADR-0016-the-core-declares-and-resolves-callers-act.md) - Branch policy and process checks stay offline in the core as pure resolution and validation; creating branches, reading git and any network call belong to the caller or to adopter commands; the registry file is the one opt-in local read outside the bundle
- [ADR-0017: Code lines are a separate document field, not an extension of applies_to](/decisions/ADR-0017-code-lines-are-a-separate-document-field.md) - Documents carry an optional code_lines list; validate and prompt accept a code line; ids are checked against the registry when one is configured
- [ADR-0018: Concurrent writers use reserved id ranges per author](/decisions/ADR-0018-concurrent-writers-use-reserved-id-ranges.md) - id_allocation offers sequential (default) and reserved-range strategies; author-prefixed ids are not shipped because they change the id patterns
- [ADR-0019: Process checks, author workspaces and consumer layout are adopter configuration](/decisions/ADR-0019-adopter-process-checks-author-workspace-layout.md) - The core defines a contract for adopter process checks, an owned per-author workspace and a configurable consumer layout; every organisation-specific value lives in the adopter's own overlay under adopters/
- [ADR-0020: Authors without an id range are refused; ranges are assigned through the shared file](/decisions/ADR-0020-author-ranges-are-refused-not-guessed-and-assigned.md) - Restates ADR-0018 without its stale consequence. An author with no range is refused, never given sequential ids; ackit ids assign adds the next free range to ackit.yaml
- [ADR-0021: Ticket links stay in the tracker](/decisions/ADR-0021-ticket-links-stay-in-the-tracker.md) - A ticket in any tracker keeps its sub, duplicate and related relations in that tracker; the kit links tickets only through external_id and the tickets list
- [ADR-0022: Work statuses have three base categories, and projects define their own](/decisions/ADR-0022-work-statuses-have-three-base-categories.md) - Gates, boards and backlogs read one of three base categories (open, in-progress, closed); a project maps its own status names onto them and says which closed statuses need evidence
- [ADR-0023: The status gate refuses a move when the hand-off gate fails](/decisions/ADR-0023-the-status-gate-refuses-a-move.md) - With the gate enabled for a project, ackit status and ackit verify --status run the hand-off gate before a move to a configured status and refuse it when the gate fails; verify --status now checks the transition table
- [ADR-0024: History entries carry the date, the actor and a note](/decisions/ADR-0024-history-entries-carry-the-date-the.md) - A history entry may be a mapping {status, at, by, note}; ackit status writes it, earlier entries are kept as written
- [ADR-0025: A module is a hub: a folder of parts with one home for each fact](/decisions/ADR-0025-a-module-is-a-hub-a.md) - A module is a hub with optional parent, project and layer; a large module is a folder whose parts are module-part documents, each fact in one home
- [ADR-0026: Parent links on tasks and modules form checked trees](/decisions/ADR-0026-parent-links-on-tasks-and-modules.md) - parent on a task or a module must exist, have the same type, make no loop and stay within trees.max_depth (default 5)
- [ADR-0027: The task is basic: feature optional, tracker links kept](/decisions/ADR-0027-the-task-is-basic-feature-optional.md) - feature is optional on a task; a task may carry parent, assignee, project, branch, tracker_refs and evidence_waiver; ackit task for-branch finds a task by its branch
- [ADR-0028: Every task and module states what is known, unknown and limited](/decisions/ADR-0028-every-task-and-module-states-what.md) - Task and module carry Known, Unknown and Limitations sections: a Known bullet has a source and no hedge word, an Unknown bullet says how it will be found and whether it blocks, Limitations is never empty past draft
- [ADR-0029: Closing needs evidence or a person's reason, and leaves knowledge in the module](/decisions/ADR-0029-closing-needs-evidence-or-a-person.md) - A task or issue in a closed status that needs evidence has passing test evidence or a person's evidence_waiver; a closed task that names modules leaves a changes entry per module or a Knowledge capture section
- [ADR-0030: Module show, board and backlogs are computed, never stored](/decisions/ADR-0030-module-show-board-and-backlogs-are.md) - ackit module show, ackit board and ackit backlog compute their view from the bundle, keep no state and write nothing
- [ADR-0031: Epic is removed from the kit](/decisions/ADR-0031-epic-is-removed-from-the-kit.md) - The epic type, its template, the epic reference on feature, the children-done check and the business-analyst ownership of epics are removed; a tracker's epic is a tracker_refs entry
- [ADR-0032: ACF 2.0 is one breaking release with a one-time migrate](/decisions/ADR-0032-acf-2-0-is-one-breaking.md) - ACF 2.0 is one breaking release: a bundle below 2.0 fails ACF014, and ackit migrate rewrites it once; dated history for old entries comes from a separate tool that reads git
- [ADR-0033: Role prompts drive the work](/decisions/ADR-0033-role-prompts-drive-the-work.md) - Role prompts carry the duties that drive the work: sourced facts, evidence for every claim, the modules' limitations, traps and unknowns, and a module update at hand-off
- [ADR-0034: A module part states its own facts](/decisions/ADR-0034-a-module-part-states-its-own-facts.md)
- [ADR-0035: A module may exclude paths](/decisions/ADR-0035-a-module-may-exclude-paths.md)
- [ADR-0036: A module is an intro plus parts that each own one responsibility](/decisions/ADR-0036-a-module-is-an-intro-plus.md)
- [ADR-0037: A done feature is closed out into its module documents](/decisions/ADR-0037-a-done-feature-is-closed-out.md)

## Journals

- [Journal: ACF 2.0 release](/journals/f-007-journal.md)
- [Journal: Session heading shape rule](/journals/journal-session-heading-shape-rule.md)
- [ackit journal](/journals/project.md)
- [Journal: Shared store: design and build](/work/features/F-002-shared-store/06-journal.md)
- [Journal: One owner for each gate check](/work/features/F-003-one-owner-for-each-gate-check/06-journal.md)
- [Journal: Support and per-environment knowledge](/work/features/F-004-support-and-per-environment-knowledge/06-journal.md)
- [Journal: Modules, basic tasks and boards](/work/features/F-006-modules-tasks-and-boards/06-journal.md)

## Sessions

- [ackit build sessions](/sessions/ackit-dev/build.md)

## Records

- [Evidence for F-002: migration rehearsal on a copy of an adopter store](/evidence/EV-F-002-migration-rehearsal.md)
- [Evidence for F-002: shared store, design and build](/evidence/EV-F-002-shared-store-build.md)
- [Evidence for F-003: one owner for each gate check](/evidence/EV-F-003-gate-ownership-and-equivalence.md)
- [Evidence for F-005: the session heading shape rule](/evidence/EV-F-005-session-heading-shape-rule.md)
- [Evidence for F-006: modules, basic tasks and boards](/evidence/EV-F-006-modules-tasks-and-boards.md)
- [Evidence for F-007: ACF 2.0 release](/evidence/EV-F-007-acf-2-0-release.md)
- [Evidence for I-001: suggested agent](/evidence/EV-I-001-suggested-agent.md)
- [Evidence for I-002: ACF 1.2](/evidence/EV-I-002-acf-1-2-points-runs.md)
- [Evidence for I-003 items 19 and 20: wrap-up part, role path, findings format](/evidence/EV-I-003-wrap-up-role-path-findings.md)
- [Evidence for I-004: status moves record date and actor](/evidence/EV-I-004-status-history.md)
- [Evidence for T-001: baseline and guard](/evidence/EV-T-001-baseline-and-guard.md)
- [Evidence for T-002: id_allocation with reserved ranges](/evidence/EV-T-002-id-allocation.md)
- [Evidence for T-003: environment_registry model and reader](/evidence/EV-T-003-registry-model.md)
- [Evidence for T-004: branch_policy and pure resolvers](/evidence/EV-T-004-branch-policy.md)
- [Evidence for T-005: ackit branch resolve and proof P1](/evidence/EV-T-005-branch-resolve-command.md)
- [Evidence for T-006: code_lines, --code-line and proof P3](/evidence/EV-T-006-code-lines.md)
- [Evidence for T-007: author_workspace](/evidence/EV-T-007-author-workspace.md)
- [Evidence for T-008: process_checks, ackit checks run and proof P4](/evidence/EV-T-008-process-checks.md)
- [Evidence for T-009: consumer_layout and ackit link --check](/evidence/EV-T-009-consumer-layout.md)
- [Evidence for T-010: an adopter overlay for the shared store](/evidence/EV-T-010-first-adopter-content.md)
- [Evidence for T-011: documents for 1.3.0](/evidence/EV-T-011-docs-and-release.md)
- [Evidence for T-012: the adopter gate through process_checks](/evidence/EV-T-012-gate-through-process-checks.md)
- [Evidence for T-013: ownership table and overlay configuration](/evidence/EV-T-013-ownership-table-and-overlay.md)
- [Evidence for T-014: the equivalence harness and its safety checks](/evidence/EV-T-014-equivalence-harness-and-safety.md)
- [Evidence for T-015: commit-mode cases](/evidence/EV-T-015-commit-mode-cases.md)
- [Evidence for T-016: push-mode cases and the wrapper limits](/evidence/EV-T-016-push-mode-cases-and-limits.md)
- [Evidence for T-017: the equivalence result table for every gate check](/evidence/EV-T-017-equivalence-result-table.md)
- [Evidence for T-018: the three support types](/evidence/EV-T-018-support-types.md)
- [Evidence for T-019: vocabularies and rules ACF043 and ACF044](/evidence/EV-T-019-vocabularies.md)
- [Evidence for T-020: the support role](/evidence/EV-T-020-support-role.md)
- [Evidence for T-021: documentation and format 1.4](/evidence/EV-T-021-docs-and-format-1-4.md)
- [Evidence for T-023: ACF045 and the on-hold status block](/evidence/EV-T-023-acf045-and-on-hold.md)
- [Evidence for T-024: history note on status moves](/evidence/EV-T-024-history-note.md)
- [Evidence for T-025: categories, projects, resolver, ACF046, ACF047](/evidence/EV-T-025-status-categories-and-projects.md)
- [Evidence for T-026: status gate and the verify transition check](/evidence/EV-T-026-status-gate.md)
- [Evidence for T-027: module hub, module parts, ACF048](/evidence/EV-T-027-module-hub-and-parts.md)
- [Evidence for T-028: trees, task fields, tracker_refs, task for-branch](/evidence/EV-T-028-trees-and-task-fields.md)
- [Evidence for T-029 (rerun after the migration): Known, Unknown, Limitations rules and gate checks](/evidence/EV-T-029-known-unknown-limitations-rerun.md)
- [Evidence for T-029: Known, Unknown, Limitations rules and gate checks](/evidence/EV-T-029-known-unknown-limitations.md)
- [Evidence for T-030 (rerun after the migration): evidence at close and knowledge capture](/evidence/EV-T-030-evidence-at-close-and-capture-rerun.md)
- [Evidence for T-030: evidence at close and knowledge capture](/evidence/EV-T-030-evidence-at-close-and-capture.md)
- [Evidence for T-031: module show, board and backlog](/evidence/EV-T-031-module-show-board-backlog.md)
- [Evidence for T-032: remove epic, ACF 2.0 and ackit migrate](/evidence/EV-T-032-remove-epic-and-migrate.md)
- [Evidence for T-033: role prompts that drive the work](/evidence/EV-T-033-role-prompts.md)
- [Evidence for T-034: SPEC, docs, decision records and the T-032 review fixes](/evidence/EV-T-034-spec-docs-and-kit-migration.md)
- [Evidence for T-035: parts state their own facts](/evidence/EV-T-035-parts-state-their-own-facts.md)
- [Evidence for T-036: module path_exclude](/evidence/EV-T-036-module-path-exclude.md)
- [Evidence for T-037: module template text](/evidence/EV-T-037-module-template-text.md)
- [Evidence for T-038: support role module duties](/evidence/EV-T-038-support-role-module-duties.md)
- [Evidence for T-039: release text and version 2.0.0](/evidence/EV-T-039-release-text-and-version.md)
- [Evidence for T-040: migration rehearsal, adopter-A](/evidence/EV-T-040-adopter-a.md)
- [Evidence for T-040: migration rehearsal, adopter-B](/evidence/EV-T-040-adopter-b.md)
- [Evidence for T-040: migration rehearsal, adopter-C](/evidence/EV-T-040-adopter-c.md)
- [Evidence for T-040: migration rehearsal, adopter-D](/evidence/EV-T-040-adopter-d.md)
- [Evidence for T-040: migration rehearsal, adopter-E](/evidence/EV-T-040-adopter-e.md)
- [Evidence for T-040: migration rehearsal, adopter-F](/evidence/EV-T-040-adopter-f.md)
- [Evidence for T-040: migration rehearsal, adopter-G](/evidence/EV-T-040-adopter-g.md)
- [Evidence for T-040: migration rehearsal, adopter-H](/evidence/EV-T-040-adopter-h.md)
- [Evidence for T-040: migration rehearsals on eight bundles](/evidence/EV-T-040-migration-rehearsals.md)
- [Evidence for T-041: clean install and smoke test in containers](/evidence/EV-T-041-clean-install-smoke.md)
- [Evidence for T-042: two local pilot module sets against the final template](/evidence/EV-T-042-pilots-final-template.md)
- [Evidence for T-043: independent release review](/evidence/EV-T-043-release-review.md)
- [Evidence for T-044: private names removed and the documents reworded](/evidence/EV-T-044-generic-names.md)
- [Evidence for T-045: module structure](/evidence/EV-T-045-module-structure.md)
- [Handoff: F-002 build, next session starts at T-002 review and T-003](/handoffs/f-002-build-handoff.md)
- [Review of F-002: shared store, design and build](/reviews/REV-F-002-shared-store-build.md)
- [Review of F-003: one owner for each gate check](/reviews/REV-F-003-gate-ownership-and-equivalence.md)
- [Review of F-005: the session heading shape rule](/reviews/REV-F-005-session-heading-shape-rule.md)
- [Final review of F-006 (ACF 2.0): modules, basic tasks and boards](/reviews/REV-F-006-modules-tasks-and-boards.md)
- [Recheck of F-006 review findings](/reviews/REV-F-006-recheck.md)
- [Final release review of F-007 (ACF 2.0, ackit 2.0.0): whole diff, T-041, T-042, T-043](/reviews/REV-F-007-acf-2-0-release.md)
- [Delta re-review of F-007 (ACF 2.0, ackit 2.0.0) after the final-review fixes](/reviews/REV-F-007-delta.md)
- [Final release review of F-007 (ACF 2.0, ackit 2.0.0)](/reviews/REV-F-007-release-final.md)
- [Review of I-001: suggested agent](/reviews/REV-I-001-suggested-agent.md)
- [Review of I-002: ACF 1.2](/reviews/REV-I-002-acf-1-2-points-runs.md)
- [Review of I-003 items 19 and 20](/reviews/REV-I-003-wrap-up-role-path-findings.md)
- [Review of T-001: baseline and guard](/reviews/REV-T-001-baseline-and-guard.md)
- [Review of T-002: id allocation](/reviews/REV-T-002-id-allocation.md)
- [Review of T-003: environment registry](/reviews/REV-T-003-registry-model.md)
- [Review of T-004: branch_policy and pure resolvers](/reviews/REV-T-004-branch-policy.md)
- [Review of T-005: ackit branch resolve](/reviews/REV-T-005-branch-resolve-command.md)
- [Review of T-006: code lines](/reviews/REV-T-006-code-lines.md)
- [Review of T-007: author workspace](/reviews/REV-T-007-author-workspace.md)
- [Review of T-008: process checks](/reviews/REV-T-008-process-checks.md)
- [Review of T-009: consumer layout](/reviews/REV-T-009-consumer-layout.md)
- [Review of T-010: adopter overlay content](/reviews/REV-T-010-first-adopter-content.md)
- [Review of T-011: documents for 1.3.0](/reviews/REV-T-011-docs-and-release.md)
- [Review of T-012: the adopter gate through process_checks](/reviews/REV-T-012-gate-through-process-checks.md)
- [Review of T-013: ownership table and overlay configuration](/reviews/REV-T-013-ownership-table-and-overlay.md)
- [Review of T-014: the equivalence harness and its safety checks](/reviews/REV-T-014-equivalence-harness-and-safety.md)
- [Review of T-015: commit-mode cases](/reviews/REV-T-015-commit-mode-cases.md)
- [Review of T-016: push-mode cases and the wrapper limits](/reviews/REV-T-016-push-mode-cases-and-limits.md)
- [Review of T-017: the equivalence result table](/reviews/REV-T-017-equivalence-result-table.md)
- [Review of T-018: the three support types](/reviews/REV-T-018-support-types.md)
- [Review of T-019: vocabularies and rules ACF043 and ACF044](/reviews/REV-T-019-vocabularies.md)
- [Review of T-020: the support role](/reviews/REV-T-020-support-role.md)
- [Review of T-021: documentation and format 1.4](/reviews/REV-T-021-docs-and-format-1-4.md)
- [Review of T-023: ACF045 and the on-hold status block](/reviews/REV-T-023-acf045-and-on-hold.md)
- [Review of T-024: history note and I-004](/reviews/REV-T-024-history-note.md)
- [Review of the T-025 and T-026 review fixes](/reviews/REV-T-025-026-fixes.md)
- [Review of T-025: status categories and projects](/reviews/REV-T-025-status-categories-and-projects.md)
- [Review of T-026: status gate and the verify transition check](/reviews/REV-T-026-status-gate.md)
- [Review of T-027: module hub, module parts, ACF048](/reviews/REV-T-027-module-hub-and-parts.md)
- [Review of T-028: trees and the basic task fields](/reviews/REV-T-028-trees-and-task-fields.md)
- [Review of T-029: Known, Unknown, Limitations rules and gate checks](/reviews/REV-T-029-known-unknown-limitations.md)
- [Review of T-030: evidence or a waiver at close, and knowledge capture](/reviews/REV-T-030-evidence-at-close-and-capture.md)
- [Review of T-031: module show, board and backlog](/reviews/REV-T-031-module-show-board-backlog.md)
- [Review of T-032: Remove epic, ACF 2.0 and ackit migrate](/reviews/REV-T-032-remove-epic-and-migrate.md)
- [Review of T-033: role prompts that drive the work](/reviews/REV-T-033-role-prompts.md)
- [Review of T-035 and T-040: parts state their own facts, and the migration rehearsals](/reviews/REV-T-035-040-parts-facts-and-rehearsals.md)
- [Review of T-036 to T-039: path_exclude, module template text, support duties, release text and 2.0.0](/reviews/REV-T-036-039-path-exclude-templates-support-release.md)
- [Review of T-044: remove private names and reword the documents](/reviews/REV-T-044-remove-and-reword.md)
- [Review of T-045: module structure](/reviews/REV-T-045-module-structure.md)
- [Review of the round-2 fixes for T-025 to T-028](/reviews/REV-round2-fixes.md)
- [Review of the round-3 fixes for T-029 to T-030 and the history re-dating](/reviews/REV-round3-fixes.md)

## Reference

- [Adopting ACF in a repository](/ADOPTION.md) - Step-by-step adoption guide for a new project
- [Changelog](/CHANGELOG.md) - Version history and the field rename map for consumers
- [ACF document types](/DOC-TYPES.md) - Generated reference: every type with required frontmatter, sections, statuses and ownership
- [Interoperability with OKF v0.2](/INTEROP.md) - How the OKF adapter maps fields and what cannot round-trip
- [Adoption readiness](/reference/epics/E-001-adoption-readiness.md) - Make the kit installable and trustworthy for a first external adopter
- [Shared store support (ACF 1.3)](/reference/epics/E-002-shared-store-support.md) - Make the kit able to run and maintain a shared context store that serves several repositories, code lines and developers
- [Kit as support knowledge base](/reference/epics/E-003-kit-as-support-knowledge-base.md) - Support tickets, per-environment feature documentation and tenant layout as first-class kit knowledge, so ticket resolution can rely on verified documents
