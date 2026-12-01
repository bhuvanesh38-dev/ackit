---
acf_version: "2.0"
migrated:
  from: '1.2'
  at: '2026-11-28T09:19:18Z'
---

# notes-cli - context index

Progressive disclosure: read `AGENTS.md` first, then only what the task needs. Regenerate with `ackit index --write`.

## Entry and core

- [notes-cli - agent entry](/AGENTS.md) - Command-line note taking.
- [notes-cli architecture](/architecture.md) - Components and data flow
- [notes-cli](/product.md) - Command-line note taking.
- [notes-cli responsibilities](/responsibilities.md) - Who is responsible for what (RACI)
- [notes-cli tech stack](/tech-stack.md) - Languages, frameworks and infrastructure
- [notes-cli workflow](/workflow.md) - Build, test, lint and review flow

## Rules

- [R-blast-radius: Check callers before editing a shared symbol](/rules/blast-radius.md)
- [R-evidence-before-done: No work item is done without evidence](/rules/evidence-before-done.md)
- [R-no-secrets-in-repo: No secrets in the repository](/rules/no-secrets-in-repo.md)
- [R-no-shell-true: No shell=True with dynamic input](/rules/no-shell-true.md)
- [R-record-decisions: Record structural decisions with the reason](/rules/record-decisions.md)
- [R-surgical-changes: Change only what the work item needs](/rules/surgical-changes.md)
- [R-typed-boundaries: Validate data at the boundary](/rules/typed-boundaries.md)

## Work

- [F-001: Add tag filter](/work/features/F-001-add-tag-filter.md) - Filter notes by tag

## Decisions

- [ADR-0001: Adopt the Agent Context Format](/decisions/ADR-0001-adopt-the-agent-context-format.md) - Why this repository keeps agent context as ACF

## Journals

- [notes-cli journal](/journals/project.md)
