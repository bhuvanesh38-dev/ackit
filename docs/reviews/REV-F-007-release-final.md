---
type: review
title: 'Final release review of F-007 (ACF 2.0, ackit 2.0.0)'
item: [F-007, T-041, T-042, T-043]
role: reviewer
verdict: approve
status: final
generated:
  by: agent/claude
  at: '2026-12-01T13:14:59Z'
---
## Scope
Frozen tree <copy 3> (read-only). Main scope: the delta from <copy 2> (new module --folder, T-044 rewording, T-045 module structure with ACF056 and ACF057, ADR-0034 and ADR-0036 accepted, two SPEC sentences), plus release-level checks. Not re-reviewed: items resolved by the two earlier records.

## Verification
- Full suite, non-editable install in <scratch>/venv: 1049 passed, 1 skipped, 0 failed (410 s).
- ackit validate --strict: docs 251 documents, examples/small/context 16, examples/large/context 27; all 0 errors, 0 warnings, exit 0.
- tests/smoke/run-all.sh (with the venv first on PATH): "SMOKE OK: 170 commands", exit 0.
- Leakage: tests/.leakage-terms is gitignored and is NOT in the frozen tree. I scanned file contents and paths (excluding .git) with the current terms file from the working repo (19 terms): 0 hits. With the older copy in <copy 2> (9 terms): 1 hit, docs/ADOPTION.md:18, which is the public install URL of the project itself (the current terms file has an explicit exception for it). Generic term \bbitbucket\b: 0 hits outside tests/test_examples.py. No home-directory path and no real e-mail address (only t@example.com in tests/test_history_from_git.py:29 and 127.0.0.1 text in docs).
- Consistency: ackit rules lists 57 codes ACF001..ACF057; SPEC.md lists exactly the same set (diff empty). ADR-0022..ADR-0036 are all status accepted in docs/decisions, matching docs/CHANGELOG.md:15; ADR-0001..0014 proposed and 0002, 0018 superseded are older and not claimed otherwise. ackit types --markdown equals docs/DOC-TYPES.md except the front matter header and one trailing blank line (the file adds its own header). new --folder is in --help, SPEC, ADOPTION, CHANGELOG. Version 2.0.0 in pyproject.toml, __init__.py, CHANGELOG, smoke test.
- Delta claims checked in code: ACF054 requires status: final (src/ackit/validate.py:783), matching the SPEC row; the residual-gap sentences in SPEC.md:173 describe the exemption logic as stated; ACF056 and ACF057 in src/ackit/parts.py match the SPEC rows (SPEC.md:330-331).
- Probes (scratch bundles <scratch>/p1, p2): no traceback in any case. Correct verdicts: Boundary without Not here (ACF056), without Covers (ACF056), Not here naming only the own part (ACF056), part file not in map (ACF057), map entry with no file (ACF057), duplicate entry (ACF057), bullet that is not a link (ACF057), part file with wrong name (ACF016, ACF005). new module-part: re-run is refused ("exists"), adds exactly one map line, refuses a missing or bogus part, a missing module, and a one-file module with a clear message; a CRLF module.md keeps its CRLF and validates. new task --folder is refused. A one-file module with an empty ## Parts gives no ACF057 (consistent with the SPEC rule, which names folder modules only).

## Findings
| # | severity | finding | evidence | suggested fix |
|---|---|---|---|---|
| 1 | minor | The frozen release tree lacks tests/.leakage-terms (gitignored), so the leakage test in tests/test_examples.py runs only with the 1 generic term when run from this tree; the full term check was done by me from the working repo's file. | ls tests/.leakage-terms: no such file in <copy 3>; test_examples.py:21-23 treats it as optional | None for release; the maintainer should run the suite once in the working repo (file present) before tagging. |
| 2 | minor | ackit new module <name> --folder succeeds when modules/<slug>.md already exists (and the reverse), creating two modules with the same id; only a later validate reports it. | In p2: new module Dup, then new module Dup --folder -> created modules/dup/module.md; validate: "ERROR ACF009 modules/dup.md: duplicate id 'M-dup' (also modules/dup/module.md)" | Refuse in new when the other form of the slug exists. Not blocking: validation catches it. |
| 3 | info | The older leakage-terms copy in <copy 2> flags the project's own public install URL at docs/ADOPTION.md:18; the current terms file excepts it. | scan output above | None. |

## Resolution

Lead, 2026-12-01: 1 done: the full suite was run in the working repository, where `tests/.leakage-terms` exists (1050 passed, 1 skipped). 2 fixed: `ackit new module` refuses (exit 2) an id the bundle already has, so a one-file and a folder module of one slug cannot both be created (`src/ackit/scaffold.py`, test `test_new_module_refuses_an_id_the_bundle_has` in `tests/test_final_review_fixes.py`; SPEC and CHANGELOG say so). 3: nothing to do. The wheel and source package were rebuilt after these changes and rerun in the containers (EV-T-041, dated note). The record was edited for publication: private names and local paths were replaced (`<copy N>` is a frozen copy of the tree, `<scratch>` the reviewer's work folder) and the generating model's name was shortened to `agent/claude`.

## Verdict
approve. No blocking or major findings. Tests, validation, smoke, leakage and consistency checks pass; the new module structure rules behave as documented and did not crash on any edge case I tried. Two minor items (1, 2) can be handled after the release.
