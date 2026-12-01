---
type: test-evidence
title: 'Evidence for T-036: module path_exclude'
item: T-036
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T08:30:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_path_exclude.py tests/test_module_hub.py tests/test_support_types.py tests/test_spec_agree.py
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
.venv/bin/ackit validate examples/small/context --strict
.venv/bin/ackit validate examples/large/context --strict
```

## Results

```
focused (4 files): 103 passed
tests/test_path_exclude.py: 21 passed (new)
full suite: 903 passed, 1 skipped in 361 s (before: 882 passed, 1 skipped)
ackit validate docs --strict: 225 documents: 0 error(s), 0 warning(s)
ackit validate examples/small/context --strict: 16 documents: 0 error(s), 0 warning(s)
ackit validate examples/large/context --strict: 25 documents: 0 error(s), 0 warning(s)
```

## Coverage

Covered: valid `path_exclude` lists (a single glob, several, names containing `..` inside a segment such as `a..b`) pass; a string, an empty string, an empty list, a list with an empty or blank string, a non-string item, a leading `/`, a `..` segment at the start, middle or end, a mapping, a number and a null value each fail ACF029 with a message naming `path_exclude`; an absent field is clean; `ackit module show` prints a `path_exclude:` line in text and the key in JSON (null when absent, no text line); the module template carries the guidance and SPEC names the field and ADR-0035; `ackit new module --set path_exclude=[...]` in a fresh bundle validates strict; `docs/DOC-TYPES.md` equals `ackit types --markdown` (existing test); SPEC, `RULE_TEXT` and the rule tests still list the same codes (existing test). ADR-0035 is written as `proposed` (not accepted).

Not covered: no command evaluates the globs or selects files or commits by them (the kit runs no git, ADR-0016); the history tool does not read module `path` and so was not changed; whether a glob is valid glob syntax is not checked.

## Note 2026-12-01: fixes after REV-T-036-039 (a new note; the figures above are as written)

Review findings 1 to 3 and 8 fixed (F-007 journal, 2026-12-01): stricter `path_exclude` entries (`tests/test_path_exclude.py`, 33 cases), package description at ACF 2.0 and the index free of the product name (`tests/test_release_text.py`). Rerun: full suite 926 passed, 1 skipped; `ackit validate docs --strict` 231 documents, 0 error(s), 0 warning(s); both examples strict 0/0.
