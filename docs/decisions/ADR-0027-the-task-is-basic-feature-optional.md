---
type: decision
id: ADR-0027
title: 'The task is basic: feature optional, tracker links kept'
status: accepted
description: feature is optional on a task; a task may carry parent, assignee, project, branch, tracker_refs
  and evidence_waiver; ackit task for-branch finds a task by its branch
date: '2026-11-28'
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T09:55:42Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:06:11Z'
history:
- proposed
- status: accepted
  at: '2026-12-01T07:06:11Z'
  by: human:kit-owner
---

## Context

One basic `task` has to serve teams with and without a feature layer, and the kit leaves planning to the team's tracker (01-analysis, Directions). Today `feature` is required on a task, nothing says who does it or on which branch, and a ticket in a tracker can be linked only through one `external_id`. An adopter's pre-push check needs to find the task of the branch being pushed, but the core runs no git (ADR-0016).

## Options

1. Keep `feature` required and add nothing: no break. Cost: a team without features invents one per task.
2. Add tracker sync fields and a sync command: richer. Cost: a second copy of what the tracker owns, which ADR-0021 already rejected for ticket relations.
3. Make `feature` optional and add small optional fields: `parent`, `assignee` (written by `ackit new` from `--by` or `$ACKIT_AUTHOR`), `project`, `branch`, `tracker_refs` (a list of `{kind, key}`, checked by ACF034), `evidence_waiver`. `ackit task for-branch <branch> [--json]` prints the tasks whose `branch` equals the argument and exits 1 when none matches.

## Decision

Option 3. `issue` gains `assignee`, `project`, `tracker_refs` and `evidence_waiver`; `feature` gains `project`, `tracker_refs` and `evidence_waiver`. `assignee` is free text, checked against a vocabulary only when the bundle binds one. The kit declares the branch link and an adopter's pre-push check, run through `process_checks`, enforces it.

## Why

The tracker keeps the plan; the kit keeps a pointer to it (`tracker_refs`) and nothing else, consistent with ADR-0021. `assignee` as the current user is the owner's round 3 point 4. Declaring the branch in the kit and enforcing it in the adopter's hook respects ADR-0016, which keeps git out of the core.

## Consequences

Easier: a team uses tasks with or without features and links any tracker. Harder: a bundle that wants a feature on every task must say so under its own `types:`. Breaks: a consumer whose own schema check requires `feature` on a task refuses a task without one (01-analysis). Supersedes: none.
