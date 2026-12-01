---
type: decision
id: ADR-0033
title: Role prompts drive the work
status: accepted
description: 'Role prompts carry the duties that drive the work: sourced facts, evidence for every claim,
  the modules'' limitations, traps and unknowns, and a module update at hand-off'
date: '2026-11-28'
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T09:55:44Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:06:12Z'
history:
- proposed
- status: accepted
  at: '2026-12-01T07:06:12Z'
  by: human:kit-owner
---

## Context

The kit was used to document work after it was done, not to drive it: statuses were not moved and proof stayed outside the bundle (01-analysis, "How the kit was used on two real projects"). Gates and rules can refuse a bad state, but only a role prompt can tell an agent what to do before it gets there.

## Options

1. Leave the prompts as they were: no change. Cost: the new rules fail at hand-off with nothing in the prompt to prevent them.
2. Put the duties in separate guide documents: easy to write. Cost: not loaded with the prompt, so not read.
3. Put them in the prompt `ackit prompt <role> --item <id>` builds: it renders the item's modules and their sub-modules with each module's limitations, rules and traps and open unknowns (the `blocking: yes` ones first), and each role gets its duty.

## Decision

Option 3. Every role: never state a fact without its source, anything not checked goes under `Unknown`. Developer: back every claim with a `test-evidence` record, do not start while a blocking unknown remains, add a changes entry to each named module or write `## Knowledge capture` at hand-off. Reviewer and tester: check the evidence against the acceptance criteria, the source of each new `Known` fact and the module update. Planner: write the task with modules, acceptance criteria and Known, Unknown, Limitations, and pass the start gate before any code.

## Why

The prompt is the one place read before the work starts; putting the module's limitations and traps there makes the knowledge captured at close come back at the next task (01-analysis, "Known, unknown and limitations", point 7). The reviewer keeps the check no rule can make, the correctness of a source.

## Consequences

Easier: an agent is told what the rules will ask of it. Harder: prompts are longer, and `--budget` trims bodies to fit. No break for bundles. A bundle's role overlay still replaces a built-in role by name. Supersedes: none.
