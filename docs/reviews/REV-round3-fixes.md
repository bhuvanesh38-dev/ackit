---
type: review
title: 'Review of the round-3 fixes for T-029 to T-030 and the history re-dating'
item: T-029
role: reviewer
verdict: changes-requested
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T17:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted change), 2026-11-28, of the fixes asked in REV-T-029, REV-T-030 and REV-round2-fixes, and of the re-dating of the 49 history entries of the kit's own bundle. Each original failure was reproduced on fresh bundles through the validator and the CLI (about 80 probes); `tests/test_review_fixes_round3.py` (38 tests) was read and run. Full suite: 791 passed, 1 skipped, 0 failed (309 s). `ackit validate docs --strict`: 195 documents, 0 errors, 0 warnings; both examples strict: 25 and 16 documents, 0 errors. The re-dating was checked against the real history of the read-only kit repository (39 commits) with `git log` and `git show` only: all 49 entries (47 in `history`, 2 in `former_history` of the epics) were compared by script, and 12 were also read by hand.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | major | docs/work/features/F-004-support-and-per-environment-knowledge/feature.md:12-16, tools/history-from-git.py:85 | The one wrong date of the 49: F-004 `draft` is dated `2026-11-17T15:16:32Z` ("from commit f0b9aae"), but the file was added at `0bae8ec` (2026-11-23T13:30:24+05:30 = 08:00:24Z). `git log --follow` followed a copy (`C052`, from `examples/large/context/work/features/F-001-split-payment/feature.md`, a different document) back to the first publish commit. The tool's `commits_of` uses `--follow`, so any adopter file whose content resembles another file can be dated from the other file's history. The earliest date in EV-T-032's note ("2026-11-17T15:16:32Z to ...") is this entry, so the stated range is wrong too (the next earliest is later); "19 distinct commits" counts `f0b9aae` | Re-date the entry to `2026-11-23T08:00:24Z`, commit `0bae8ec`; make `commits_of` ignore copies (no copy detection: `git log --follow --no-renames` is not an option, so read `--diff-filter=A` for the first commit and follow only renames, or compare the status at the found path) and add a test with a copied file; correct the range in EV-T-032 |
| 2 | minor | tools/history-from-git.py, EV-T-032 note | Only the final status of each item is dated; the earlier entries stay plain strings (T-001 shows `draft, ready, in-progress, in-review` plain, then `done` dated), although the kit's real history has commits for the earlier statuses of F-002 to F-005 and the epics. The design (D11) says "for each status in the item's history"; the evidence says "only the final status" for the one-commit case and "re-dated from the real history" for this one without saying the earlier entries stay plain. `board --mode started` therefore sees none of the kit's own work | State in the note that earlier entries stay plain; consider dating every status git shows |
| 3 | minor | src/ackit/knowledge.py:87-95 (`unknowns`) | A numbered item is now an unknown (fixed; a `1. ... blocking: yes` fails the start gate, probed), but an `Unknown` written as a paragraph or a table row is still not read at all: `Need X. find: a, blocking: yes` and a `\| q \| find \| blocking \| yes \|` table give no unknown and no finding. The second half of REV-T-029 finding 1 (report non-bullet text under Unknown) was not done and is not in the Limitations of T-029 | Report text under `Unknown` that is not `none` and not a bullet as ACF052, or add one Limitations line |
| 4 | minor | src/ackit/knowledge.py:25-26, 104-117 (`_FILE_LIKE`, `_is_path`) | The false sources fixed are `1.2`, `/`, `R-squared`, `M-pesa`, `v1.2.3`, `10.0.0.1` (all fire ACF050, probed). Still accepted as a source: `x.y.z.w` and `foo.bar` (any dotted name with a letter). Still refused although they are repository paths: `Makefile`, `src/ackit/` (a directory), a path with no extension | Accept it as a documented limit (SPEC row for ACF050), or require a known extension / an existing file |
| 5 | minor | src/ackit/exempt.py:49-50 | One loophole stays by design: a plain-string close (`history: [..., done]`) is exempt whenever a `migrated` record exists, including a close made after the migration. The unparsable-`at` and hand-edited-status loopholes are closed (probed: not exempt). Writing a plain `done` is enough to skip ACF050 to ACF055 on new work | Let `ackit migrate` write a date for each plain close it sees (`closed_before`), or treat a plain close as exempt only when the item was in the bundle at migration; at least state it in SPEC |
| 6 | minor | docs/evidence/EV-T-025..028 (notes), EV-T-031, EV-T-033 | The notes now sit below the fence and say 791 passed and "193 documents"; the bundle has 195 documents (before the three review records). EV-T-032 says "193" and "191" in different places. The figures were true when written (the notes say so); the count moves with every added record | Quote the figure with its date, or state it without a count |
| 7 | minor | docs/work/tasks/T-025, T-027, T-028, T-029, T-031, T-034 | Still `draft` while their evidence says `pass` (REV-round2-fixes finding 4, REV-T-025-026-fixes finding 3 not done); T-026, T-030, T-033 are `in-review` | Move them |
| 8 | minor | docs/work/features/F-006-modules-tasks-and-boards/01-analysis.md, 03-plan.md, 06-journal.md; docs/reviews/REV-T-032-*.md | Added text named one consumer product (13 hits) and a private bundle. The kit's SPEC, CHANGELOG, DOC-TYPES, role files and source are free of such names (grep over the diff and the new files) | Reword the work records to describe the kit's own facts (done in T-044) |
| 9 | info | src/ackit/knowledge.py:62-80 (`bullets`) | Reproduced and fixed: numbered items (`1.`, `1)`) are bullets; a fenced block (also an unclosed one) is not read, so a Known list in a fence gives no false ACF050 | none |
| 10 | info | src/ackit/knowledge.py:30-31, 87-95 | Reproduced and fixed: `Find:` and `Blocking: YES` match; two `blocking:` words in one bullet is `ambiguous` (ACF052 fires, probed) and blocks (the gate fails closed) | none |
| 11 | info | src/ackit/knowledge.py:172-181 (`hedges_in`) | Reproduced and fixed: `[probably](https://x.y)` and `see [the probably doc](https://x.y)` no longer hedge; a hedge outside the link still fires | none |
| 12 | info | src/ackit/knowledge.py:119-131 (`_valid_at`) | Reproduced and fixed: `checked: pytest @ 2026-13-45` has no source (ACF050 fires); `@ 2026-11-27` and a 7-40 hex commit pass | none |
| 13 | info | src/ackit/validate.py (ACF012, ACF054), types.yaml | Reproduced and fixed: an issue with no evidence reports ACF054 once and ACF012 only for the missing review; a waived issue keeps only the review finding; a feature may carry `evidence_waiver`, is accepted by ACF012 and no longer a stray field | none |
| 14 | info | src/ackit/scaffold.py (`new module-part`), cli.py (`task for-branch`) | Reproduced and fixed: `--set module=M-nosuch` is refused ("module M-m1 does not exist in the bundle") and writes nothing; `task for-branch` warns on stderr for an unparsable file in `work/tasks/`, `decisions/` and at the bundle root | none |
| 15 | info | docs/work/tasks/T-025 Known, T-024 Known | Reproduced and fixed: T-025 now says where `set_for` is the one chooser and names the registry-only reads (`cli.py:460`, `importer.py:96`); T-024's Known bullets carry sources (path, test, evidence id) | none |

## Re-dating spot-check

All 49 entries compared by script (first commit that shows the status at the path, `git log` without `--follow`, plus the old `work/epics/` path for the epics), and these read by hand with `git show <sha>:docs/<path>`:

| Document, status | Date in bundle | Commit that first shows it | Result |
|---|---|---|---|
| E-002 `in-progress` (former_history) | 2026-11-23T08:00:24Z | `0bae8ec`; `37782dd` still `draft` | holds |
| E-003 `ready` (former_history) | 2026-11-23T09:44:32Z | `fb7df05`; `0bae8ec` still `draft` | holds |
| F-002 `in-review` | 2026-11-23T07:09:05Z | `37782dd` (12:39:05 +05:30) | holds |
| F-003 `done` | 2026-11-23T10:52:50Z | `b3e23ee` | holds |
| F-005 `done` | 2026-11-23T11:05:58Z | `901d465` | holds |
| T-016 `done` | 2026-11-23T10:32:20Z | `a8e56ab` | holds |
| T-020 `done` | 2026-11-23T11:44:07Z | `ea33a55` | holds |
| T-023 `done` | 2026-11-23T11:05:58Z | `901d465` | holds |
| I-002 `in-review` | 2026-11-19T10:08:29Z | `415bd05` (15:38:29 +05:30) | holds |
| T-001 `done` | 2026-11-23T07:09:05Z | `37782dd` | holds |
| F-004 `draft` | 2026-11-17T15:16:32Z | `0bae8ec` (2026-11-23), not `f0b9aae` | WRONG (finding 1) |

48 of 49 hold (the script reports one mismatch and no other). Exemption: 25 closed items (tasks, issues, features), all exempt through the dated rule (`is_exempt` true for each; `migrated.at` is 2026-11-28T09:19:19Z, every real date earlier); `validate docs --strict` has 0 errors. The F-004 feature is `draft`, so its wrong date does not touch the exemption.

## Resolution

Of the fixes asked, thirteen hold on reproduction (findings 9-15 and the exemption `at` and hand-edit cases). Not done: the paragraph and table form of an unknown (3), the path-shape edges (4), the plain-string close after migration (5), the status moves (7). Evidence notes are now placed correctly (6 is only the count). The history re-dating is sound except finding 1, a real tool defect that wrote a false date.

## Verdict

changes-requested. One wrong date, caused by a defect in `tools/history-from-git.py` that would date adopters' files from the wrong history; fix the entry and the tool (finding 1) and correct the range in EV-T-032. The rest are minor.
