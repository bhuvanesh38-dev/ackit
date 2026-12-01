---
type: test-evidence
title: 'Evidence for T-038: support role module duties'
item: T-038
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T09:40:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_role_prompts_modules.py tests/test_roles_prompt.py
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
.venv/bin/ackit validate examples/small/context --strict
.venv/bin/ackit validate examples/large/context --strict
```

## Results

```
tests/test_role_prompts_modules.py: 28 passed (4 new); with tests/test_roles_prompt.py: 70 passed
full suite: 911 passed, 1 skipped in 358 s (before: 907 passed, 1 skipped)
ackit validate docs --strict: 0 error(s), 0 warning(s)
ackit validate examples/small/context --strict: 16 documents: 0 error(s), 0 warning(s)
ackit validate examples/large/context --strict: 25 documents: 0 error(s), 0 warning(s)
```

## Coverage

Covered: `ackit prompt support --item T-001` (a task naming a module with a sub-module) shows the module and sub-module headings, Limitations, the traps and the `[BLOCKING]` unknowns first, the duty text in the mission, rules 9 and 10 and checklist items SUP-09 and SUP-10; the same for a `ticket-resolution` that names a module; `support` without an item has no module context section and still renders; the security role's prompt and its role files carry none of the duty text; the support role still passes `validate_role`, ACF030 is clean and its checklist numbers are consecutive 1 to 10; SPEC states the duty.

Not covered: whether an agent follows the duty; the security role was left unchanged on purpose (owner, 2026-12-01: later).
