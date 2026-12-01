---
type: task
id: T-028
title: Trees and the basic task fields
status: done
feature: F-006
points: 3
history:
- draft
- status: ready
  at: '2026-12-01T07:10:31Z'
  by: agent/claude
  note: T-028 ready (built and reviewed; owner signed off 2026-12-01)
- status: in-progress
  at: '2026-12-01T07:10:31Z'
  by: agent/claude
  note: T-028 in-progress (built and reviewed; owner signed off 2026-12-01)
- status: in-review
  at: '2026-12-01T07:10:31Z'
  by: agent/claude
  note: T-028 in-review (built and reviewed; owner signed off 2026-12-01)
- status: done
  at: '2026-12-01T07:10:32Z'
  by: agent/claude
  note: T-028 done (built and reviewed; owner signed off 2026-12-01)
generated:
  by: ackit/1.4.0
  at: '2026-11-27T18:16:59Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:06:03Z'
signoff:
  by: human:kit-owner
  at: '2026-12-01T07:06:03Z'
---

## Goal

Design D5 and D6 (ADR-0026, ADR-0027): trees on tasks and modules (rule ACF049, `trees: {max_depth: 5}`); `feature` optional on a task; the optional fields `parent`, `assignee`, `project`, `branch`, `tracker_refs`, `evidence_waiver` on task, issue and feature as D6 lists them; `tracker_refs` checked by ACF034; `ackit new task|issue` writes `assignee` from `--by` or `$ACKIT_AUTHOR`; `ackit task for-branch`. Only the key `evidence_waiver` is allowed here; its shape is checked in a later task. Modules touched: `src/ackit/data/types.yaml`, `src/ackit/validate.py` (`trees_config`, `trees`, `tracker_refs`, `branch`), `src/ackit/cli.py` (`new --by`, `task for-branch`), SPEC sections 4, 5, 9, `docs/DOC-TYPES.md`, `docs/CHANGELOG.md`, `tests/test_trees_task_fields.py`, `tests/test_validate.py`.

## Acceptance criteria

- ACF049 fires on a `parent` that is not a string id, does not resolve, is of another type, loops (including a self-parent and a loop that does not pass through the item), or makes the tree deeper than `trees.max_depth`; a valid chain passes, for tasks and for modules
- `trees` configuration that is not a mapping, has an unknown key or a `max_depth` that is not a positive integer is reported once at `ackit.yaml` with no traceback; a valid block, and no block (default 5), are silent
- A task without `feature` validates; `assignee`, `project`, `branch`, `tracker_refs`, `evidence_waiver` are accepted on the types D6 names
- ACF034 fires on `tracker_refs` that is not a list of `{kind, key}` mappings with non-empty string `kind` and `key` (other keys kept), on task, issue and feature; a `branch` that is not a non-empty string fires ACF029
- `ackit new task|issue` writes `assignee` from `--by`, else `$ACKIT_AUTHOR`, and nothing when neither is set; other types get none
- `ackit task for-branch <branch> [--bundle B] [--json]` prints the matching tasks and exits 0, exits 1 with none
- SPEC section 9 row, `RULE_TEXT`, severity and the `CASES` test agree; the full suite and `ackit validate docs --strict` pass

## Review fixes

After the second independent review: `ackit task for-branch` reports an unreadable task file on stderr instead of skipping it silently, and `--json` rows carry `branch` and `assignee`; `tests/test_okf_compat.py` asserts that `feature` is an optional field of `task`. Tests: `tests/test_review_fixes_round2.py`, `tests/test_okf_compat.py`.

## Known

- ACF049 and the `trees` configuration check are `trees` and `trees_config` in `src/ackit/validate.py`: EV-T-028-trees-and-task-fields
- `ackit task for-branch` reads task documents only: `src/ackit/cli.py`

## Unknown

none

## Limitations

`evidence_waiver` is shaped by ACF054 (T-030); this task only accepts the key.
