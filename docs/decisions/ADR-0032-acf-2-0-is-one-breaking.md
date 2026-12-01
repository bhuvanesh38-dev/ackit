---
type: decision
id: ADR-0032
title: ACF 2.0 is one breaking release with a one-time migrate
status: accepted
description: 'ACF 2.0 is one breaking release: a bundle below 2.0 fails ACF014, and ackit migrate rewrites
  it once; dated history for old entries comes from a separate tool that reads git'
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

The changes of F-006 alter required sections (`Scope`, `Known`, `Unknown`, `Limitations`), remove a type and change what a closed item needs. The owner chose 2.0 only, no support for older versions, every bundle rewritten once (01-analysis, owner decisions round 2, point 6). Old history has no dates, and the core runs no git (ADR-0016), so dates cannot come from inside `ackit`.

## Options

1. An additive 1.5 followed by 2.0 (01-analysis, steps 1 and 2): gentler, two upgrades. Rejected by the owner (round 2, decision 6).
2. A compatibility mode that validates 1.x bundles as before: no forced rewrite. Cost: two rule sets to maintain for ever.
3. 2.0 only with `ackit migrate`: ACF014 fails a lower version and names the command; migrate sets `acf_version: "2.0"` and `migrated: {from, at}`, converts epics, renames the module section to `Scope`, adds empty `Known`, `Unknown`, `Limitations` headings and writes nothing it cannot derive; a second run changes nothing. For dates, `tools/history-from-git.py` (outside `src/ackit`, run by the adopter) writes a JSON file that `ackit migrate --history-dates` applies where the status sequence matches.
Git inside migrate was rejected: it breaks ADR-0016.

## Decision

Option 3. Items closed before `migrated.at` are exempt from ACF050 to ACF055 (they are history, not new work). A bundle already at 2.0 is not rewritten, but migrate still lists what a person has not yet done.

## Why

One format is cheaper to keep correct than two; the migration date is the one fact that lets old closed work stay valid without being rewritten (02-design, D11 and open question 4). Keeping git in a separate tool keeps the core offline, so ADR-0016 holds.

## Consequences

Easier: a single rule set and a clear upgrade path. Harder: every adopter runs migrate once and then fills the new sections by hand. Breaks: validation of any 1.x bundle changes (the unchanged-validation guarantee of 1.x ends); `ackit index --write` does not upgrade a bundle; a consumer that reads plain history entries or requires `feature` on a task breaks (ADOPTION, section 11, lists the breaks); the API `Bundle.status_set` is removed in favour of `statuses.set_for` (ADR-0022). Supersedes: none.
