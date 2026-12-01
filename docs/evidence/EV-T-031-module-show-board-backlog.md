---
type: test-evidence
title: 'Evidence for T-031: module show, board and backlog'
item: T-031
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-11-28T16:00:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_views.py
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
.venv/bin/ackit board --bundle docs --last month --mode touched --group-by category
.venv/bin/ackit backlog --bundle docs --person agent/claude
.venv/bin/ackit module show M-nosuch --bundle docs
```

## Results

```
tests/test_views.py: 41 passed
full suite: 791 passed, 1 skipped (baseline at the start of this batch: 688 passed, 1 skipped)
ackit validate docs --strict: 193 documents: 0 error(s), 0 warning(s)
ackit module show M-nosuch --bundle docs: "error: no module 'M-nosuch' in the bundle", exit 2
```

## Coverage

Covered, with a bundle of fixed dated histories (now fixed at 2026-11-28T12:00Z): done, started and touched modes; `--last week`, `--last month`, `--since` and `--until` (inclusive day) and the instant boundaries; undated moves counted apart and not listed, including the case where an undated entry lies before a dated entry that is earlier than the period (not counted); each filter (`--assignee`, `--module`, `--module --with-sub`, `--project`, the project taken from the item's modules, an own `project` winning); each `--group-by` value, the status group order (category, then name) and an item with two modules under both; row order (latest move first, then id); the usage errors (both period forms, `--until` alone, an end before the start, a bad date, unknown module, `--with-sub` alone, bad mode or grouping) and the CLI exit codes 0 and 2 with `--json`; backlog by person and by module with and without `--with-sub`, the last `note` or `-`, `undated`, closed items left out; module show with a parent, children, parts, linked documents by type and category, the subtree with depths, the open unknowns with their blocking mark, the limitations (`none known` left out), text and JSON output, a parent loop that does not hang; a run of the three commands that leaves every file byte-identical. Not covered: a board over features; a bundle with a custom status set whose categories differ (the category lookup is the one covered by `tests/test_status_categories.py`).

## Note 2026-11-28: fourth review round (a new note; the figures above are as written)

`views.subtree` is iterative (a 3000-deep chain returns 2999 sub-modules, tested) and takes `max_depth`; a self-parent module has no child; `--until` is inclusive for a date and a datetime (a move at exactly the instant is in); `--since` without `--until` ends at now, so a move dated in the future is not listed; `--last` ends at now, inclusive; `knowledge.has_limitations` is the one test for `none known`, called by `module show` and the role prompt. Tests: `tests/test_review_fixes_round4.py`. Full suite: 856 passed, 1 skipped in 323 s (before this round: 808 passed, 1 skipped; 47 new tests in `tests/test_review_fixes_round4.py`, 1 in `tests/test_history_from_git.py`). `ackit validate docs --strict`: 211 documents, 0 error(s), 0 warning(s); both examples strict: 16 and 25 documents, 0 errors; `ackit migrate --bundle docs --dry-run`: nothing to migrate.
