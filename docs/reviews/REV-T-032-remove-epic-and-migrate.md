---
type: review
title: 'Review of T-032: Remove epic, ACF 2.0 and ackit migrate'
item: T-032
role: reviewer
verdict: approve
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T15:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted F-006 work), 2026-11-28, against D10, D11 and D4 of `02-design.md` and the criteria of T-032. The reviewer re-ran the full suite (688 passed, 1 skipped, 298 s), `ackit validate docs --strict` (192 documents, 0 errors, 0 warnings) and both examples (25 and 16 documents, 0 errors, 0 warnings), grepped the live surface case-insensitively for `epic`, and probed `ackit migrate` on scratch bundles (CRLF epic, epic with and without `external_id`, absolute and relative links, a link inside a code span, a flow-style and a block-style history, unknown keys, a bundle declaring its own `epic` type, an already-2.0 bundle, a missing bundle, a directory with no index, malicious history-file keys) and `tools/history-from-git.py` on a throwaway repository with a rename and set commit dates.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | minor | src/ackit/migrate.py:36, :47; src/ackit/validate.py:618 | ACF014 only judges a value of the form `MAJOR.MINOR`. Probed: `"1.4.0"`, `1` (integer), `abc` and `v1.4` all pass ACF014 silently, and `ackit migrate` treats them as "unversioned or current" (a bundle with `"1.4.0"` is migrated, but `validate` never told the owner to). `"2"`, `2.0` (float), `"2.0.1"`, `"10.0"` pass as they should; `"1.10"` and `1.4` fail with the message naming `ackit migrate`; missing fails | Parse `MAJOR[.MINOR[.PATCH]]` and fail a value that does not parse (or say in SPEC that only MAJOR.MINOR is judged) |
| 2 | minor | src/ackit/migrate.py:253 and :344 (`read_text`/`write_text`) | "The rest of each file as written" is not true for line endings: a CRLF file the migration touches comes back LF (probed on a CRLF epic: no `^M` left). Content and keys are kept, only the endings of whole touched files change | Read and write with `newline=""`, or state the limit in SPEC section 13 |
| 3 | minor | src/ackit/migrate.py (`feat`, :318) | A trailing comment on a replaced line is lost: `epic: E-001   # c` becomes the `tracker_refs` block without `# c`. Comments elsewhere, flow lists and unknown keys are kept | Accept; name it in the Limitations of T-032 |
| 4 | minor | src/ackit/cli.py:343; src/ackit/migrate.py:247 | Leftovers ("need a person", exit 1) are reported once. The bundle is already at 2.0 after that run, so the second run says "already at ACF 2.0", exit 0, and the list is gone (probed: `epic: E-404` and a bundle with its own `epic` type). The Limitations text of T-032 says the list must be fixed by hand, but the list is not kept anywhere | Print the leftovers in the changes list of `index.md`'s `migrated` record, or tell the user to save the output; at least say it in the exit message |
| 5 | minor | docs/work/tasks/T-001-baseline-and-guard.md:13 and 48 other documents (`former_history` of the three epics too) | The history dates are not transition dates. The clone has one commit, so the tool wrote `{status: done, at: 2026-11-27T03:57:37Z, by: process:git-history, note: dated from commit f1589f7}` on every closed item; T-001 was closed days earlier (its `generated.at` is 2026-11-20). The note says where the date came from, so it is not false, but `at` on a `done` entry reads as the day the item closed, and the next `ackit status` entries are real. It also feeds `exempt.py` only through `migrated.at`, so no rule depends on it | Drop the 49 dated entries (leave the history plain) or keep them and say so in the T-032 evidence as publish-commit dates, not close dates; the history tool should not date a repository that has one commit |
| 6 | minor | tools/history-from-git.py:70 (`commits_of`) | `git log --name-only` prints a non-ASCII file name quoted and escaped unless `core.quotepath` is off or `-z` is used; `git show <sha>:<quoted path>` then fails and the file is silently skipped (`check=False`). ASCII names, renames (`--follow`), a file with no history, a status git never showed, the UTC conversion of a `+05:30` committer date and a non-git directory (exit 2) were probed and are right. Only argument lists are used, no shell | Add `-c core.quotepath=off` or `-z` |
| 7 | info | src/ackit/migrate.py:285 | A bundle that declares its own `epic` type: its epic documents are left alone and every `epic:` on a feature is listed as "names no epic document", exit 1, although the feature has a real epic document. Documented as an Unknown in T-032 and consistent with "the tool leaves such documents alone" | none |
| 8 | info | docs/reference/epics/E-00*.md | The converted epic documents keep their old template guidance comment ("ACF epic: ...", "closed when all features are done") and the unfilled template body of E-003 ("The outcome this epic delivers."). Body is kept by design; the comment now describes a rule that no longer exists | optional: drop the guidance comment from the three files |

## Resolution

Not addressed in this record; findings 1, 4 and 5 are the ones worth a decision before the 1.5 release.

## Checks against the criteria

- Epic removed from the live surface: grep (case-insensitive, excluding docs/work, decisions, evidence, reviews, journals, sessions, handoffs, log.md) finds only the intended mentions: SPEC section 5 and 13, CHANGELOG, `migrate.py`, the migrated reference documents, `tests/test_migrate.py`, and the old CHANGELOG entries. No `epic` in the registry, templates, roles, examples, README, ADOPTION or DOC-TYPES (met).
- ACF014 and `acf_version` 2.0: met for well-formed values (finding 1 for the rest); `ackit init` writes "2.0", and `ackit index --write` on a fresh bundle keeps "2.0" (probed); it keeps a lower value only in a bundle that already had one, so only `migrate` raises it (met).
- migrate: idempotent (second run byte-identical, md5 over the tree), `--dry-run` writes nothing (md5 unchanged), `--json` carries bundle, from, to, already, dry_run, changes, left, notes; exit 0 done, 1 leftovers, 2 missing bundle, no root index, unreadable or non-object `--history-dates` (met). Epic with `external_id` gives that key, without it the id; absolute and relative links, fragments, and a link inside a code span (left alone) are right; `Responsibility` becomes `Scope`; empty `Known`/`Unknown`/`Limitations` are added to the module and the open task, not to nothing else.
- `--history-dates`: matching sequences are dated in block and flow style; a partial match dates the matching entries and leaves the others plain; a mismatch is left as written with a note; keys like `../evil.md` and `/tmp/rv/evil2.md` are only looked up, never written (probed: nothing created outside the bundle) (met).
- Core runs no git and no network: `migrate.py` imports neither; the tripwire tests pass (met).
- SPEC section 9 and 13, `RULE_TEXT`, CHANGELOG and DOC-TYPES agree on the ACF014 text and the migrate steps (met). No company, product, host or person names in the added text; older kit documents that carried such names were pre-existing and were only moved (met).
- Kit bundle: `docs/index.md` carries `migrated`, features carry `tracker_refs`, epics sit under `docs/reference/epics/` with `former_*` keys; the converted references are sensible (finding 8 aside); dates see finding 5.

## Verdict

approve. Minor findings only. Finding 5 is the one that could mislead a reader of the kit's own history; findings 1 and 4 are the two that let a bundle stay below 2.0 or lose its leftover list without a message.
