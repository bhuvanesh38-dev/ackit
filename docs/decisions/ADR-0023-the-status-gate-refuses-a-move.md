---
type: decision
id: ADR-0023
title: The status gate refuses a move when the hand-off gate fails
status: accepted
description: With the gate enabled for a project, ackit status and ackit verify --status run the hand-off
  gate before a move to a configured status and refuse it when the gate fails; verify --status now checks
  the transition table
date: '2026-11-28'
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T09:55:41Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:06:10Z'
history:
- proposed
- status: accepted
  at: '2026-12-01T07:06:10Z'
  by: human:kit-owner
---

## Context

A task could reach done while its hand-off gate failed: the gate was a separate command nobody was forced to run (01-analysis, change list, "Status gate"). Worse, `ackit verify --status` moved a status with no transition check at all, so even the table could be bypassed (01-analysis, "The kit and its users today"). The owner asked for the gate to be switched on per project in the bundle's `ackit.yaml`, not globally.

## Options

1. Leave the gate a separate command: nothing changes. Cost: it keeps being skipped; the kit documents work after the fact instead of driving it (01-analysis, "How the kit was used on two real projects").
2. Run the gate inside every status move, always: strongest. Cost: a bundle with a half-written task cannot move anything, and a team cannot adopt the kit gradually.
3. An opt-in gate per project: `status_gate: {enabled: false, on: [in-review, done]}` at bundle level and per project, the project winning; when enabled and the new status is in `on`, the move runs the hand-off gate first and is refused (exit 1, gate output printed, file unchanged) on failure. `ackit verify --status` takes the same path.

## Decision

Option 3, with two firm edges: a gate block with a problem never switches an enabled gate off silently (the move is refused with a configuration error, exit 2, and ACF047 reports the block), and `ackit verify --status` checks the transition table like `ackit status`. The default `on` list names statuses, not categories (open question 5 of 02-design).

## Why

The gate has to run at the moment status changes or it does not run; opt-in per project respects the owner's instruction and lets a team turn it on where it is ready. Closing the verify bypass removes the only path that moved status unchecked. The core stays offline: the gate reads the bundle only (ADR-0016).

## Consequences

Easier: the gate is enforced where the move happens and a failing move names the failed checks. Harder: a team that enables the gate must keep its tasks complete enough to pass hand-off. Breaks: a script that used `ackit verify --status` to force a status the table does not allow is now refused. A consumer that writes status directly, not through the kit, does not meet this gate until it is changed (01-analysis). Supersedes: none.
