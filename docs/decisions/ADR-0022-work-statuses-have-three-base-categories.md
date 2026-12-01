---
type: decision
id: ADR-0022
title: Work statuses have three base categories, and projects define their own
status: accepted
description: Gates, boards and backlogs read one of three base categories (open, in-progress, closed);
  a project maps its own status names onto them and says which closed statuses need evidence
date: '2026-11-28'
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T09:55:33Z'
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

A task has to fit agile, kanban and waterfall teams, so a team must be able to name its own statuses. Boards, backlogs and the evidence rule need to know what a status means without knowing its name. The 1.4 `work` set has one fixed list of names (`draft`, `ready`, `in-progress`, `in-review`, `blocked`, `done`, `cancelled`), and a bundle could replace it, but nothing said which statuses are finished, so a gate or a board could not read them from a replacement set. The research of F-006 (01-analysis, Findings point 3) found fixed categories under team-named statuses in every tool examined (three to five categories), with reports and dates reading the category. The owner chose three categories and project-defined closed outcomes (01-analysis, owner decisions round 2 point 1 and round 3 point 2).

## Options

1. Keep one fixed status list: simplest, no new schema. Cost: a team that wants `on-hold` or `qa` cannot have it, and a replaced set cannot be read by gates and boards.
2. Six categories (`todo`, `active`, `on-hold`, `review`, `done`, `cancelled`), the first proposal of 01-analysis: closer to what trackers show. Cost: more categories to map and to keep in step, and `review` and `on-hold` are naming choices that differ between teams. Rejected by the owner (round 2).
3. Three base categories, a mapping in each status set, and a per-project set that replaces a set by name: a team keeps its names, boards and rules read the category, and each closed status says whether it needs evidence. Cost: a new schema in the status sets and a rule that every status of a work set is mapped.

## Decision

Option 3. A status set gains `category: {<status>: open|in-progress|closed}` and, for each closed status, `evidence: {<status>: required|none}`; every status of a set used by a work type is mapped (ACF046). The core `work` set maps `draft` and `ready` to open, `in-progress`, `in-review` and `blocked` to in-progress, `done` and `cancelled` to closed, with evidence required for `done` only. `ackit.yaml` may carry `projects: {<id>: {repositories, status_sets, status_gate}}`; a project's `status_sets` replace sets by name for the documents whose `project` is that id, and a `project` that is not known is ACF047. One function, `statuses.set_for`, picks the set; validation, `ackit status`, the migration exemption and boards call it. The gates read the resolved set too (SPEC section 10): the start gate passes a status in the `in-progress` category, or an `open` one with a legal transition into `in-progress`; the hand-off gate passes an `in-progress` status that can move into a closed status with `evidence: required`, into a status of the effective `status_gate.on`, or into another `in-progress` status that moves straight into such a closed status; a dependency is done when its status is closed with `evidence: required`. The category alone is not the test, so `blocked` (in-progress, but only back to `in-progress`) cannot hand off.

## Why

Reports and rules must not depend on names, and the three categories are the smallest set that tells apart what is waiting, what is moving and what is finished (01-analysis, Findings point 3; owner round 2). Putting the evidence rule on the closed status, not on the name `done`, lets a project add `wontfix` or `released` and decide for each whether proof is needed (owner round 3 point 2). One resolver in one place follows the kit rule of one owner for each piece of logic; the builders of T-025 to T-031 would otherwise have copied the lookup.

## Consequences

Easier: a project names its statuses freely; boards, backlogs, the evidence rule and the gates read the category, the evidence entry and the transitions, so renaming `in-review` to `qa` keeps `qa -> done` working. Harder for a project: a status that should be able to hand off needs a legal transition into a closed status needing evidence (or into a `status_gate.on` status); a status that only pauses (`on-hold`) correctly cannot. Harder: a bundle that replaces the `work` set must now map every status and every closed status, or ACF046 fails it. Breaks: a 1.4 bundle that replaced `work` has no mapping and fails until it adds one; `ackit migrate` does not write the mapping because it cannot derive it. `blocked` stays in the core set and counts as in-progress; a project adds `on-hold` itself (SPEC section 6). Supersedes: none.
