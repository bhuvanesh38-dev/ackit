---
type: review
title: 'Review of T-028: trees and the basic task fields'
item: T-028
role: reviewer
verdict: approve
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T13:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted change), 2026-11-28, against `02-design.md` D5 and D6 and the acceptance criteria of T-028. The reviewer re-ran the full suite (560 passed, 1 skipped; tests/test_trees_task_fields.py 35 passed) and `ackit validate docs --strict` (183 documents, 0 errors, 0 warnings) and probed trees, `tracker_refs`, `branch`, `new --by` and `task for-branch` on fresh bundles.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | minor | src/ackit/cli.py:`cmd_task_for_branch` | A task whose frontmatter does not parse is skipped silently (`not d.err`), so for-branch can answer "none" (exit 1) for a branch whose task is only broken; `--json` omits `branch` and `assignee`, which a pre-push check would want | Note the skip in the help or print a warning to stderr; add `branch` and `assignee` to the JSON |
| 2 | minor | src/ackit/cli.py:`cmd_new` | `--by` is silently ignored for types other than task and issue, and `--author` alone gives no assignee although both read `$ACKIT_AUTHOR`; as the criteria say, so consistent, but surprising | Mention in the help text |
| 3 | minor | src/ackit/validate.py:`trees` | `parent` is not trimmed (`" T-001 "` resolves through `Bundle.resolve`, so it passes) but a non-string is reported as "must be the id of a task" even for a task that has a valid-looking list; fine. A loop that does not pass through the item is reported on each member and on each tail (probed: T-040 hanging off a 2-cycle gets its own error naming the loop) | none |
| 4 | info | src/ackit/validate.py:`trees`, `trees_config` | Verified by probe: self-parent, 2-cycle, a loop not through the item, missing parent, other-type parent, bool or list parent, depth 6 and 7 over the default 5 (root is depth 1), `max_depth` 1 and 2; modules the same. `trees` that is not a mapping, has an unknown key, or `max_depth` of 0, true, 2.0, '3' is reported once at `ackit.yaml`; `{}`, a null `trees:` and a valid block are silent, and the default 5 stays in force after an error | none |
| 5 | info | src/ackit/validate.py:`tracker_refs` | Verified: a list of mappings with extra keys passes; a string, a mapping, `[None]`, a missing or non-string or blank `kind`/`key`, `[["a","b"]]` fire ACF034, on task and on issue; `[]` passes; `branch` of `""`, `5`, `['a']`, `' '` fires ACF029 | none |
| 6 | info | src/ackit/cli.py | `task for-branch`: exit 0 with matches (text and `--json`), exit 1 with none (`[]` with `--json`), exit 2 for a missing bundle; `new task --by` writes `assignee`, `$ACKIT_AUTHOR` is the fallback, `--set assignee=` overrides, feature and decision get none, neither set writes nothing (all probed) | none |

## Resolution

Acceptance criteria: ACF049 conditions (met, probed); `trees` configuration (met); a task without `feature` and the D6 fields accepted on the types D6 names (met: types.yaml task, issue, feature `optional`); ACF034 `tracker_refs` and ACF029 `branch` (met); `new --by` (met); `task for-branch` (met, with 1); SPEC rows (SPEC.md:279, 287, 292), `RULE_TEXT`, severity and CASES `c049` agree, extended ACF029 and ACF034 have tests in tests/test_trees_task_fields.py (met); suite and validate (met).

Builder decisions:

- Root counted as depth 1 - agree: it is stated in the SPEC row and the message, and `max_depth: 1` then means "no parents", which is the natural reading.
- `branch` shape under ACF029 - agree: it is a field shape, not a reference; the SPEC row and RULE_TEXT say so.
- `parent` not in `refs` (only ACF049) - agree: ACF018 would accept any type and a second code would report the same defect twice; the cost is that `ackit link` and reference listings do not see parents, which a later board task can add.
- Separate `new --by` besides `--author` - agree: `--author` selects an id range, `--by` names the assignee; both fall back to the same variable, which keeps one-person use simple.
- `test_okf_compat` drops `feature` as a required task field - agree: it follows D6 (`feature` optional); the test still pins `id` and `status`. It would be better to also assert that `feature` is in the task `optional` list so the contract keeps being pinned.

## Verdict

approve. Minor findings only.
