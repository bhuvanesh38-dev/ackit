---
type: feature-stage
title: 'Design: One owner for each gate check'
status: signed-off
feature: F-003
stage: design
generated:
  by: ackit/1.3.0
  at: '2026-11-23T07:56:16Z'
verified:
- by: human:kit-owner
  at: '2026-11-23T09:34:15Z'
history:
- status: draft
  at: '2026-11-23T08:00:24Z'
  by: process:git-history
  note: dated from commit 0bae8ec
- status: signed-off
  at: '2026-11-23T09:34:28Z'
  by: process:git-history
  note: dated from commit a60463a
signoff:
  by: human:kit-owner
  at: '2026-11-23T09:34:15Z'
---

## Approach

**Principle.** One owner for each fact. Today an adopter's gate script does all its checks, run by the kit through gate entries; the store is not yet an ACF bundle, so the kit rules cannot run against it. The ownership table therefore has two columns: who owns the check today, and who owns it after the store adopts the kit.

| Check kind | Owner today | Owner after adoption | Note |
|---|---|---|---|
| Protected branch | gate (code clone) | gate | policy of the adopter |
| Session context | gate | kit rule (format) + gate ("updated today", path) | different facts, no overlap once the format part leaves the script |
| Migration naming and content | gate (code clone) | gate | build-tool and database policy |
| Build smoke test | gate (code clone, push) | gate | adopter build |
| Link integrity | gate | kit rule ACF008 | generic |
| Journal nudge | gate | gate (nudge, needs the staged diff); kit rule ACF020 owns journal format | not a split: two facts |
| Index freshness | gate | kit rule ACF024 | the gate and the kit list different files; the migration maps it |
| Reference staleness | gate | gate until a field mapping exists | a field and scope difference (a last-verified field on staged files against `review_by` on all documents), not a severity one |
| Entry file size | gate | kit rule ACF013 with a larger budget and severity warn (overlay `severities`); the second file's budget stays in the gate | |
| Local-only leakage, traceability, SQL-in-store | gate / script | gate | adopter policy or needs git state |
| Language conversions, store PR before code push | gate (code clone) | gate | adopter policy |
| Dummy commits, override remote | gate | gate until a second adopter wants them | generic by nature, but one user |

Nothing moves into the kit core in this feature. The adoption change (A5) lists the script lines the adopter drops once a kit rule owns the fact: the entry-file part of the size check, the link part of the link check, the index part of the index check, the format part of the session-context check.

**What the equivalence test must prove.** Both routes run the same script, so equal exit codes alone prove little. The test targets what the kit route changes and what the direct route does:
1. Per check, the verdict (`pass`, `warn`, `fail`, `skipped`) parsed from each section of the gate's output is the same in the direct route (git hook calls the gate, as the adopter does today) and the kit route (hook calls `ackit checks run`), on identical repository state, with a case that makes the check fire and a clean case.
2. A check that is skipped in both routes is not proven; a check that cannot be made to fire is recorded as not proven with the reason.
3. Wrapper behaviour: the gate finds its sibling scripts through the temporary link (it resolves its own path with `readlink -f`), the default timeout and the 64 KiB output cap hold against the gate's real runtime and output on a full copy, push-mode input reaches the gate, and an amend passes while an empty commit blocks.

**Scratch environment and safety.** The harness lives in an adopter overlay, not in the core docs. The scratch store is built from `git archive HEAD` of the store (committed files only; the live working tree is never read or changed), its `origin` is a bare repository under `/tmp`, and the scratch code clone's links point at the scratch store. A push-side check calls an issue tracker's API with the developer's credentials; the harness sets the gate's documented test overrides to local values so nothing leaves the machine and no real token is read. The emergency skip variable is never used.

## Alternatives

1. Compare exit codes only: rejected, both routes run the same script, so it can pass without proving anything.
2. Run on a live store: rejected, it changes shared state and the work of others; the kit does not edit the store.
3. Rebuild the checks as kit rules to make them comparable: rejected, it creates overlap and only one adopter gate has been examined.
4. Test with the real code repository: rejected, large and slow; a scratch code repository with the needed files fires the same checks. The build check uses a stub build command, and the full build stays unproven in the test and is recorded so.

## Decisions

- D1. Ownership as in the table; no check moves into the core.
- D2. Entry-file size: the kit's size rule (ACF013) is set to warn with a larger budget in the adopter's overlay (`severities`, `agents_md_max_lines`), matching the gate; no code change.
- D3. Reference staleness stays with the gate until a field mapping is designed; not a severity setting.
- D4. The equivalence test compares per-check verdicts on firing and clean cases, not exit codes alone.
- D5. Scratch safety rules above are mandatory and checked by the harness before any push-mode case runs.
- D6. A check not proven to fire is reported as not proven; the feature does not claim criterion 3 for it.
