---
type: feature-stage
title: 'Analysis: One owner for each gate check'
status: signed-off
signoff:
  by: human:kit-owner
  at: '2026-11-23T09:18:35Z'
feature: F-003
stage: analysis
generated:
  by: ackit/1.3.0
  at: '2026-11-23T07:56:16Z'
verified:
- by: human:kit-owner
  at: '2026-11-23T09:18:35Z'
history:
- status: draft
  at: '2026-11-23T08:00:24Z'
  by: process:git-history
  note: dated from commit 0bae8ec
- status: signed-off
  at: '2026-11-23T09:21:06Z'
  by: process:git-history
  note: dated from commit 0842986
---

## Problem

An adopter's gate checks (the numbered commit and push checks of a shared store) are all reachable through the kit (T-012), but ownership can be muddled. A check can be done twice (a kit rule and the same section of the adopter's script), by the wrong owner (a generic fact kept in an adopter script, or an adopter policy turned into a kit rule), or with two severities (a kit rule is an error where the adopter's gate only warns). Success criterion 3 of E-002 also asks that each check has a test that makes it fire; at this point only the protected-branch and dummy-commit checks were seen to fire. The kit must be finished and proven before a store is migrated.

## Findings

Facts (read 2026-11-23, an adopter overlay's checks table and the adopter's gate script):

- Dispositions today: some checks are served by a kit rule, some by a rule plus the gate, most by an entry. The gate entry runs the whole script, so any check also built as a kit rule would run twice until the script drops its copy.
- Differences found: one size check is an error in the kit and a warning in the gate; one staleness check tests `review_by` in the kit and a different field in the gate; one index check reads a different file in the kit and in the gate.
- Generic by nature (assessment, not yet decided): empty or whitespace-only commits, overriding remote changes, a protected-branch guard (the kit already has `branch_policy`), local-only leakage, "context updated today". Specific to an adopter: migration naming and content, the build, language conversions, data-changing SQL, a store pull request before the code push.
- Proven so far: the gate runs under a hook through `ackit checks run` (T-012); the dummy-commit check passes an amend and blocks an empty commit with the real gate on a scratch repo. Not proven: an end-to-end run with the bundle installed in a store, the push checks in a real push, and a same-result comparison for every check.
- The kit core must not name an organisation (the leakage test); organisation settings stay in an adopter overlay.

## Open questions

1. Is each generic check owned by the kit, or does the adopter's script keep it? (the owner decides; ADR to record it)
2. For the split checks, where is the line? In particular the severity of the size check and the field mapping for the staleness check.
3. Does an adopter drop its copy of a check only in its adoption change (recommended), or sooner?
4. The equivalence test needs a scratch copy of a store; confirm it may be a copy under /tmp and never a live store.

## Scope decision after review (2026-11-23)

Only one adopter's gate has been examined, so moving generic checks into the kit core has no second user and creates overlap with the adopter's script until it adopts the kit. Reduced scope: (A3) one owner and one severity for each split check, (A4) an equivalence test of every check on a scratch copy, (A5) the written contents of the adoption change. Moving a generic check into the core waits for a second adopter or for the adopter's own decision.
