---
type: review
title: 'Review of T-030: evidence or a waiver at close, and knowledge capture'
item: T-030
role: reviewer
verdict: approve
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T14:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted change), 2026-11-28, against `02-design.md` D8 and D11 and the acceptance criteria of T-030. Same run as REV-T-029 (669 passed, 1 skipped, 1 failed, the failure being the kit's own 1.4 bundle). Probed ACF054, ACF055, the waiver shapes, ACF012 and `index --write` on fresh bundles through the validator and the CLI.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | minor | src/ackit/validate.py:557 and :738 | On an issue with no evidence both ACF012 (twice: test-evidence and review) and ACF054 fire for the same missing evidence (probed: `['ACF012', 'ACF012', 'ACF054']`). A task fires only ACF054. An issue closed before the migration is exempt from ACF054 but still fires ACF012 (no exemption there) | Let ACF012 skip test-evidence for work-set types and leave it to ACF054, or document the double report |
| 2 | minor | src/ackit/validate.py:557 (`waiver_ok` in ACF012), src/ackit/data/types.yaml feature `optional` | ACF012 accepts a well-formed `evidence_waiver` for any type with `done_requires: test-evidence`, so also a feature, but `evidence_waiver` is optional only on task and issue (SPEC.md:93 says "task, issue"). CHANGELOG says "task, issue and feature". A feature waiver is therefore honoured but not declared. Also an issue still needs its review record when waived (probed: only the review ACF012 remains), which is right | Decide: add feature to `optional` and SPEC, or limit the ACF012 waiver to issues; fix the CHANGELOG line |
| 3 | minor | src/ackit/validate.py:132 (`waiver_ok`) | `by` is checked as `human:\S+` (case-sensitive, no space), `at` by shape only, so a waiver dated in the future or before the item existed passes; stated in the Limitations of T-030. A waiver on a draft test-evidence record is not at issue; a `test-evidence` of status `draft` with `result: pass` satisfies ACF054 (probed) | none needed; note in SPEC that status of the evidence record is not read |
| 4 | minor | src/ackit/validate.py:746-756 | ACF055: a task naming a module by its slug (`m1`) that does not resolve is silent here and reported by ACF018, as the Limitations say. A string `modules: M-m1` works. The `Task` label is matched as a whole id (`T-0011` and `t-001` do not match `T-001`; `T-002, T-001` matches). ACF055 is checked also when the task is waived under ACF054 | none |
| 5 | info | src/ackit/validate.py:728-744 | ACF054 verified: no evidence, `fail` and `partial`, evidence for another item and for `T-0011` fire; `item` as a list, a pass, a `human:` waiver (date or datetime) pass; agent actor, `human:` bare, blank reason, bad or missing `at`, an integer `at`, a string and a list fire with the waiver-shape message; `cancelled` and open or in-review items are not checked | none |
| 6 | info | src/ackit/changes.py, validate.py:746 | ACF055 verified for both module forms: a folder module with its `changes` part (level-2 entries), a one-file module with `## Changes` (level 3), two modules (the second missing is reported alone), a non-empty `## Knowledge capture` passes and a comment-only one does not, an entry written in the task itself does not count | none |
| 7 | info | src/ackit/scaffold.py (`build_index`) | `ackit index --write` keeps `migrated` (flow or block form; date-only `at` is kept as a date; idempotent on the second run; a non-mapping value is dropped, so a malformed record cannot survive a rewrite). Unasked by the criteria text of T-029 but listed in T-030; correct | none |

## Resolution

Acceptance criteria:

- ACF054 on closed items whose `evidence` is `required`; fail and partial do not count; `item` may be a list; `cancelled` and open items not checked (met; validate.py:728-744).
- Waiver shape (met; probed, see 5).
- ACF055 per named module, whole-id match, both module forms, non-empty Knowledge capture (met; see 6).
- Exemption by closing history entry or undated close with a usable record, one helper for ACF005, ACF050..ACF055 and the gates (met; see REV-T-029 finding 6 and 7 for the edges).
- `ackit index --write` keeps the record (met; finding 7).
- SPEC rows ACF054 and ACF055 (SPEC.md:290-291), `RULE_TEXT`, severities, `CASES`, DOC-TYPES (met).
- Suite and strict validate: the failures are listed as the owner's and clear as REV-T-029 shows (15 ACF005 on the five draft tasks remain until `ackit migrate` adds headings). EV-T-030 is `result: partial`, which is honest: the suite is red on one test.

The unasked change "ACF012 accepts a waiver for an issue" is sound for an issue (the criterion that the issue's test-evidence need can be replaced by a person's reason is D8), but see 1 and 2.

## Verdict

approve. Minor findings only.
