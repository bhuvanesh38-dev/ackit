---
type: reference
former_type: epic
former_id: E-002
title: Shared store support (ACF 1.3)
description: Make the kit able to run and maintain a shared context store that serves several repositories,
  code lines and developers
former_status: in-progress
former_history:
- status: draft
  at: '2026-11-23T07:09:05Z'
  by: process:git-history
  note: dated from commit 37782dd
- ready
- status: in-progress
  at: '2026-11-23T08:00:24Z'
  by: process:git-history
  note: dated from commit 0bae8ec
generated:
  by: ackit/1.2.1
  at: '2026-11-20T10:43:49Z'
---

## Goal

The kit becomes the framework that maintains a **shared store**: one repository, outside the code repositories, that serves several code repositories, several code lines (branch families, tenants) and several developers and agents writing at once. Such stores are typically kept with conventions and scripts but no framework. The kit is improved with the full capability first, proven with a pilot, and only then applied to a real store.

## Scope

In scope: a model for code lines and a registry; pairing of a store branch with a code branch; developer workspaces; safe concurrent writing and id allocation; an extension point for process gates (the checks a store runs on commit and push); a compatibility layer so existing consumers (Claude Code, hooks) keep reading the same paths; a migration path from an existing store layout.

Out of scope: hosting or a network service; changing code repositories; moving store data that is not context (SQL dumps, HTML reports, personal work product); any change to a live store before the pilot is signed off.

## Success criteria

- `ackit validate --strict` reports 0 errors on a migrated **copy** of a real store's main project folder.
- The always-loaded entry is 150 lines or fewer, and a typical task loads fewer characters than today's baseline (measured 2026-11-20); the target number is set in the design stage.
- Every check of a real adopter gate is accounted for: mapped to an ACF validator rule or to an adopter gate, each with a test that makes it fire.
- Two writers creating work items at the same time on different branches never produce the same id, proven by a test.
- The paths Claude Code reads (`AGENTS.md`, `rules/`, `.claude/CLAUDE.md`, `.claude/rulebook`) are unchanged after migration, proven by a path diff.
- One real job of an orchestrator maintains its context through the new kit capability and its records validate.

## Features

- [F-002 Shared store: design and build](/work/features/F-002-shared-store/feature.md)
- [F-003 One owner for each gate check](/work/features/F-003-one-owner-for-each-gate-check/feature.md) (closes criterion 3)

## Progress against the success criteria (2026-11-23)

| # | Criterion | State | Evidence or what is missing |
|---|---|---|---|
| 1 | `validate --strict` 0 errors on a migrated copy | open | rehearsal gave 1 error (entry over the 150-line budget) and 142 link warnings; decision on the entry size pending |
| 2 | Entry 150 lines or fewer, fewer characters loaded | open | same decision; a larger `agents_md_max_lines` is a stopgap in an adopter overlay |
| 3 | Every check accounted for, each with a test that fires | done, with stated limits | every check has an owner (the adopter overlay's checks table) and each was made to fire and to stay clean in both routes on a scratch copy of a real store (EV-T-017): most proven, some proven by their hint line only (the gate never prints those warnings), two proven with a stand-in (the build, an issue tracker). Each row proves one firing condition; not shown: the real build, a real tracker, the push-time scope of the checks that change scope at push, and the other conditions of several checks (listed in the adopter's results table) |
| 4 | Two writers never get the same id | done | T-002, EV-T-002 |
| 5 | Consumer paths unchanged after migration | partly | T-009 checks the links; the path diff on a real migration is not run |
| 6 | One real orchestrator job uses the capability | open | waiting on a consumer; the kit does not edit consumers |
