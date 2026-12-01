---
type: feature-stage
title: 'Plan: Modules, basic tasks and boards'
status: signed-off
feature: F-006
stage: plan
generated:
  by: agent/claude-opus-5-5
  at: '2026-11-27T18:20:00Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:05:55Z'
history:
- draft
- status: signed-off
  at: '2026-12-01T07:05:55Z'
  by: human:kit-owner
signoff:
  by: human:kit-owner
  at: '2026-12-01T07:05:55Z'
---

## Steps

Built in task order on branch `f-006-modules-tasks-and-boards` of the published clone; each task ends with the full
suite green, `ackit validate docs --strict` clean, an `EV-T-nnn` record and an independent read-only review
(`REV-T-nnn`). Later tasks build on earlier ones, so they run one after another.

1. T-024: history `note`, finish I-004 (D3).
2. T-025: status categories, `projects`, the one status-set resolver, ACF046, ACF047 (D1).
3. T-026: status gate on `ackit status` and `ackit verify --status`; verify checks transitions (D2).
4. T-027: module fields, folder modules, `module-part`, part templates, changes entries ACF048, `modules` on more
   types (D4).
5. T-028: trees ACF049; task and issue fields, `tracker_refs`, default assignee, `ackit task for-branch` (D5, D6).
6. T-029: Known / Unknown / Limitations, ACF050 to ACF053, gate checks (D7).
7. T-030: evidence or waiver at close ACF054, knowledge capture ACF055 (D8).
8. T-031: `ackit module show`, `ackit board`, `ackit backlog` (D9).
9. T-032: remove `epic`, ACF 2.0, `ackit migrate`, `tools/history-from-git.py` (D10, D11).
10. T-033: role prompts (D12).
11. T-034: SPEC, DOC-TYPES, CHANGELOG, ADOPTION, ADR-0022 to ADR-0033 (`proposed`), the kit's own bundle migrated
    to 2.0.

After the kit: a small pilot module (adopter side, not in this repository), then a large one; the template is
adjusted from both (01-analysis, "Pilot").

## Risks

- A consumer that reads history as plain strings or requires `feature` on a task breaks on 2.0 until it changes;
  recorded, not changed here.
- 2.0 makes the K/U/L sections required; every open task of every bundle needs them filled by a person or agent after
  `ackit migrate`. Closed items are exempt (D11).
- Built before the analysis sign-off (journal 2026-11-27); a design answer the owner corrects means rework.
