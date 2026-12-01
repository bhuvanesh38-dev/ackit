---
type: decision
id: ADR-0031
title: Epic is removed from the kit
status: accepted
description: The epic type, its template, the epic reference on feature, the children-done check and the
  business-analyst ownership of epics are removed; a tracker's epic is a tracker_refs entry
date: '2026-11-28'
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T09:55:43Z'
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

The owner directed that epics be removed (01-analysis, Directions) and asked how epic relates to module. The research found that an epic is a planning concept kept by planning tools and dropped by knowledge and agent tools; that delivery grouping and structural grouping are separate axes; and that an epic cannot be expressed as a link to a module (01-analysis, Findings points 1 and 2). Epic was on about 84 lines in 45 files of the kit.

## Options

1. Keep epic and add module links: no break. Cost: a type that holds no knowledge the feature or the tracker does not already hold, and a false link between two different axes.
2. Deprecate epic for a release and remove it later: gentle. Cost: the owner chose 2.0 only, with no compatibility mode (round 2 point 6).
3. Remove it in 2.0. A task or feature may carry the tracker's epic key as `tracker_refs: [{kind: epic, key: PROJ-12}]`, so nothing is lost and nothing is checked; a bundle that wants epic documents declares its own `epic` type under `types:`.

## Decision

Option 3. `ackit migrate` moves `epic:` values to `tracker_refs` and turns each epic document into a `reference` document under `reference/epics/` (body kept, `former_type: epic`, `former_id`).

## Why

Planning belongs to the tracker; the kit is a knowledge base that keeps the why and the what-was-done of work (01-analysis, Problem). The conversion keeps every epic's text readable as history instead of deleting it.

## Consequences

Easier: one type and one check fewer, no planner concept in the format. Harder: a team that used epic documents loses the type, the `children-done` completeness check and the owner role, and must declare its own type to keep them. Breaks: CHANGELOG 1.0.0 promised the type names, so this is a major version; a bundle that uses epic documents must migrate them (01-analysis, "The kit and its users today"). Supersedes: none.
