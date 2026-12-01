---
type: decision
id: ADR-0026
title: Parent links on tasks and modules form checked trees
status: accepted
description: parent on a task or a module must exist, have the same type, make no loop and stay within
  trees.max_depth (default 5)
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

The owner asked for sub-tasks and sub-modules (round 2 point 4). A parent link can break in three ways: a missing target, a loop, and a chain so deep that nobody reads it. Real module trees seen so far are shallow: a two-level tree is common and nested paths map directly onto `parent` (01-analysis, "The kit and its users today").

## Options

1. Free-form parent links with no check: simplest. Cost: a loop makes any tree walk run for ever, and a typo hides a task.
2. A fixed depth of two levels: easy to explain. Cost: arbitrary, and the second pilot already has depth 2 with room to grow.
3. A checked tree: the parent exists and has the same type, the chain is walked with a visited set so a loop is reported, and the depth must not exceed a configurable `trees: {max_depth: 5}`.

## Decision

Option 3 (ACF049). A root is depth 1; `max_depth` is a positive integer; an unusable `trees` block is reported and the default used. A task's parent is a task and a module's parent is a module; a task and a module never mix.

## Why

The visited set is the cheapest correct way to stop a loop, and a limit with a default of 5 stops runaway nesting while leaving real trees alone (owner, round 3 point 1). Same-type parents keep each tree one concept: a task tree is work, a module tree is code.

## Consequences

Easier: sub-tasks and sub-modules are safe to compute over (module show, board, backlog). Harder: a team that nests more than five levels must raise the limit. No break for existing bundles: `parent` is a new optional field. Supersedes: none.
