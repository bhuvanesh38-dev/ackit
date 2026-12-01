---
type: decision
id: ADR-0036
title: A module is an intro plus parts that each own one responsibility
status: accepted
date: '2026-12-01'
generated:
  by: ackit/2.0.0
  at: '2026-12-01T11:59:59Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T12:55:41Z'
history:
- proposed
- status: accepted
  at: '2026-12-01T12:55:41Z'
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

The owner asked that a module read as a clear brief intro, and that each file inside it have its own clear boundary and responsibility (F-007 journal, decision of 2026-12-01). In 2.0 as built, a part's responsibility was written by hand in several places (a line at the top of each part template, a rule of the `module-part` type, SPEC section 5, the module template), and nothing in a part said what it did not hold, so a reader could not tell where a fact belonged, and the copies could drift. A folder module had no map of its parts: a reader of `module.md` saw the parts only through `ackit module show` or the folder listing.

## Options

1. A new `## Intro` section on every module, a parts map, and a boundary on every part. Cost: `Intro` and `Scope` would both say what the module is, two homes for one fact, and every 2.0 module would need a new heading.
2. `## Scope` is the intro (its guidance says so: what the module is, why it exists, what it is not); a folder module with parts carries a `## Parts` map checked against its part files (ACF057); every part carries `## Boundary` with `Covers` and at least one `Not here` that names the part that owns it (ACF056); what each part owns is defined once in the registry (`parts` of `module-part`) and every place that shows it prints that text. Cost: two new required things, and a 2.0 bundle written before this change needs a map line per part and a boundary per part.
3. Guidance only: rewrite the templates, check nothing. Cost: a map and a boundary nobody checks go stale, which is the problem the owner described.

## Decision

Option 2. The one definition of each part is `parts` in the `module-part` type (`types.yaml`); the part templates render `## Boundary` from it (`Covers` its own text, a `Not here` line for each other part, for the author to trim), `ackit new module-part` writes the module's `## Parts` line from it, `ackit module show` prints it as `owns`, `ackit types --markdown` lists it, and SPEC section 5 carries it as a table that a test compares with the registry. ACF056: a part's `## Boundary` has a `- Covers:` bullet and at least one `- Not here:` bullet naming another part (plain, in backticks or as `<part>.md`) or linking a part of another module, such as the same part of a parent module (`../<module>/<part>.md`, found in the pilots); a missing section is ACF005. In the `## Parts` map a dash may replace the colon after the link (the pilots wrote it that way). ACF057: a folder module (`modules/<slug>/module.md`) with part files beside it has `## Parts`, one `- [<part>](<part>.md): <what it owns>` bullet per part file, each once, none without a file. A folder module without parts and a one-file module need no map. A part the bundle adds to the `part` enum without a definition is checked the same way; the kit prints no `owns` for it.

## Why

`Scope` already answers "what is this module", so making it the intro keeps one home for that fact (ADR-0025) and no existing module needs a new heading. A boundary that names the part which owns what is not here lets a reader and an agent put a fact in one place; the map lets a reader of `module.md` see the parts and what each holds without a tool. Checking both is what keeps them true; defining each part once is what keeps the templates, SPEC and the views from disagreeing.

## Consequences

Easier: a module reads top-down (intro, map, cross-cutting facts) and each part says what it holds and where the rest is; the kit keeps the map when it creates a part. Harder: each part carries a boundary, and a part file made by hand needs its map line. 2.0 is not released, so no adopter bundle is affected; the examples and the kit's own pilots are rewritten with the change, and `ackit migrate` (1.x to 2.0) is unchanged because 1.x has no module parts. Amends: ADR-0025 (the module's documents) and ADR-0034 (what a part carries). Supersedes: none.
