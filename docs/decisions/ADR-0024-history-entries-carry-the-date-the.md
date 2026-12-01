---
type: decision
id: ADR-0024
title: History entries carry the date, the actor and a note
status: accepted
description: A history entry may be a mapping {status, at, by, note}; ackit status writes it, earlier
  entries are kept as written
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

Boards and backlogs need to know when a task moved, who moved it and why. Before I-004 a history entry was a bare status string, so no date existed to read. I-004 added `{status, at, by}` but no reason, and the backlog of a person has to show the reason of the last move (owner, round 2 point 5). The research found that dates come from transitions recorded by the tool, never typed by hand (01-analysis, Findings point 4).

## Options

1. Keep plain strings and keep dates in a separate log: no format change. Cost: two places to keep in step, and the move and its date can disagree.
2. Entries as mappings `{status, at, by}` only (I-004 as built): date and actor, no reason. Cost: the reason of a move is lost or lands in free text elsewhere.
3. Entries as mappings `{status, at, by, note}`, where a plain string stays legal for old entries: one place, the tool writes it.

## Decision

Option 3. `ackit status <id> <status> [--by A] [--note WHY]` and `ackit verify --status` append `{status, at, by, note}`; `by` comes from `--by` or `$ACKIT_AUTHOR`, and a field not given is left out. Earlier entries, plain or mapped, are kept as written; the transition check reads the status of either shape.

## Why

One record per move, written by the tool, is what boards (D9) and backlogs read. The `note` is the reason a backlog line shows. Keeping plain strings legal means no history has to be rewritten to adopt 2.0, and entries nobody can date stay "undated" instead of being given an invented date (01-analysis, open question 7; 02-design, D9).

## Consequences

Easier: a board can answer "what moved last week" and a backlog can show why. Harder: any reader of `history` must accept both shapes. Breaks: a consumer that reads history entries as plain statuses fails on a bundle the kit has written to; the break is listed in ADOPTION (section 11). Supersedes: none.
