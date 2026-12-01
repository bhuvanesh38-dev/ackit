---
type: decision
id: ADR-0034
title: A module part states its own facts
status: accepted
date: 2026-12-01
generated:
  by: ackit/2.0.0
  at: '2026-12-01T09:05:52Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T10:51:50Z'
history:
- proposed
- status: accepted
  at: '2026-12-01T10:51:50Z'
  by: human:kit-owner
---

<!-- ACF decision: Architecture or process decision record (ADR) - what was decided and why.
  writes: planner or developer | reviews: reviewer | signs off: human owner
  update when: never edited once accepted - superseded by a new record
  rules:
  - Options lists at least two options.
  - Why states the deciding reason, not a restatement.
  - `supersedes` and `superseded_by` are reciprocal.
-->

## Context

ADR-0025 gave a module the sections `Known`, `Unknown` and `Limitations` and left its parts (architecture, flows, interfaces, data, dependencies, environments, rules-and-traps, changes) as free text; ADR-0028 defined ACF050 to ACF053 over a task and a module only. The first pilot showed the cost: the facts that belong to one part (a table, an endpoint, a trap) were stated twice, once in the part and once in `module.md`'s Known, because only `module.md` had a place for a sourced fact (F-007 design, "Parts carry their own facts").

## Options

1. A Known list only on the module: no change. Cost: facts about a part are duplicated or unsourced, and `module.md` grows with every part.
2. Every `module-part` carries a required `## Known` and a required `## Unknown`, checked by ACF050 to ACF052 as on a module; `module.md` keeps only the cross-cutting facts; `ackit module show` and the start gate read the parts. Cost: two more required sections per part, and an existing 2.0 part without it fails ACF005.
3. `## Known` optional on a part. Cost: the rule would not hold where it matters, an unsourced part passes silently, and the check of "does this part state anything" is lost.

## Decision

Option 2. Every document of type `module-part` has `## Known` (required; a lone `none` is allowed, an empty section is ACF025 past draft, as on a module) and `## Unknown` (required too, a lone `none` allowed: an optional section misspelt `## Unkown` would hide a blocking unknown from the gate). ACF050 (a source, and `@ <commit or date>`), ACF051 (no hedge word) and ACF052 (`find:` and `blocking:`) apply to them exactly as to a module. `ackit module show` rolls up the unknowns (blocking first) and limitations of the module, its parts and, with `--with-sub`, its sub-modules, each line naming its document. The start gate stops on a `blocking: yes` unknown in a part of a module the task names and of that module's sub-modules, to the same depth it reads sub-modules.

## Why

A fact has one home (ADR-0025): the part that owns the subject. Requiring `Known` on the part makes that home checkable, and rolling the unknowns up keeps a blocking unknown in a part from being missed by a reader of the module or by the gate. 2.0 is not released, so no adopter has parts that this breaks; the examples are updated with the change.

## Consequences

Easier: a fact is stated once, at its part, with its source; a blocking unknown in any part is visible and stops the start gate. Harder: every part needs a `## Known` section (or `none`) and its bullets need the `@` marker. A part has no `Limitations` section; limits of the description stay on the module. Amends: ADR-0025 (the module's documents) and ADR-0028 (where ACF050 to ACF052 apply). Supersedes: none.
