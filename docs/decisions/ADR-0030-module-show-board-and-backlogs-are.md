---
type: decision
id: ADR-0030
title: Module show, board and backlogs are computed, never stored
status: accepted
description: ackit module show, ackit board and ackit backlog compute their view from the bundle, keep
  no state and write nothing
date: '2026-11-28'
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T09:55:43Z'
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

A hub, a board and a backlog are needed by assignee, module, project and period. The research found the same pattern in the tools that do it well: the link is stored on the task and the reverse view is computed (01-analysis, Findings point 5). A stored board would drift from the tasks and add a second thing to keep in step.

## Options

1. A stored board document the tools update: fast to read. Cost: a second source of truth that drifts, and a merge conflict on every move.
2. Sync a board from the team's tracker: familiar. Cost: two-way tracker sync is out of scope and ADR-0021 keeps relations in the tracker.
3. Read-only commands computed from the bundle: `module show <M-id> [--with-sub] [--json]`, `board` with filters, a period and a mode (done, started, touched) and a grouping, and `backlog (--module M | --person P)`. Undated moves are counted apart, never invented.

## Decision

Option 3. The status category comes from the set that governs each item (ADR-0022), dates from `history` (ADR-0024), the tree from `parent` (ADR-0026). Output is sorted so a run repeats, `--json` prints the same data, a usage error exits 2. The project of an item is its own, else the one its modules all name.

## Why

Computing from the links stored on the task is the pattern the research verified (Findings point 5), and it has no state to go wrong. The owner asked for boards by assignee, module and project over the last week, the last month or a range, and for backlogs per module and per person with a dated line and the reason (owner, round 2 point 5).

## Consequences

Easier: always current, nothing to merge. Harder: a very large bundle is read in full on each run, and history written before 2.0 is undated and shows apart ("undated: N"). No break for existing bundles. Supersedes: none.
