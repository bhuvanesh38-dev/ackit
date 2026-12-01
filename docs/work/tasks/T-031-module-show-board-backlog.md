---
type: task
id: T-031
title: Module show, board and backlogs
status: done
feature: F-006
points: 3
history:
- draft
- status: ready
  at: '2026-12-01T07:10:33Z'
  by: agent/claude
  note: T-031 ready (built and reviewed; owner signed off 2026-12-01)
- status: in-progress
  at: '2026-12-01T07:10:34Z'
  by: agent/claude
  note: T-031 in-progress (built and reviewed; owner signed off 2026-12-01)
- status: in-review
  at: '2026-12-01T07:10:34Z'
  by: agent/claude
  note: T-031 in-review (built and reviewed; owner signed off 2026-12-01)
- status: done
  at: '2026-12-01T07:10:35Z'
  by: agent/claude
  note: T-031 done (built and reviewed; owner signed off 2026-12-01)
generated:
  by: ackit/1.4.0
  at: '2026-11-27T18:17:00Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:06:03Z'
signoff:
  by: human:kit-owner
  at: '2026-12-01T07:06:03Z'
---

## Goal

Design D9 (ADR-0030): three read-only commands that compute a view from the bundle and keep no state. `ackit module show <M-id> [--with-sub] [--json]` shows a module with its parent, sub-modules, parts, the documents that name it by type (tasks and issues by status category), its open unknowns and its limitations. `ackit board` lists the tasks and issues that moved in a period (`--mode done|started|touched`, `--last week|month` or `--since/--until`, filters `--assignee`, `--module [--with-sub]`, `--project`, `--group-by status|category|assignee|module|project`, `--json`) and counts the moves that carry no date apart. `ackit backlog (--module M [--with-sub] | --person P)` lists the open and in-progress tasks and issues with the date of the last move, the title, the status and the `note` of the last move. Modules touched: new `src/ackit/views.py`, `src/ackit/cli.py` (three commands, a hidden `--now`), SPEC section 10 (new subsection), `docs/CHANGELOG.md`, `tests/test_views.py`.

## Acceptance criteria

- `board --mode done` lists an item that entered a `closed` category status in the period, `started` one that entered an `in-progress` category status, `touched` one with any dated move; the category is read from the item's status set through `statuses`, never from a status name
- `--last week` is the 7 days ending now and `--last month` the 30 days; `--since D` starts at the beginning of that day and `--until D` ends with that whole day; `--last` with `--since/--until`, `--until` alone, an end before the start, a bad date, an unknown module and `--with-sub` without `--module` exit 2
- A move with no date is not placed in a period: `undated: N` counts the items that have such a qualifying move which could fall inside the period, and they are not listed
- Each filter (`--assignee`, `--module`, `--module --with-sub`, `--project` with the fall-back to the project of the item's modules) and each `--group-by` value works; groups and rows are in a fixed order, so two runs print the same text
- `backlog` lists only open and in-progress items, each with the date of its last move (`undated` when none), id, title, status and the last `note` or `-`; exactly one of `--module` and `--person` is required
- `module show` lists the parent, the sub-modules (the whole subtree with `--with-sub`), the parts, the linked documents by type, the open unknowns and the limitations; with `--with-sub` the parts, links, unknowns and limitations of every sub-module are included; a parent loop does not hang
- The commands write nothing; the SPEC subsection and the CHANGELOG describe them; the full suite and `ackit validate docs --strict` pass

## Review fixes (round 4)

Fourth review (REV-T-031 findings 1 to 6): `views.subtree` walks with an explicit stack (a 3000-deep chain works) and takes an optional `max_depth`; a module whose `parent` is itself is not its own child; `--until` is inclusive for a date (the whole day) and for a datetime (a move at exactly that instant is in), and `--last` ends at now, inclusive; `--since` without `--until` ends at now, so a move dated in the future is not listed; the board header shows instants to the second; `none known` under `Limitations` is hidden by one helper, `knowledge.has_limitations`, which `module show` and the role prompt both call. Not changed: `--json` carries the wall clock for a relative period (`--now` stays a hidden test hook, SPEC says so). Tests: `tests/test_review_fixes_round4.py`.

## Known

- D9 defines the three commands, the modes and the `undated: N` footer: `docs/work/features/F-006-modules-tasks-and-boards/02-design.md`
- The category of a status comes from the status set that governs the document: `statuses.set_for`, `statuses.category_of` in `src/ackit/statuses.py`
- The Unknown, Limitations and Known text of a module is read by the one parser: `src/ackit/knowledge.py`
- A `history` entry is a plain status string or a mapping with `status`, optional `at`, `by` and `note`: `src/ackit/scaffold.py` (`history_entry`), I-004 and T-024
- The views, their fixed dated histories and each filter are tested: `tests/test_views.py`, EV-T-031-module-show-board-backlog

## Unknown

- Whether a board should list features as well as tasks and issues, find: ask the owner at the review of T-031, blocking: no
- Whether `backlog` should order by priority once the kit has a priority field, find: owner decision when a priority field is proposed, blocking: no

## Limitations

A board and a backlog list tasks and issues only, not features. A period has no time zone: dates and `Z` datetimes are UTC. `undated: N` counts items, not moves. History is read as written; an entry whose `at` cannot be read counts as undated. A project is one id per item (its own `project`, else the single project its modules agree on).
