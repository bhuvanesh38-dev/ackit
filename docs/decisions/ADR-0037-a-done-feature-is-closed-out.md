---
type: decision
id: ADR-0037
title: A done feature is closed out into its module documents
status: proposed
date: '2026-12-08'
generated:
  by: ackit/2.0.0
  at: '2026-12-08T12:46:53Z'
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

A finished feature leaves tasks, issues, test evidence, reviews and hand-offs behind. Their facts now live in the module documents and the journal. The working documents only lengthen the tree and go stale, and an agent reading the tree cannot tell the record from the scaffolding. Cost also matters: small tasks should not need the full hand-off gate.

## Options

1. Keep everything: nothing is lost, but the tree only grows and the module documents are never forced to carry the result.
2. A hard gate that blocks closing a feature: safe, but design D8 says closing is a validation rule, not a gate, and a gate cannot clear an old backlog.
3. A close-out command plus a warning rule: one command folds the working documents into one journal entry and removes them after refusing every unsafe case; ACF058 reports a done feature that still has tasks; ACF059 checks that module documents state facts rather than list code.

## Decision

Option 3: `ackit close-out <feature>` (dry run by default, `--apply` to write), ACF058 and ACF059 as warnings, a `module-record` check in the feature hand-off gate, and `status_gate.skip_small` so a task at or below `points.auto_start_max` needs no gate.

## Why

The result must live in one place (the module documents) and the working documents must go once it does. Refusals in code (not done, open task, no module record, a kept document still linking to a removed one, no single journal) make the removal safe; version control keeps the history. Warnings, not errors, keep older bundles valid and leave the timing to the owner.

## Consequences

Adopters can clear a backlog feature by feature. A bundle whose released features are linked from kept documents (as ackit's own `docs` bundle is) sets `severity: {ACF058: off}`. Issues carry no feature link, so the caller names them with `--issue`. Supersedes: none.
