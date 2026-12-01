---
type: test-evidence
title: 'Evidence for T-032: remove epic, ACF 2.0 and ackit migrate'
item: T-032
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-11-28T09:40:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_migrate.py tests/test_history_from_git.py   # 18 new tests
.venv/bin/python tools/history-from-git.py --bundle docs --out dates.json
.venv/bin/ackit migrate --bundle examples/small/context
.venv/bin/ackit migrate --bundle examples/large/context
.venv/bin/ackit migrate --bundle docs --history-dates dates.json
.venv/bin/ackit migrate --bundle docs                      # second run
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
.venv/bin/python -m pytest -q
```

The two migrations of `docs/` were first rehearsed on a scratch copy (dry run, real run, `index --write`, `validate --strict`: 191 documents, 0 errors, 0 warnings) before the real tree was touched.

## Results

```
new tests: 18 passed (migrate: version helpers, index keeps the version, root index and epics, modules and tasks, validity after migration,
  only the keys involved change, second run changes nothing, dry run, exit codes, epic ids still named, module with both headings,
  history dates match and mismatch, no network or child process; history tool: dating through a rename, a status git never showed,
  feed into migrate and no change to the repository, missing bundle)
full suite: 688 passed, 1 skipped, 0 failed
  (before: 669 passed, 1 skipped, 1 failed - the kit bundle strict check, which the migration fixes)

examples/small/context: ACF 1.2 -> 2.0, 1 change (root index); examples/large/context: ACF 1.2 -> 2.0, 1 change (root index); both validate --strict 0/0
docs (kit bundle): migrated ACF 1.4 -> 2.0, 63 change(s):
  root index record: 1 (migrated: {from: "1.4", at: 2026-11-28T09:19:19Z})
  epic: -> tracker_refs on features: 5 (F-001 to F-005; keys E-001, E-002, E-003, as the epics carry no external_id)
  epic documents -> reference/epics/ (former_type, former_id, former_status, former_history, description): 3
  links to the moved epic documents rewritten: 1 document
  empty Known/Unknown/Limitations headings on tasks that are not closed: 5 (T-022, T-031, T-032, T-033, T-034)
  history entries dated from tools/history-from-git.py: 49 (one per document; see below)
  needing a person: 0; second run: "already at ACF 2.0; nothing to migrate"
ackit validate docs --strict: 191 documents: 0 error(s), 0 warning(s)
```

The kit clone has git history from one published commit only, so the history tool dated, for each of 49 documents, only the final status (all at that one commit, note "dated from commit f1589f7"); the earlier entries of each history stay plain, as designed. A status git showed once at a publish commit is not a transition date and the note says where the date came from. Items closed before the migration (T-001 to T-021, T-023) are exempt through `migrated.at`; T-022 and T-031 to T-034 are open and carry empty headings.

## Coverage

Covered: ACF014 (a 1.0, 1.1 and 1.4 root index fail with the `ackit migrate` hint; 2.0 passes; the old guard test is replaced by this one); `ackit index --write` no longer upgrades a 1.x bundle; byte-for-byte unrelated keys, a frontmatter comment and an already complete file; the epic key as a scalar and a list, merged with an existing `tracker_refs`; an unknown epic left and listed; another document naming an epic id listed; a module with both Responsibility and Scope listed; the network and child-process tripwire for `migrate`; the history tool against a throwaway repository with explicit author and committer dates, through a rename, and its dates as UTC.

Not covered: a bundle whose `ackit.yaml` declares its own `epic` type (its documents are left alone; not exercised by a test); a `tracker_refs` that is not a list; a link in the reference-style form `[text]: url`; Windows path separators.

## Note 2026-11-28: history dates replaced by the real history

The 49 entries above were dated "from commit f1589f7", but that clone holds one published commit, so the date was the export date, not the day a status was reached. The kit's real history (39 commits, a separate read-only repository) was read with `tools/history-from-git.py --bundle <real repository>/docs --out /tmp/real-dates.json` (nothing was written to that repository; its `git log` and `git show` were the only calls). A one-off script then edited this clone's `docs/`: each history entry whose note was "dated from commit f1589f7" took the `at`, `by` and `note` the real history gives for that status of that document (the three epics were matched through their old paths `work/epics/...`, because the migration moved them to `reference/epics/...`), and an entry the real history does not give would have become a plain status string.

```
entries dated from commit f1589f7 before: 49 (in 49 documents)
re-dated from the real history: 49 (19 distinct commits, 2026-11-17T15:16:32Z to 2026-11-23T13:06:32Z)
made undated (plain string): 0
untouched: 9 dated entries written by `ackit status` during this build (they carry no f1589f7 note), and every plain entry
ackit validate docs --strict: 193 documents: 0 error(s), 0 warning(s)
```

Exemption: all 49 real dates are before `migrated.at` (2026-11-28T09:19:19Z), so each closed item (22 tasks, 2 features, 1 issue) is exempt through the dated rule: its last history entry is a mapping dated before the record. Had an entry become undated, the item would be exempt only through the other rule, a plain status string that history ends in, with a `migrated` record present; a mapping whose `at` is missing or unparsable, or a closed status that history does not end in, is not exempt (round 3, fix 4). REV-T-032 finding 5 asked for this: the dates are now commit dates of the moves, not the publish date.

## Note 2026-11-28: history tool follows renames only; the kit bundle re-dated again (a new note; the figures above are as written)

`tools/history-from-git.py` followed copies (`git log --follow` follows a copy of an identical file whatever the configuration, probed): a file copied from another was dated from the other's history. `commits_of` now reads `git log --follow --name-status -z` and stops at the commit where git reports the file as added or copied (`A`, `C`); renames (`R`) are followed. Test: `tests/test_history_from_git.py::test_a_copy_of_another_file_is_not_followed` (a repository with `diff.renames=copies`, an identical copy, then a rename of the copy). Every status of a document's history that the file showed is dated, one that git never showed stays plain.

The kit's bundle was re-dated again with the fixed tool against the read-only kit repository (39 commits; `git log`, `git show` and `rev-parse` only; nothing written there) by a one-off script under /tmp: for each document with a `history` (or `former_history`, the three epics through their old paths `work/epics/...`), each plain entry or entry noted "dated from commit" took the real `{status, at, by: process:git-history, note: dated from commit <sha>}` when the real history shows that status; a status repeated in a history is dated at its first showing only; entries written by `ackit status` in this build (a note without "dated from commit") were left alone.

```
re-dated (entries that carried "dated from commit" before): 49, of which 1 changed
newly dated earlier statuses (plain before): 27
left plain (the real history never showed the status): 117
untouched (written by `ackit status`, no "dated from commit" note): 12
made plain again: 0
documents changed: 25
entries now dated from a commit: 76 (20 distinct commits, 2026-11-17T17:06:01Z to 2026-11-23T13:06:32Z)
```

Correction: F-004 `feature.md` `draft` was 2026-11-17T15:16:32Z (commit f0b9aae, the history of another file); it is now 2026-11-23T08:00:24Z, commit 0bae8ec, the commit that added the file. The range in the note of 2026-11-28 above ("2026-11-17T15:16:32Z to 2026-11-23T13:06:32Z", 19 commits) was wrong at its start; the range is as in the table. Exemption: all 25 closed items (tasks, issues, features) are still exempt (every real date is before `migrated.at`). Full suite: 856 passed, 1 skipped in 323 s (before this round: 808 passed, 1 skipped; 47 new tests in `tests/test_review_fixes_round4.py`, 1 in `tests/test_history_from_git.py`). `ackit validate docs --strict`: 211 documents, 0 error(s), 0 warning(s); both examples strict: 16 and 25 documents, 0 errors; `ackit migrate --bundle docs --dry-run`: nothing to migrate.
