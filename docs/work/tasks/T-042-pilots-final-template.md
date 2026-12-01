---
type: task
id: T-042
title: Pilots against the final template
status: done
feature: F-007
points: 1
assignee: agent/claude
history:
- draft
- status: ready
  at: '2026-12-01T09:51:38Z'
  by: agent/claude
  note: pilots validated against final template; plan clear
- status: in-progress
  at: '2026-12-01T09:51:38Z'
  by: agent/claude
  note: started
- status: in-review
  at: '2026-12-01T09:52:32Z'
  by: agent/claude
  note: pilots validate strict 0/0, rollup confirmed; evidence EV-T-042
- status: done
  at: '2026-12-01T13:32:02Z'
  by: agent/claude
  note: REV-F-007-release-final approve; pilots rechecked after T-045 (EV-T-042)
generated:
  by: ackit/1.4.0
  at: '2026-12-01T07:55:14Z'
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

Update the two local pilot module sets (`.local/pilots/f006-pilot-modules/`) to the template after T-035 to T-037, validate them, and check that `ackit module show --sub` on the form-builder tree rolls up blocking unknowns. Public evidence gives counts only. Modules touched: `.local/` only, evidence.

## Acceptance criteria

- Both pilots validate with 0 errors under the final rules
- `module show --sub` on the form-builder tree lists the blocking unknowns of its children
- No pilot content in a tracked file

## Known

- Both pilot sets validate strict with 0 errors and 0 warnings in a scratch bundle built around them; before the update they had 62 errors between them (missing `Known` or `Unknown` on every part, prose in a module's `Known`). — [EV-T-042-pilots-final-template](/evidence/EV-T-042-pilots-final-template.md) @ 2026-12-01
- `module show --with-sub` on the tree lists the blocking unknowns of its children and of their parts first, then the non-blocking ones, each with its part file. — [EV-T-042-pilots-final-template](/evidence/EV-T-042-pilots-final-template.md) @ 2026-12-01
- The pilots and the scratch bundle are in `.local/` (git-ignored); the public evidence holds counts only. — checked: `git check-ignore -v .local/pilots/bundle` @ 2026-12-01

## Unknown

none

## Limitations

Template friction found while moving the pilots (no kit code changed; each one is a candidate for a later release):

- `path_exclude` has no negation, so a module whose root is a package shared with other modules (entities of the whole product in one folder) cannot be narrowed to its own files; the staleness reading stays too broad there.
- Two modules can claim the same file (one owns a slice of a service, another owns the whole service); the kit has no way to declare slice ownership and does not check overlap between modules.
- `## Doc disagreements` and `## Tests` are not checked: no rule requires an issue link on a disagreement entry, and a test path can rot; one count in the pilots had drifted (a counted test list that was off by two).
- A child module with no `rules-and-traps` part has no home for a code-versus-comment disagreement; it ended up in another part's `Known`.
- The same unknown can be found by a parent and by a child; the one-home rule is not checked, so it was merged by hand (and two documents had stated different counts for the same fact, which no check can see).
- A doc-fix issue must carry five sections (Reproduction, Cause, Fix) that say little for a wrong sentence in a document.
- A scratch bundle around a module set needs an entry file with four fixed sections before strict passes; `ackit init` makes it, copying `examples/` shapes by hand does not.
- Lifting sourced bullets from a part body into `Known` needs an `@ <commit>` added to each one (25 here); a `file:line` source alone does not satisfy ACF050.
- `module show` prints a module's Limitations on one line, joined with dashes, which is hard to read for long lists.
- Not covered by this run: facts that did not move were not re-checked against the code.
