---
type: test-evidence
title: 'Evidence for T-037: module template text'
item: T-037
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T09:00:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_module_hub.py tests/test_support_types.py tests/test_spec_agree.py tests/test_roles_prompt.py tests/test_role_prompts_modules.py
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
.venv/bin/ackit validate examples/small/context --strict
.venv/bin/ackit validate examples/large/context --strict
```

## Results

```
focused (5 files): 152 passed (after the fixes to the new tests; tests/test_module_hub.py alone: 40 passed)
full suite: 907 passed, 1 skipped in 366 s (before: 903 passed, 1 skipped)
ackit validate docs --strict: 0 error(s), 0 warning(s)
ackit validate examples/small/context --strict: 16 documents: 0 error(s), 0 warning(s)
ackit validate examples/large/context --strict: 25 documents: 0 error(s), 0 warning(s)
```

## Coverage

Covered (4 new tests in `tests/test_module_hub.py`, and one renamed and extended): `ackit new module` gives `## Tests` (between Limitations and Owners) and the defect-as-issue guidance in Limitations; `ackit new module-part` for `rules-and-traps` gives `## Doc disagreements` whose guidance asks for a linked issue (`I-...`), and for `environments` gives the per-environment configuration guidance; a module created by `ackit new module` (made a folder module) with all seven parts except `changes`, all made by `ackit new module-part`, validates `--strict` with 0 errors in a fresh bundle; SPEC states the defect-as-issue rule in one sentence; `docs/DOC-TYPES.md` equals the generated reference; SPEC and `RULE_TEXT` rule lists still agree.

Not covered: no rule checks the `## Tests` list or the Doc disagreements entries (guidance only, as the task states); whether a module author links an issue is not checked.
