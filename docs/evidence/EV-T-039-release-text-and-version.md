---
type: test-evidence
title: 'Evidence for T-039: release text and version 2.0.0'
item: T-039
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T10:30:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_release_text.py tests/test_okf_compat.py tests/test_examples.py
.venv/bin/python -m pytest -q
.venv/bin/ackit --version
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
.venv/bin/ackit validate examples/small/context --strict
.venv/bin/ackit validate examples/large/context --strict
```

## Results

```
tests/test_release_text.py: 3 passed (new)
full suite: 914 passed, 1 skipped in 366 s (before: 911 passed, 1 skipped)
ackit --version: ackit 2.0.0
ackit validate docs --strict: 0 error(s), 0 warning(s)
ackit validate examples/small/context --strict: 16 documents: 0 error(s), 0 warning(s)
ackit validate examples/large/context --strict: 25 documents: 0 error(s), 0 warning(s)
```

## Coverage

Covered: README, SPEC and `registry.py` name no consumer product; they say "an orchestrator"; `ackit.__version__` and `pyproject.toml` read 2.0.0 and `ACF_VERSION` stays "2.0"; the CHANGELOG heading is `## 2.0.0 - 2026-12-01` and carries lines for T-036, T-037, T-038 and this task; the one test that pinned `1.4.0` (`tests/test_okf_compat.py::test_version_and_index_version`) was changed to 2.0.0 on purpose; the `tests/test_migrate.py` strings `1.4.0` are ACF format versions written to test ACF014 and stay; the leakage test in `tests/test_examples.py` passes. The examples carry `generated.by: ackit/0.1.0`, which prints no current version, so they were not regenerated and nothing in them changed (the task's Unknown is answered: there was nothing to regenerate).

Not covered: the integration guide (now ADOPTION section 11), `docs/ADOPTION.md` and the records are reworded in T-044; a wheel build and install in a clean environment is a later task (F-007 plan step 7); no CHANGELOG line exists yet for T-035.

## Note 2026-12-01: fixes after REV-T-036-039 (a new note; the figures above are as written)

Review findings 1 to 3 and 8 fixed (F-007 journal, 2026-12-01): stricter `path_exclude` entries (`tests/test_path_exclude.py`, 33 cases), package description at ACF 2.0 and the index naming no consumer product (`tests/test_release_text.py`). Rerun: full suite 926 passed, 1 skipped; `ackit validate docs --strict` 231 documents, 0 error(s), 0 warning(s); both examples strict 0/0.
