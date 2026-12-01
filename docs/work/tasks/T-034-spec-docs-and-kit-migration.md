---
type: task
id: T-034
title: SPEC and docs for 2.0, decision records, migrate the kit bundle
status: done
feature: F-006
points: 3
history:
- draft
- status: ready
  at: '2026-12-01T07:10:36Z'
  by: agent/claude
  note: T-034 ready (built and reviewed; owner signed off 2026-12-01)
- status: in-progress
  at: '2026-12-01T07:10:37Z'
  by: agent/claude
  note: T-034 in-progress (built and reviewed; owner signed off 2026-12-01)
- status: in-review
  at: '2026-12-01T07:10:37Z'
  by: agent/claude
  note: T-034 in-review (built and reviewed; owner signed off 2026-12-01)
- status: done
  at: '2026-12-01T07:10:37Z'
  by: agent/claude
  note: T-034 done (built and reviewed; owner signed off 2026-12-01)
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

Close F-006: write the twelve decision records (ADR-0022 to ADR-0033, one for each of D1 to D12 of the design, status `proposed`), make `SPEC.md` one coherent ACF 2.0 document with section 9 complete and in code order, bring the user documents to 2.0 (README, ADOPTION, CHANGELOG, architecture, product, the integration guide, INTEROP, DOC-TYPES), fix the findings of the T-032 review (ACF014 version form, CRLF, a comment on a replaced `epic:` line, leftovers after the first run, non-ASCII names in the history tool, the stale guide comment on three converted epics), and record the build in the kit's own bundle. Modules touched: none are declared in this bundle; the code touched is `src/ackit/migrate.py`, `src/ackit/validate.py`, `src/ackit/cli.py`, `tools/history-from-git.py`, with tests `tests/test_migrate.py`, `tests/test_history_from_git.py`, `tests/test_spec_agree.py`, `tests/test_adoption_examples.py`, `tests/test_okf_compat.py`.

## Acceptance criteria

- ADR-0022 to ADR-0033 exist in the order of D1 to D12, each with Context, at least two Options, Decision, Why citing the evidence, and Consequences that name the breaks; every one has status `proposed` and none carries a `verified` entry
- `SPEC.md` is titled ACF 2.0; sections 3, 4, 5, 6, 9, 10 and 13 describe what is built; section 9 lists ACF001 to ACF055 once each, in order, with the default severity of the code; `tests/test_spec_agree.py` passes
- ACF014 accepts `2`, `2.0`, `"2.0"` and a higher `MAJOR.MINOR`, and reports `1.4.0`, `v1.4`, `abc`, `2.0.1` and an integer below 2 as errors with a message
- `ackit migrate` keeps CRLF line endings, keeps a comment on a replaced `epic:` line, drops the kit's own epic guide comment from converted epics, and on a bundle already at 2.0 lists what is still open and exits 1; the three converted epic references of the kit bundle match what the tool now produces
- `tools/history-from-git.py` dates a file whose name has non-ASCII characters
- README, `docs/ADOPTION.md` (moving to 2.0, projects and the status gate, the branch-to-task pre-push check, boards), `docs/CHANGELOG.md` (breaking, added, fixed), `docs/architecture.md`, `docs/product.md`, the integration guide (now ADOPTION section 11), `docs/INTEROP.md` and `docs/DOC-TYPES.md` agree with the code; the examples of ADOPTION run (`tests/test_adoption_examples.py`)
- The kit bundle records the build in `docs/work/features/F-006-modules-tasks-and-boards/06-journal.md` and `docs/sessions/ackit-dev/build.md`; `ackit validate docs --strict` and both examples report 0 errors and 0 warnings; the full suite passes

## Review fixes (round 5)

After REV-F-006 (2026-11-28): SPEC sections 5, 6 and 10, ADR-0022, 02-design D1 and open question 7, the CHANGELOG and the README examples (`new module`, `new test-evidence ... --set item=T-001 --set result=pass`) describe the new gate rules; ADR-0023, 0024, 0027, 0031 and 0032 say "an orchestrator that consumes the kit" (REV-F-006 findings 1, 3, 6).

## Known

- The decisions to record are D1 to D12 in [the design](/work/features/F-006-modules-tasks-and-boards/02-design.md)
- The review findings to fix are findings 1, 2, 3, 4, 6 and 8 of REV-T-032
- The rule codes in the code, `SPEC.md` and the tests are compared by `tests/test_spec_agree.py`
- The tool allocated the ids ADR-0022 to ADR-0033 in order, as in `docs/decisions/ADR-0033-role-prompts-drive-the-work.md`
- The build and its checks are recorded in EV-T-034-spec-docs-and-kit-migration

## Unknown

- Whether the owner accepts, changes or rejects ADR-0022 to ADR-0033, find: the owner reads them and runs `ackit verify --status accepted` for each, blocking: no
- Whether the importer should carry the root index `migrated` record through an OKF import, find: the owner decides after reading `docs/INTEROP.md`; today it is a documented limit, blocking: no
- Whether finding 5 of REV-T-032 (the dates the history tool wrote on a one-commit clone are publish dates, not close dates) should lead to dropping those 49 entries, find: the owner decides; this task leaves them as they are, blocking: no

## Limitations

The user documents describe the code at this change. The reviews REV-T-031 and REV-T-033 (approve, minor findings) and REV-round3-fixes (changes-requested) arrived while this task was built; their code findings (`views.py`, `prompt.py`, `knowledge.py`, `exempt.py`, `tools/history-from-git.py` following copies) are not fixed here and a later round updates the text then. The start and hand-off gates test status names, not categories, and SPEC section 6 says so. ADR-0022 to ADR-0033 stay `proposed`: an agent never accepts a record. The converted epic E-003 keeps its unfilled template body, because it is history. The kit's own bundle declares no module documents, so ACF055 is not exercised by this bundle's own tasks.
