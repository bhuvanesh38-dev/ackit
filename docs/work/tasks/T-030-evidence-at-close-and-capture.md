---
type: task
id: T-030
title: Evidence or a person's reason at close, and knowledge capture
status: done
feature: F-006
points: 2
history:
- draft
- status: ready
  at: '2026-11-28T09:01:09Z'
  by: agent/claude
  note: 'T-030 work: ready'
- status: in-progress
  at: '2026-11-28T09:01:10Z'
  by: agent/claude
  note: 'T-030 work: in-progress'
- status: in-review
  at: '2026-11-28T09:07:23Z'
  by: agent/claude
  note: implementation and tests done; strict check red only on the 1.4 bundle (EV-T-030)
- status: done
  at: '2026-12-01T07:10:39Z'
  by: agent/claude
  note: T-030 done (built and reviewed; owner signed off 2026-12-01)
generated:
  by: ackit/1.4.0
  at: '2026-11-27T18:16:59Z'
---

## Goal

Design D8 (ADR-0029): a task or issue that is closed has either passing test evidence for it or a person's reason, and a closed task that names modules leaves its knowledge in the modules. ACF054 (a `test-evidence` with `result: pass` and the item, or `evidence_waiver {reason, by: human:<id>, at}`; an agent `by` fires it) and ACF055 (per named module a changes entry whose Task label names the task, or a non-empty `## Knowledge capture` section). Items closed before the bundle's migration are exempt (`migrated: {from, at}` in the root `index.md`; `exempt.is_exempt`). ACF012 on an issue also accepts a well-formed waiver. Modules touched: `src/ackit/validate.py` (`close_rules`, `knowledge_capture`, `waiver_ok`), new `src/ackit/changes.py` (the one splitter of changes entries, shared with ACF048), `src/ackit/exempt.py`, SPEC sections 4, 5, 9, `docs/DOC-TYPES.md`, CHANGELOG, `tests/test_knowledge_close.py`, `tests/test_validate.py`.

## Acceptance criteria

- ACF054 fires on a task or issue in a closed status whose `evidence` entry is `required` and that has no `test-evidence` with `result: pass` naming it (fail and partial do not count; `item` may be a list) and no well-formed waiver; `cancelled` (evidence none) and open items are not checked
- A waiver is well formed with a non-empty `reason`, a `human:<id>` `by` and a date or datetime `at`; an agent `by`, a blank reason, a bad `at`, a missing key or a non-mapping fires ACF054
- ACF055 fires on a closed task that names a module when neither the module's `changes` part nor its `## Changes` section has an entry whose `Task` label names the task (whole id: T-0011 is not T-001) and the task has no non-empty `## Knowledge capture`; each named module is checked
- An item is exempt when its current status is closed and its closing history entry is dated before `migrated.at`, or the move is undated and a usable `migrated` record exists; with no usable record nothing is exempt; one helper decides for ACF005 (the three sections), ACF050 to ACF055 and the gates
- `ackit index --write` keeps the `migrated` record
- SPEC section 9 rows, `RULE_TEXT`, severities and the `CASES` test agree; `docs/DOC-TYPES.md` is regenerated; the full suite passes; `ackit validate docs --strict` passes or its failures are listed as needing the owner


## Review fixes

Third review (REV-T-029 finding 6, REV-T-030 findings 1 and 2): the exemption (`exempt.is_exempt`) needs a usable `migrated` record and a last `history` entry that is the move into the current closed status, either a mapping dated before `migrated.at` or a plain string; a mapping with a missing or unparsable `at`, and a closed status history does not end in, are not exempt. A task or issue with no evidence is reported once, as ACF054 (ACF012 no longer repeats it for those two types; a feature still gets ACF012). `evidence_waiver` is declared optional on `feature` (types.yaml, SPEC), since ACF012 honours it there. Tests: `tests/test_review_fixes_round3.py`, `tests/test_knowledge_close.py`.

## Known

- The exemption helper is `src/ackit/exempt.py`; the rules are `close_rules` and `knowledge_capture` in `src/ackit/validate.py`
- The design text is D8 and D11: `docs/work/features/F-006-modules-tasks-and-boards/02-design.md`
- Tests and the real run are recorded in EV-T-030-evidence-at-close-and-capture

## Unknown

- What `ackit migrate` writes for `migrated.from` and `migrated.at`, find: T-032 and the D11 text, blocking: no

## Limitations

The waiver `at` is checked as a date or datetime, not against the close date. A task that names a module that does not resolve is left to ACF018. The exemption reads only the last `history` entry, so an item closed, reopened and closed again is judged by its last close. A plain-string close is exempt unless a `history` entry is dated at or after `migrated.at`; a hand edit that writes a plain string after the migration, on an item with no dated entry after it, is still exempt (the core cannot tell it from a close the migration saw).
