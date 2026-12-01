---
type: decision
id: ADR-0029
title: Closing needs evidence or a person's reason, and leaves knowledge in the module
status: accepted
description: A task or issue in a closed status that needs evidence has passing test evidence or a person's
  evidence_waiver; a closed task that names modules leaves a changes entry per module or a Knowledge capture
  section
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

No tool examined enforces evidence before done (01-analysis, Findings point 7), and the kit's own T-006 was done with partial evidence. Module specifications go stale when the step that merges a finished change back into the module is optional and skipped (01-analysis, Findings points 6 and 7). Some teams keep all proof outside the kit, so an evidence record must be able to point at proof stored elsewhere.

## Options

1. Evidence checked by the completeness rule ACF012 only for a feature: unchanged. Cost: tasks, where most work is, close without proof.
2. Evidence always required: strict. Cost: a cancelled task or a trivial change cannot close, and nobody writes the reason, so a person bypasses by faking a record.
3. Evidence required for each closed status whose mapping says so (ADR-0022), met by a passing `test-evidence` for the item or by `evidence_waiver: {reason, by: human:<id>, at}`; an agent never writes a waiver. A closed task that names modules also leaves a changes entry whose `Task` label names it, or a non-empty `## Knowledge capture` section.

## Decision

Option 3 (ACF054, ACF055). The evidence of a task or issue is reported once, as ACF054, not again by ACF012. `test-evidence` may point at proof kept elsewhere through `sources`. Both rules apply only to a move into the closed status dated after the bundle's migration, or to an item with no dated close in a bundle that has no `migrated` record.

## Why

The waiver gives a person the way out without letting an agent take it, which is the one place the kit's trust model (ADR-0008) puts a human. Capturing knowledge as part of closing, and checking it, answers the failure of the optional archive step. The cut by migration date avoids reopening work that was closed under the old rules (02-design, D8 and open question 4).

## Consequences

Easier: closed means proven or explained by a person, and each module learns what changed. Harder: closing a task costs a record or a note. Breaks: any task closed after migration without evidence or a waiver fails ACF054, including ones a consumer closes by writing status directly. Supersedes: none.
