---
type: review
title: 'Review of T-025: status categories and projects'
item: T-025
role: reviewer
verdict: changes-requested
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T09:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted change), 2026-11-28, against `02-design.md` and the acceptance criteria of T-025. The reviewer re-ran the full suite (467 passed, 1 skipped) and `ackit validate docs --strict` (178 documents, 0 errors, 0 warnings), and ran adversarial probes through the test fixtures.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | major | src/ackit/statuses.py:55-57, src/ackit/validate.py:261 | A project `status_sets.work: {}` (a dict with no `values`/`initial`) is returned by `set_for` and `ackit validate` dies with `KeyError: 'values'`; the criteria and D1 promise no traceback on an unusable block. ACF046 would report it, but validation never gets that far. `project_problems` checks only that each set is a mapping | Make `set_for` ignore a project set that lacks `values`, `initial` and `transitions` (or have ACF047/ACF046 run first and skip typed checks), and add the case to the seven unusable blocks in tests/test_status_categories.py |
| 2 | minor | src/ackit/statuses.py:123-128 | A `projects` entry that is not a mapping is dropped by `projects()` but its key still counts as a known project, so a document naming it gets no second ACF047 | Acceptable (the block itself is reported); say so in a comment or exclude non-mapping keys |
| 3 | minor | src/ackit/statuses.py:`set_problems` | ACF046 only checks the `work` set; a custom type whose own status set is used as a work type is unchecked. Matches the criteria ("work set") but D1 says "a set used by a work type" | Note the narrowing in SPEC or extend later |
| 4 | minor | SPEC.md section 9 | The ACF046 and ACF047 rows sit before ACF045 in the table; the order is cosmetic | Reorder |
| 5 | minor | docs/work/tasks/T-025-*.md, docs/evidence/EV-T-025-*.md | The task is still `draft` while its evidence says pass and the other two tasks are in-review; evidence says 174 documents, the copy validates 178 | Move the task through its statuses; correct the count |
| 6 | info | src/ackit/bundle.py | `Bundle.status_set` removed; no caller remains in src/ or tests/ (grep clean). `set_for` is the only picker (validate.py:244, scaffold.py `check_move`) | none |

## Resolution

Acceptance criteria: core work set maps (met, types.yaml); project sets replace by name and one resolver (met, but see 1); ACF046 on unmapped status, unknown category, closed status without evidence (met, tests/test_status_categories.py, CASES c046); ACF047 on unknown project, registry fallback, non-string project, unusable blocks without a traceback (partly: 1 is a traceback path, and gate_problems output is ACF047 as designed); SPEC row, RULE_TEXT, DEFAULT_SEVERITY (error) and CASES agree (met; a passing test is test_status_categories.py:39, 44, 72); on-hold block carries the maps in SPEC, ADOPTION and the ACF045 test (met); suite and validate (met). Generic-kit rule: no company, host or person names in added text (grep clean). Design differences: none harmful beyond the above; the registry-id fallback is implemented in validate.py `status_config`.

## Verdict

changes-requested. One reachable traceback on a malformed project set; the rest is minor.
