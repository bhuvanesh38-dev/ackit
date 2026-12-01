---
type: task
id: T-044
title: Remove private names and reword the documents
status: done
feature: F-007
points: 3
assignee: agent/claude
history:
- draft
- status: ready
  at: '2026-12-01T10:50:09Z'
  by: agent/claude
  note: scope confirmed
- status: in-progress
  at: '2026-12-01T10:50:10Z'
  by: agent/claude
  note: start
- status: in-review
  at: '2026-12-01T10:55:12Z'
  by: agent/claude
  note: names made generic or removed; full suite pending note
- status: in-progress
  at: '2026-12-01T11:01:00Z'
  by: agent/claude
  note: re-scoped to 3 points (remove and reword); waits for owner sign-off
- status: in-review
  at: '2026-12-01T11:37:44Z'
  by: agent/claude
  note: reworded; review approve (REV-T-044-remove-and-reword); hand-off gate passes
- status: done
  at: '2026-12-01T11:48:33Z'
  by: human:kit-owner
  note: reviewed
generated:
  by: ackit/2.0.0
  at: '2026-12-01T10:49:29Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T11:06:15Z'
signoff:
  by: human:kit-owner
  at: '2026-12-01T11:06:15Z'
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

Remove the owner's private tools, stores, trackers and sessions from every file of the release, records included, by rewording each affected document as the kit's own account for any adopter, not by renaming words. Passages that exist only because of a private tool go; a generic subject stays only where a fact an adopter needs would lose it. A document about one private tool is folded into a generic one or removed. Modules touched: none (documents and the local leakage list only).

## Acceptance criteria

- Every leakage term matches nothing in file contents or file paths of the release tree, and the terms file has no exception pattern (the `(?!-session)` exception is gone).
- The nine `generated.by` actor values naming a session after the tracker product name a generic actor instead; no other `at:`, `by:`, id, status, number or sign-off changes (checked by a diff of those lines against restore point 16).
- Records damaged by the first pass are put right: the T-039 recorded command, the three reviews that quote a generic phrase as a name and count, and the owner's quoted words in the F-006 journal read as true statements without the names.
- The integration guide is either generic adopter guidance with no product internals, or folded into ADOPTION and removed; the F-002 set, ADR-0015 to ADR-0020, E-002 and the F-002 handoff describe the kit's shared-store support, not one private store.
- An independent review classifies every changed line and finds no rename that should have been a removal.
- `ackit validate docs --strict` and both examples 0/0; full suite passes.

## Known

- Owner decisions: `docs/journals/f-007-journal.md`, entries `decision: owner, remove and reword instead of renaming, and replace the public history` and `decision: owner, generic names in records and a clear module structure`
- First-pass review: `docs/journals/f-007-journal.md`, entry `finding: review of the first T-044 pass (changes requested)`
- Public history: checked: `git ls-remote origin` and `git rev-list --all` @ 2026-12-01 (one commit on `main`, no tags)

## Unknown

none

## Limitations

The public history is replaced only at release, by a separate force-push the owner asks for; until then the old commit stays public, and GitHub may serve it by its id until it is collected. The leakage list stays local and git-ignored because it holds the names; a fresh clone does not run it.
