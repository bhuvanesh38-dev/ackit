---
type: test-evidence
title: 'Evidence for T-034: SPEC, docs, decision records and the T-032 review fixes'
item: T-034
result: pass
status: final
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T18:00:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_migrate.py tests/test_history_from_git.py tests/test_spec_agree.py tests/test_adoption_examples.py tests/test_okf_compat.py
.venv/bin/ackit new decision "<title>" --bundle docs --no-guide      # eleven times; ADR-0022 was the first
cd tests && ../.venv/bin/python -c "import test_spec_agree as t; print(t.report())"   # rule-code agreement, printed below
.venv/bin/ackit types --markdown                                     # DOC-TYPES.md, with the file's frontmatter kept
.venv/bin/ackit migrate --bundle docs                                # and examples/small/context, examples/large/context
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
.venv/bin/ackit validate examples/small/context --strict
.venv/bin/ackit validate examples/large/context --strict
.venv/bin/python -m pytest -q
```

## Results

ADR ids: the tool allocated ADR-0022 to ADR-0033 in order, so the design's references (ADR-0022 to ADR-0033 for D1 to D12) hold and no numbering was changed. All twelve have `status: proposed`, no `verified` entry, and sections Context, Options (two or three), Decision, Why and Consequences.

Rule-code agreement (code `RULE_TEXT`, code `DEFAULT_SEVERITY`, `tests/test_validate.py` CASES, SPEC section 9 rows), from `tests/test_spec_agree.py`:

```
rule codes in code (RULE_TEXT): 55 ACF001 .. ACF055
DEFAULT_SEVERITY: 55  tests CASES: 55  SPEC section 9 rows: 55
code == severity == tests == spec: True
SPEC rows in code order: True  duplicates: []  severity differs: []
missing in SPEC: []  missing in tests: []  extra in SPEC: []
```

Before this task the SPEC rows ACF046 to ACF055 stood between ACF042 and ACF022 (out of order); they were sorted into code order, the test failed before the sort and passes after. The ACF014 row and `RULE_TEXT` now say `MAJOR.MINOR`; the ACF012 row no longer mentions children.

T-032 review fixes, each with a test (`tests/test_migrate.py`, `tests/test_history_from_git.py`):

- Finding 1, ACF014: `"2.0"`, `2.0`, `2`, `"2"`, `"2.3"`, `"10.0"` pass; `"1.4.0"`, integer `1`, `abc`, `"v1.4"`, `"2.0.1"` are one ACF014 error each (a malformed value gets a "not of the form MAJOR.MINOR" message, a lower one the `ackit migrate` message). `ackit migrate` on `"2.0.1"` does not migrate again (it would have reset `migrated`); it lists the value for a person. `"1.4.0"` is migrated.
- Finding 2, CRLF: a bundle with CRLF files comes out with CRLF files; an LF file stays LF; a file with mixed endings is edited as LF when it is changed and left byte for byte when it is not.
- Finding 3: `epic: E-001   # the first one` becomes `tracker_refs:  # the first one` with the list below it.
- Finding 4: after a first run that left `epic: E-404` and a `depends_on: [E-002]`, a second run exits 1, prints "still need a person" with both files, and writes nothing (snapshot compared); `--json` carries both; fixed by hand, the next run exits 0. A clean 2.0 bundle lists nothing.
- Finding 6: a file named `T-001-café ü.md` is dated by `tools/history-from-git.py` (git `-z` output).
- Finding 8: `migrate` now drops the kit's own `<!-- ACF epic: ... -->` guide from a converted epic and keeps any other comment; the same function was applied to `docs/reference/epics/E-002-shared-store-support.md` and `E-003-kit-as-support-knowledge-base.md` (E-001 had none). E-003 keeps its unfilled template body (history).
- Not fixed, left for the owner: finding 5 (the dates on a one-commit clone) and finding 7 (own epic type).

ADOPTION examples run as written (`tests/test_adoption_examples.py`): the `branch-has-task` check passes on a branch a task names and exits 1 on a branch with none; the `projects` block marks a task whose `project` is unknown as ACF047 and none other. The OKF adapter carries the 2.0 fields, a list `path`, mapping history entries and `module-part` unchanged (`tests/test_okf_compat.py`); it does not carry the root `migrated` record (docs/INTEROP.md says so).

Facts found while writing the docs and reconciled in SPEC, ADR-0022 and the T-034 Limitations: the start and hand-off gates test the status names `ready`, `in-progress`, `in-review` and `done`, not the category (`src/ackit/gates.py`); a module-part needs a folder module (ACF016); `ackit new module` writes an empty `id` unless `--set id=M-<slug>` is given; the `updates` text of `module` in `types.yaml` was cut at its first comma in DOC-TYPES (quoted now). The same cut is still in the owner text of `entry`, `architecture`, `feature` and `feature-stage` in `types.yaml` (not changed here).

Runs of the full suite:

- First run, while the docs were still being written: 1 failed, 804 passed, 1 skipped in 310 s. The failure was `tests/test_examples.py::test_shipped_bundles_validate_strict[docs]`: three review records (REV-T-031, REV-T-033, REV-round3-fixes) had been added to `docs/reviews/` by other sessions during the run and were not yet in `index.md` (ACF024 warning, strict).
- Final run: 808 passed, 1 skipped in 311 s (the baseline was 791 passed, 1 skipped; 17 tests are new). The leakage test and `tests/test_examples.py` are in it.

`ackit validate docs --strict`: 211 documents: 0 error(s), 0 warning(s) (after the last `ackit index --bundle docs --write`). Examples strict: small: 16 documents: 0 error(s), 0 warning(s); large: 25 documents: 0 error(s), 0 warning(s). `ackit migrate` on `docs` and both examples: exit 0, "already at ACF 2.0", file hashes unchanged.

## Coverage

SPEC (sections 3, 4, 5, 6, 9, 10, 13), README, ADOPTION, CHANGELOG, architecture, product, the integration guide (now ADOPTION section 11), INTEROP and DOC-TYPES were read against the code. The leakage test (`tests/test_examples.py::test_core_has_no_adopter_specifics`) is part of the full run. Names: the additions say "an orchestrator" and "a consumer" and name no product. Not covered: the ADR content is not machine-checked beyond ACF005 and the Options rule; whether the owner accepts them is the owner's decision.

## Note 2026-11-28: fourth review round (a new note; the figures above are as written)

Fixes of the round (each has a test in `tests/test_review_fixes_round4.py` unless said): the OKF import keeps the root `migrated` record (INTEROP says so now); the owner text of `entry`, `architecture`, `feature` and `feature-stage` in `types.yaml` is quoted, so DOC-TYPES shows `updates` and `writes` whole (a flow mapping cut it at the first comma; the extra keys it left are gone; a test checks every type has exactly the four owner fields); SPEC rows ACF050 and ACF052, the exemption paragraph, the gate line, the `board` period and the prompt paragraph state the new behaviour; CHANGELOG has one line. Design: `02-design.md` D1 says boards and backlogs read the category and gates keep explicit status names (ADR-0022), added as open question 7, with a journal entry (06-journal.md, "gates keep status names, boards read the category"); a second journal entry records a decision about a consumer's own fix schedule. Full suite: 856 passed, 1 skipped in 323 s (before this round: 808 passed, 1 skipped; 47 new tests in `tests/test_review_fixes_round4.py`, 1 in `tests/test_history_from_git.py`). `ackit validate docs --strict`: 211 documents, 0 error(s), 0 warning(s); both examples strict: 16 and 25 documents, 0 errors; `ackit migrate --bundle docs --dry-run`: nothing to migrate.

## Note 2026-11-28: round 5 fixes after REV-F-006 (a new note; the figures above are as written)

Runs after the round: full suite 873 passed, 1 skipped, 0 failed (856 before the round, 17 new in tests/test_gates_categories.py); `ackit validate docs --strict`: 212 documents, 0 errors, 0 warnings after `ackit index --bundle docs --write`; examples/small and examples/large strict 0 errors; `ackit migrate --bundle docs --dry-run`: nothing to migrate. Task: T-034, see its "Review fixes (round 5)".
