---
type: task
id: T-040
title: Migration rehearsals on eight real bundles
status: done
feature: F-007
points: 3
assignee: agent/claude
history:
- draft
- status: ready
  at: '2026-12-01T09:17:37Z'
  by: agent/claude
  note: T-040 ready (signed off by the owner)
- status: in-progress
  at: '2026-12-01T09:17:37Z'
  by: agent/claude
  note: T-040 rehearsals run on copies in a separate working copy
- status: in-review
  at: '2026-12-01T09:23:28Z'
  by: agent/claude
  note: T-040 rehearsals done on copies; evidence EV-T-040-*; kit fix ported
- status: done
  at: '2026-12-01T09:46:18Z'
  by: agent/claude
  note: 'T-040 done: REV-T-035-040 approve; findings fixed (F-007 journal 2026-12-01)'
generated:
  by: ackit/1.4.0
  at: '2026-12-01T07:55:13Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T09:03:44Z'
signoff:
  by: human:kit-owner
  at: '2026-12-01T09:03:44Z'
---

<!-- ACF task: A unit of work, small enough for one agent session; usually under a feature, and it may have a parent task.
  writes: planner or developer | reviews: reviewer | signs off: reviewer
  update when: status changes
  rules:
  - Names the module(s) it touches.
  - `feature` is optional; `parent` (optional) is another task, within `trees.max_depth` and without a loop (ACF049).
  - `assignee` is the person or agent doing it; `branch` the work branch; `tracker_refs` a list of `{kind, key}` (ACF034).
  - Acceptance criteria are checkable.
  - `points` (optional) is in the configured scale; above `signoff_max` it is split before it is ready, above `auto_start_max` it needs `signoff`.
  - `runs` (optional) records each run: id, at, outcome, and optionally tokens, turns, commit, by.
  - `Known` bullets each carry a source and no hedge word; `Unknown` bullets each say `find:` and `blocking: yes|no`; `Limitations` is not empty past draft (ACF050 to ACF053). A `blocking: yes` unknown stops the start gate.
  - Closed with evidence required: a passing test-evidence for the task, or `evidence_waiver: {reason, by: human:<id>, at}` (ACF054); for each module it names, a changes entry whose Task label names it or a `## Knowledge capture` section (ACF055). Tasks closed before the bundle's migration are exempt.
-->

## Goal

Copy each of the eight real 1.x bundles (labels adopter-A to adopter-H; map in `.local/plans/rehearsal-labels.md`) to `/tmp`, run `migrate --dry-run`, `migrate`, `validate --strict`, `board`, and `module show` where modules exist; fix the kit where the cause is the kit; write ADOPTION section 10 steps where the cause is the bundle. Originals read-only. Modules touched: `src/ackit/migrate.py` (only if a kit defect), `docs/ADOPTION.md`, evidence.

## Acceptance criteria

- One test-evidence record per label with dry-run counts, post-migration validate counts and manual steps; a summary table
- Each copy reaches strict 0 errors, or each remaining error has an ADOPTION section 10 step
- No original bundle changed (checked with `git status` in each repository before and after)
- No real bundle name or path in a tracked file

## Known

- ACF versions: five bundles at 1.4, two at 1.3, one at 1.1 (checked: `acf_version` in each `ackit.yaml` @ 2026-12-01)
- `ackit migrate` is described in `docs/ADOPTION.md` section 10
- `migrate` takes ACF 1.1 and 1.3 bundles directly, with no intermediate step (checked: `migrate` on the copies of adopter-H (1.1), adopter-B and adopter-F (1.3) @ 2026-12-01)
- After `migrate` the only errors left on the eight copies are ACF053 on open tasks (adopter-B, D, E) and ACF046 on one bundle with its own status set (adopter-F): EV-T-040-migration-rehearsals
- The warnings left (ACF008, ACF045) existed before the move: EV-T-040-migration-rehearsals
- Originals unchanged: per-bundle file hashes and `git status` counts equal before and after (checked: scratch hash lists @ 2026-12-01)

## Unknown

none

## Limitations

Rehearsals ran on copies only. `--history-dates` and `tools/history-from-git.py` were not exercised, since the copies have no git history, so history entries stay plain strings and boards show them as undated. The manual steps on the copies used rehearsal wording (`none known`, `none`); an owner writes the real bullets. `validate --strict` exits 1 while any warning is left, so five bundles need ADOPTION step 7 for exit 0. The real migrations are F-007 plan step 11, each on its owner's word.
