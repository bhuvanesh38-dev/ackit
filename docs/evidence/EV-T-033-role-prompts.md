---
type: test-evidence
title: 'Evidence for T-033: role prompts that drive the work'
item: T-033
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-11-28T16:10:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_role_prompts_modules.py tests/test_roles_prompt.py
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
.venv/bin/ackit prompt developer --bundle docs --item T-033
```

## Results

```
tests/test_role_prompts_modules.py: 24 passed
tests/test_roles_prompt.py: 42 passed (existing; ACF030 over every kit role unchanged)
full suite: 791 passed, 1 skipped
ackit validate docs --strict: 193 documents: 0 error(s), 0 warning(s)
ackit prompt developer --bundle docs --item T-033: renders (the kit's own task names no module, so no module context appears)
```

## Coverage

Covered, with a fixture task that names a folder module (a `rules-and-traps` part, two unknowns of which one blocks) that has a sub-module (traps as a `## Rules and traps` section, one unknown) and a one-file module with nothing recorded, plus a module id that does not exist: the module and the sub-module headings, each Limitations, the traps from the part and from the section with their source, the `[BLOCKING]` marker and blocking unknowns first, "none recorded" for a module with none, the missing module left out, `--explain` naming the sub-module and the part, `--budget` keeping the unknowns; the source rule in the prompt of every kit role; the duties and the new checklist ids of developer, reviewer, tester and planner in their prompts; the checklists numbered consecutively and `validate_role` and ACF030 clean. Not covered: whether an agent follows the prompt; the security and support roles' own module duties (listed as an Unknown of T-033).

## Note 2026-11-28: fourth review round (a new note; the figures above are as written)

A module the task names that is also a sub-module of another named module is shown once, with its body, in either naming order; a `Rules and traps` section of the module file is shown once and dropped from the body; the start gate reads the blocking unknowns of the named modules' whole subtree, bounded by `trees.max_depth - 1` levels (`views.subtree(max_depth)`); the developer `outputs.md` row gives level 2 for a `changes` part and level 3 under a one-file `## Changes`; `none known` is shown as `none recorded` (the helper above). Tests: `tests/test_review_fixes_round4.py`. Full suite: 856 passed, 1 skipped in 323 s (before this round: 808 passed, 1 skipped; 47 new tests in `tests/test_review_fixes_round4.py`, 1 in `tests/test_history_from_git.py`). `ackit validate docs --strict`: 211 documents, 0 error(s), 0 warning(s); both examples strict: 16 and 25 documents, 0 errors; `ackit migrate --bundle docs --dry-run`: nothing to migrate.
