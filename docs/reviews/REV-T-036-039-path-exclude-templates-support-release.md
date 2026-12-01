---
type: review
title: 'Review of T-036 to T-039: path_exclude, module template text, support duties, release text and 2.0.0'
item: [T-036, T-037, T-038, T-039]
role: reviewer
verdict: approve
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-12-01T12:00:00Z'
---

## Scope

An independent read-only review of the frozen copy `/tmp/ackit-rev-b1` (HEAD f1589f7 plus the uncommitted F-006 and F-007 work), 2026-12-01, against `F-007` (Design, Plan steps 2 to 5) and the four task files. Read `validate.py` (ACF029), `views.py` (`module_show`), `types.yaml`, the module and part templates, the support role files, `registry.py`, `pyproject.toml`, `__init__.py`, README, SPEC lines 87, 150, 236, 290, CHANGELOG, ADR-0035, `tests/test_path_exclude.py`, `test_role_prompts_modules.py`, `test_release_text.py`, `test_okf_compat.py` and the four evidence records. Re-ran: full suite 914 passed, 1 skipped (319 s; the evidence says 914 / 1); `validate docs --strict` 229 documents, 0 errors, 0 warnings; both examples strict 0 errors (16 and 25 documents); `ackit --version` prints 2.0.0; the five focused test files 101 passed. Probed ACF029 with 17 `path_exclude` values, built a module with `path_exclude` through `ackit new` and `module show`, and rendered the support prompt for a ticket-resolution that names a module.

## Findings

| # | Severity | File:line | Finding | Suggested fix |
|---|---|---|---|---|
| 1 | minor | src/ackit/validate.py:381-383 | The shape check is looser than its message, SPEC line 87 and ADR-0035 ("relative, no leading `/`, no `..` segment"). Probed, all pass strict: `..\x` and `a\..\b` (backslash segments), `C:\x` and `C:/x` (Windows drive paths), `\\srv\share`, ` /abs` and ` ..` (leading space; the test is on the unstripped string), `~/x`. Also `a\n` (trailing newline kept). A duplicate (`[a, a]`) passes. The task's criteria list only empty, absolute, `..`, so they are met for POSIX forms; the escapes matter because a consumer joins the glob to `path` | Normalise with `g.strip()` before the tests; split on `/` and `\`; refuse `^[A-Za-z]:` and a leading `\` or `~`; optionally warn on a duplicate. Add the probed values to `test_bad_path_exclude_fails_acf029`, or state in SPEC that only POSIX `/` forms are checked |
| 2 | minor | pyproject.toml:8 | The package `description` still says "ACF 1.4, with an OKF adapter"; it is the PyPI summary of the 2.0.0 package. `__init__.py` docstring and README were updated, this was missed. `src/ackit/vocab.py:1` still says "(ACF 1.4, F-004)" which is historical and fine | Change to "ACF 2.0" and add it to `test_release_text.py` |
| 3 | minor | docs/index.md:260 | Generated docs index line for the integration guide (now ADOPTION section 11) still named a consumer product (1 hit). T-039's criterion says no tracked living-text file other than the guide and ADOPTION:124 carries it; this file did, though it only mirrors the guide's own description. `test_release_text.py` checks only README, SPEC and `registry.py` | Reword the guide's `description` (it is the guide's own text) to "a workflow orchestrator", then `ackit index --write`; or state the index line as an accepted exception in T-039 Limitations |
| 4 | minor | docs/work/features/F-007-acf-2-0-release.md (Design, Plan 2) vs T-036 | The plan says `path_exclude` is "read wherever the module's paths are read (`module show`, the history tool)" and lists the history tool in step 2. T-036 builds `module show` only and states the history tool gap in Limitations (and ADR-0035 says a consumer reads it). The gap is stated honestly but the feature text is not amended | Amend F-007 plan step 2 to "history tool: not in this release" or add a follow-up task |
| 5 | minor | docs/work/features/F-007 plan step 5 vs T-039 | The plan says "regenerate the examples so `generated.by` reads 2.0.0". T-039 shows the examples carry `ackit/0.1.0` and need no regeneration; verified (`grep generated examples`). The deviation is stated in T-039 Known and EV-T-039 but the F-007 plan line is unchanged | Amend the plan line |
| 6 | minor | docs/evidence/EV-T-036..039 | `generated.at` of each evidence record is later than the `in-review` history entry that cites it (T-036 08:04 vs 08:30; T-037 08:12 vs 09:00; T-038 08:19 vs 09:40; T-039 08:35 vs 10:30) and the evidence times are round numbers. The moves themselves are agent entries from `ackit status` (`by: agent/claude`, notes name the evidence). Cosmetic, but a reader sees evidence written after the move that cites it | None needed, or record the evidence time from the clock in future |
| 7 | info | src/ackit/validate.py:380 | `path_exclude` on a non-module type (probed on an `issue`) is not flagged: the kit has no unknown-field rule and `path_exclude` is read only for `module`. A `path_exclude` without `path` reports ACF004 (path required) plus ACF029 for the null path, not a specific message | none; consistent with the kit |
| 8 | info | docs/CHANGELOG.md:~42-46 | The four task lines (T-036 to T-039) sit after a blank line as a separate list from "Added"; accurate against the code (support rules 9 and 10, SUP-09 and SUP-10, `## Tests`, `## Doc disagreements`, version 2.0.0). The header says "proposed ADR-0022 to ADR-0033" while ADR-0035 is also new and ADR-0034 does not exist (T-035 not built); the line on path_exclude names ADR-0035 itself | Optional: say "ADR-0022 to ADR-0033 and ADR-0035" |

Checks that found nothing: no `human:` actor is written in any of the four task files, four evidence records or ADR-0035 (the only `human:` text is the template rule comment `by: human:<id>`); task histories show `ready`, `in-progress` and `in-review` entries with dates and `by: agent/claude`, consistent with `ackit status`; no company, employer or adopter names in the added text (grep of the whole tree outside records); README, SPEC and `registry.py` name no consumer product (the integration guide and records did when reviewed; reworded later by T-044); SPEC, DOC-TYPES line 100 and 109, `types.yaml` and the module template comment agree on the field and ACF029 wording; `ackit new module --set 'path_exclude=[...]'` validates strict and `module show` prints the line in text and the key in JSON (null when absent, no text line).

## Resolution

T-036 acceptance:
- `path_exclude` as a string, an empty list, a list with an empty or absolute string or one with `..` fails ACF029; a valid list passes: met for the forms listed (21 tests; probed also `[""]`, `[" "]`, `["a", 3]`, a dict, 5 and None). Backslash, drive-letter and leading-space forms pass (finding 1).
- `module show` text and JSON include it: met.
- ADR-0035 `proposed`, SPEC and template agree, full suite passes: met.

T-037 acceptance:
- `ackit new module` and `new module-part --set part=rules-and-traps` produce `## Tests`, defect-as-issue guidance and `## Doc disagreements`; the produced documents validate: met (probed on a fresh bundle, strict 0 errors; the environments guidance names per-environment configuration).
- SPEC states the defect-as-issue rule in one sentence, suite passes: met (SPEC line 150, together with the Tests, environments and Doc disagreements sentence).

T-038 acceptance:
- `ackit prompt support --item <ticket naming a module>` includes the module's Limitations, traps, unknowns and the duties text: met (prompt line, rules 9 and 10, SUP-09 and SUP-10; covered by tests for a task and a ticket-resolution that name a module; `security` unchanged; `validate_role` clean and checklist ids consecutive).
- The role test covers support, suite passes: met (28 tests in the file).

T-039 acceptance:
- `ackit --version` prints 2.0.0, CHANGELOG has `## 2.0.0 - 2026-12-01`: met.
- No tracked living-text file other than the guide and ADOPTION:124 names a consumer product: met for README, SPEC and `registry.py`; not met for `docs/index.md:260` (finding 3).
- Full suite, kit strict and both examples strict: met (914 / 1; 0 errors in all three). The pyproject description still says ACF 1.4 (finding 2).

The evidence numbers are true: 914 passed and 1 skipped reproduce; the earlier counts (903, 907, 911) are the stepwise totals and add up (+21, +4, +4, +3). The 2.0.0 version appears in `pyproject.toml` and `__init__.py`; `ackit.egg-info` is stale as the T-039 Limitations say.

## Verdict

approve. No blocking or major findings; minor findings 1 to 3 are cheap to fix before the release (the stale pyproject description is the one a user of the package would see).
