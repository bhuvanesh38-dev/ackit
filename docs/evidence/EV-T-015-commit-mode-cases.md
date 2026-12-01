---
type: test-evidence
title: 'Evidence for T-015: commit-mode cases'
item: T-015
result: pass
status: final
generated:
  by: ackit-dev/agent
  at: '2026-11-23T14:10:00Z'
---

## Commands

```bash
.venv/bin/python <the adopter overlay's equivalence/harness.py> --source-store <store root> --cases <the commit-mode cases>
ACKIT_BETA_STORE=<store root> .venv/bin/python -m pytest -q
.venv/bin/ackit validate docs --strict
```

## Results

```
commit-mode cases (plus the smoke cases) on the real store source: every case passes in both routes; scratch folder removed
the run ends with a line naming the checks skipped in both routes in every case: not proven
full suite with the store path set: 345 tests, all passing
```

Each check that runs on commit has a clean case and a case that makes it act, run through the direct route and the kit route. The kinds of check covered: protected branch, session-context update, migration naming and content, links, journal nudge, index freshness, staleness, entry-file size, local-only leakage, traceability, raw-conversion rules, data-changing SQL and dummy commits.

Real `git commit` cases (each route installs its own hook): `--amend` creates the commit; `--allow-empty` is blocked with the empty-commit message. A commit-flow case also requires proof that the hook ran the gate (the gate's sections, or the kit's PASS line for the gate entry), compares the gate text of a blocked commit between the routes, and accepts only `--amend`, `--allow-empty`, `-q` and `-m <message>` as arguments. A test installs a hook that runs nothing and expects the case to fail.

## Coverage

Some checks are proven through their hint lines only, because the adopter's gate collects their warnings and never prints them; a test fails if any commit-time check except the build check lacks a case that expects only clean results and a case that expects the check to act. The build check runs only on push (T-016); at commit time it is skipped in both routes and reported as not proven. Checks that run on push are T-016.
