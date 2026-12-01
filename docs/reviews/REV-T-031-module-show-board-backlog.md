---
type: review
title: 'Review of T-031: module show, board and backlog'
item: T-031
role: reviewer
verdict: approve
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T17:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted F-006 work), 2026-11-28, against `02-design.md` D9 and the acceptance criteria of T-031. Read `src/ackit/views.py` (322 lines) and its CLI wiring (`cli.py:174-212`, `636-671`), `tests/test_views.py` (41 tests), SPEC section 10 (lines 321-327), CHANGELOG line 33 and EV-T-031. Re-ran the full suite (791 passed, 1 skipped, 309 s), `ackit validate docs --strict` (195 documents, 0 errors) and both examples strict (25 and 16 documents, 0 errors). Probed the three commands on fresh bundles (about 40 probes): instant boundaries, an offset datetime in a history entry, `--since` with an offset, date-only and datetime `--until`, a future-dated move, an empty and an unreadable `at`, a module scalar instead of a list, an unknown status, loops (a three-module cycle and a self-parent), a 1300-deep chain, `--group-by` for every value and every filter.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | minor | src/ackit/views.py:84-92 (`subtree.walk`) | `walk` recurses once per level, so a chain of about 1300 sub-modules raises `RecursionError` (probed; a traceback, not exit 2). Loops are cut correctly. Not realistic for a hand-written tree, but `module show --with-sub`, `board --module --with-sub`, `backlog --with-sub` and the role prompt (`prompt.py:97`) all go through it, and ACF049 does not cap depth | Walk with an explicit stack, or say in the Limitations that depth is bounded by the interpreter |
| 2 | minor | src/ackit/views.py:126 (`module_show`) | Without `--with-sub`, a module whose `parent` is itself lists itself as its own child (probed `M-self`), while `--with-sub` correctly shows none. ACF049 reports the self-parent, so this only matters for a bundle that fails validation | Skip `c.id == mid` in `children()` |
| 3 | minor | src/ackit/views.py:183-194, 213-215 (`parse_day`, `_in`) | `--until` is inclusive for a date (`2026-11-21` ends at the next midnight) but exclusive for a datetime: a move at exactly `--until 2026-11-21T12:00:00Z` is left out (probed). SPEC line 326 says "a datetime is exact", which does not say which side. `--last` is inclusive at `now` (probed: a move at `now` is in, one second later is out) | Say "exclusive" in SPEC and the `--until` help, or make a datetime end inclusive too |
| 4 | minor | src/ackit/views.py:258-259, cli.py:668-669 | `--json` is stable for fixed input only when `--now` is given: with `--last` the fields `since`, `until` and `now` carry the wall clock to the second, so two runs a second apart differ. The ordering of groups and rows is deterministic (probed: stable sort, ties by id, undated last). The text header prints the same instants | Accept (a relative period must show its bounds); mention in SPEC that `--now` is a hidden test hook |
| 5 | minor | src/ackit/views.py:258 and cli.py:662 | A board with `--since` and no `--until` has an open end, so a move dated after `now` (a clock or typing error) is listed, and the header says "to now" (probed: `T-003` at 12:00:01 with `now` 12:00:00 is listed for `--since 2026-11-28`) | Cap the open end at `now`, or print "to the end" |
| 6 | minor | src/ackit/views.py:144 vs prompt.py (`module_context`) | The "`none known` is not a limitation" test is written in `views.py` (comparison to `knowledge.NONE_KNOWN`), while the prompt shows the same text as a limitation (`**Limitations:** none known`). The constant is owned by `knowledge`, the decision is not; two callers, two answers (the design asks for one owner) | Add `knowledge.has_limitations(doc)` and call it from both |
| 7 | minor | docs/work/tasks/T-031-module-show-board-backlog.md:5 | The task is still `draft` while EV-T-031 says `result: pass`; T-033 is `in-review`. REV-round2 finding 4 raised the same for T-025, T-027, T-028 | Move the status (ready, in-progress, in-review) with `ackit status` |
| 8 | info | src/ackit/views.py:215-224 (`_could_be_in`) | Undated counting verified: an undated move before a dated one earlier than the period is not counted; one after a dated entry later than the period end is not counted; with no dated neighbour it is counted; an item already listed is not also counted; `undated_ids` is sorted and `undated` counts items, not moves | none |
| 9 | info | src/ackit/views.py:183-210 | Period edges verified: `--since D` is midnight UTC inclusive, a date `--until` is inclusive of the whole day, `--last week` is `now - 7 d` to `now` inclusive, `--last month` is 30 days; an offset `--since` and an offset history `at` are compared as instants; `2026-1-5`, `2026-11-21T`, `--until` alone, `--last` with `--since`, an end before the start, `--with-sub` alone, an unknown module and a bad `--mode` or `--group-by` all exit 2 | none |
| 10 | info | src/ackit/views.py:44-47, 56-62 | Category always comes from `statuses.set_for` and `category_of` (no status name is compared anywhere in `views.py`); `touched` counts a status the set does not know (category `None`), `done` and `started` do not; the project fall-back needs all the item's modules to agree on one project (probed: two projects give `None`) | none |
| 11 | info | src/ackit/views.py:124-150 | Module show verified: a loop of three modules lists each once; a missing part is simply not listed; `with_sub` takes parts, links, unknowns and limitations of the subtree; a module named by a task as a string (`modules: M-c`) is linked; `none known` is not listed; the commands write nothing (probed by byte-compare of the bundle) | none |

## Resolution

Acceptance criteria:

- Modes read the category through `statuses` (met: views.py:44-47, 241-245).
- Periods and the six usage errors (met; see 3 and 9).
- Undated moves counted apart and not listed (met: views.py:215-224, 246-248).
- Each filter, `--project` fall-back and each `--group-by`, fixed order (met; groups sort by category then name, `(none)` last; see 4 for the JSON clock fields).
- Backlog open and in-progress only, exactly one of `--module` and `--person` (met: views.py:284-300).
- Module show parent, sub-modules, parts, linked documents by type, unknowns, limitations, subtree; a loop does not hang (met; see 1 for depth, 2 for a self-parent).
- Writes nothing; SPEC subsection (SPEC.md:321-327), CHANGELOG (line 33); suite and strict validate (met). The task has not been moved off `draft` (finding 7).

SPEC, CHANGELOG and the CLI help agree on the flags and the modes. The rule logic is not duplicated apart from finding 6: the category is `statuses`, the unknown and limitation text is `knowledge`, the tree is read once (`children`, `subtree`) and reused by the prompt. EV-T-031 is truthful (41 tests, 791 passed, the `M-nosuch` exit 2); its document count (193) is two behind the current bundle (195).

No company, product, host or person names in the added text of `views.py`, the CLI, SPEC, CHANGELOG or the evidence.

## Verdict

approve. Minor findings only; 3 and 5 are the two a user can notice.
