---
type: decision
id: ADR-0025
title: 'A module is a hub: a folder of parts with one home for each fact'
status: accepted
description: A module is a hub with optional parent, project and layer; a large module is a folder whose
  parts are module-part documents, each fact in one home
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

The kit's `module` document had `path` only and no checks of its own, and `ackit init` drafted modules from build files. Real modules nest, span several packages and exist in several environments; the owner wants the module to be the hub where everything about a part of the code is found (01-analysis, Directions). Module specifications written in one commit and never updated rot, because nothing makes updating them part of finishing work (01-analysis, "The same pattern tried in a real code repository"). Two real modules were written to a draft template as pilots, one small and one large with sub-modules (06-journal, 2026-11-28 findings).

## Options

1. One flat `module` document with more sections: nothing new to learn. Cost: a large module becomes one long file where one fact sits in several sections, and the facts rot separately.
2. A fixed folder structure for every module: uniform. Cost: heavy for a small module, and the owner wants small modules to stay one file.
3. A module is a file `modules/<slug>.md` or a folder `modules/<slug>/module.md` (id `M-<slug>` either way); the folder's other documents are a new type `module-part` with required `module` and `part` (`architecture`, `flows`, `interfaces`, `data`, `dependencies`, `environments`, `rules-and-traps`, `changes`), the file named for the part. A one-file module may hold any part as a section of the same name.

## Decision

Option 3. `module` gains optional `parent`, `project` and `layer`; `path` stays required and is one path or a list. Required sections of `module.md` are `Scope`, `Known`, `Unknown`, `Limitations`, `Owners`; `Responsibility`, `Public surface` and `Dependencies` of 1.4 move to the parts. The `changes` entries have a fixed shape (ACF048). `modules` becomes a reference on decision, rule, incident, ticket-resolution and test-evidence. `ackit init` keeps drafting module documents, as `draft` (owner, round 2 point 3).

## Why

One home for each fact keeps a part small and its owner clear, and the dated `changes` log keeps history out of the living documents (01-analysis, module template). The `path` list comes from the first pilot, where a module spanned two packages and part of a third class; the second pilot showed that a parent holds only what no child owns and that the per-environment matrix belongs in the parent (06-journal, 2026-11-28). Keeping the one-file form means a small repository pays nothing extra.

## Consequences

Easier: a module is the entry point for its knowledge, found by id and by the computed hub view (ADR-0030). Harder: a module document must be rewritten to the 2.0 sections, and the part set is a convention a team may find heavy. Breaks: a 1.4 module has no `Scope`, `Known`, `Unknown` or `Limitations` and fails ACF005 until `ackit migrate` adds the headings and a person fills them. Left open for the owner after both pilots: whether parts carry their own sourced `Known` bullets, where known defects live apart from `Limitations`, and where tests and per-environment configuration live. Supersedes: none.
