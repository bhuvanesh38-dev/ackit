---
type: review
title: 'Review of T-044: remove private names and reword the documents'
item: T-044
role: reviewer
verdict: approve
status: final
generated:
  by: agent/claude
  at: '2026-12-01T11:36:40Z'
---

## Scope

Second-round read-only comparison of the tree after the second set of fixes (69 files in the round-2 diff) against the owner's rule: remove by default, reword as the kit's own account, keep the facts of records. Method as in round 1: a scan of contents and paths against every term of the leakage list, a text diff of every frontmatter block, a comparison of dates, ids and counts in record bodies, and a read of ADOPTION section 11 and the rewritten EV-T-044.

Leakage result: zero hits in file contents and zero in file paths for all terms. Remaining hints the terms miss (info): an environment variable name with "BETA" in it in several evidence records; file names that still say first-adopter; the install URL in ADOPTION step 1 (intended); one language-version pair in ADR-0017 and F-002 01-analysis; evidence commands that cite an adopter overlay harness that is not in the tree (adopters/ ships only example/); the leakage list is git-ignored and the test scans contents only (stated in T-044 Limitations).

Integrity: no at:, id, status, verdict or sign-off changed in round 2. Frontmatter changes are exactly the six titles, the F-003 description, the T-010 title and EV-T-044's own fields, as the owner described. Counts that identify a private store or codebase were removed on purpose; kit ids, dates, test counts and review hit counts are kept.

## Findings

1. minor. F-003 set and tasks T-012 to T-017 and their evidence still give a detailed account of one gate script (hook wiring, its defects, per-check proof) although now labelled "an adopter's".
2. minor. Kit measurements were dropped with the private counts: the wrapper timing and output-size measurements and the per-check firing table (EV-T-016 lines 24-50), the results table and class counts (EV-T-017 lines 20-28, E-002 line 54), the commit-mode case count (EV-T-015). The kit's 120 second default and 64 KiB cap are kept. The evidence now says "every case passes" without numbers.
3. minor. Redaction is still narrated in F-007 lines 94-97, F-006 06-journal line 32, REV-round3-fixes line 28 and REV-T-036-039 line 23 ("named one consumer product"); this tells an adopter nothing.
4. minor. Awkward or undefined wording: "the producer" in T-022 lines 38-45; "tools of the surrounding ecosystem" in REV-T-008 line 32; an adopter overlay harness cited by evidence commands (EV-T-014 line 17, EV-T-015 line 15, EV-T-016 line 15, EV-T-017 line 15, EV-F-003 line 16) that is not in the tree.
5. info. EV-T-044 was rewritten and its claims match the frontmatter diff; its generated.at moved earlier (12:00 to 11:40 on 2026-12-01).
6. info. Remaining non-term hints are listed in Scope.

## Resolution

Earlier findings: 1 (private adapter comparison table) resolved, now a table of the kit's own decided defaults. 2 (private class and key names) resolved, removed from EV-T-005. 3 (private repository and bundle stories) resolved, replaced by a short lesson without dates or counts. 4 (support tool retold) resolved except the single undefined word noted in finding 4 above. 5 (gate-script family) partly resolved, see finding 1. 6 (lost counts and dates) resolved by the owner's decision for identifying counts; kit facts checked, see finding 2. 7 (dangling "sample" overlay) resolved by wording; the harness path remains (finding 4). 8 (frontmatter) resolved: eight kit-name titles accepted, T-010 title and index line changed. 9 (peer proposal) resolved, removed. 10 (T-039, key rename) resolved: the key is restored and the count qualified. 11 (readability) mostly resolved, see finding 3. 12 (section 11 gaps) resolved, section 11 now carries the session-entry path, heading shape, labels, item field and status mapping.

Lead, on this review's findings (2026-12-01): 1 accepted: the F-003 family records how the kit's gate-ownership feature was proven against a real gate; with the script's counts and identifying details gone, what is left is the kit's evidence, and removing it would leave closed tasks without evidence. 2 partly restored: the kit's own wrapper measurements (output per bad document, the cap reached at about 190 documents, the 120-second timeout far away) are back in EV-T-016; the case counts and per-check tables stay out because they describe the adopter's gate, not the kit. 3 accepted: the four lines state what the release changed, in one clause each. 4 accepted: the harness paths are placeholders in recorded commands that ran against files outside this repository, and the evidence says so. 5: `generated.at` of EV-T-044 is the time the evidence was rewritten for the new criteria; the earlier value belonged to the first pass's evidence.

## Verdict

approve. No blocking or major item remains; the minor items may be fixed or accepted by the lead.
