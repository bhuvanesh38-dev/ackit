---
type: review
title: 'Review of T-033: role prompts that drive the work'
item: T-033
role: reviewer
verdict: approve
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T17:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted F-006 work), 2026-11-28, against `02-design.md` D12 and the acceptance criteria of T-033. Read `src/ackit/prompt.py` (`module_context`, `build_context`), `data/roles/_base.md.j2`, the rules, checklist and outputs of the developer, reviewer, tester and planner roles, SPEC lines 232-234, CHANGELOG line 34, `tests/test_role_prompts_modules.py` (24 tests) and EV-T-033. Full suite 791 passed, 1 skipped; strict validate 195 documents, 0 errors. Probed prompts on fresh bundles: a task naming a module with four sub-modules at three depths plus a missing module id, a numbered blocking unknown, a `rules-and-traps` part on a sub-module, `--explain`, `--budget` 1500 and 600, and every one of the eleven kit roles through the CLI.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | minor | src/ackit/prompt.py:93-103 | A task that names a module and also one of its sub-modules (probed: `M-a` and `M-c`) shows the sub-module once, under `M-a`, headed "sub-module of M-a" and without its body, although the task named it directly; its body is dropped in the process | Process the named modules first, then add sub-modules not already named |
| 2 | minor | src/ackit/prompt.py:37-46, 105-123 | `--budget` cannot hold a large module tree: the body limit shrinks to 120 characters but each sub-module still prints its unknowns, limitations and traps in full, and the fixed sections (rules, checklist) are not trimmed. Probed: budget 1500 gives 8005 characters and budget 600 gives 7615, with every unknown kept. The criterion says "still fits and keeps the unknowns"; the unknowns are kept, the fit is not guaranteed (it was not before either) | Say in SPEC that `--budget` trims bodies only; or cap the sub-module blocks to counts under a small budget |
| 3 | minor | src/ackit/data/roles/developer/rules.md:9 and checklist.md DEV-11 | Rule 9 and DEV-11 say no `blocking: yes` unknown may remain on the item "or on a module it names (and its sub-modules)"; the start gate (`gates.py:88-96`) reads the item and the named modules only, not the sub-modules, so the rule is stricter than anything that enforces it. The prompt does mark the sub-modules' blocking unknowns | Narrow the wording, or make the gate walk `views.subtree` |
| 4 | minor | src/ackit/data/roles/_base.md.j2:33-36, prompt.py:42 | A module that has a `rules-and-traps` section in its own file shows it twice for the named module (once in the body, once under "Rules and traps"), as the task's Limitations says. The text cut is `limit or 1500` characters for each, so the default prompt can carry 3000 characters of the same text | Drop the section from the body when it is shown separately |
| 5 | minor | src/ackit/data/roles/developer/outputs.md:9 | The outputs row describes a changes entry as `### YYYY-MM-DD - kind: title`; a `changes` part uses level-2 entries (REV-T-030 finding 6) and the one-file form level 3. A developer reading only the outputs row writes the wrong level in a part file | Say "level 2 in a `changes` part, level 3 under `## Changes`" |
| 6 | info | src/ackit/data/roles/_base.md.j2:49-50 | The source rule is one line in the shared template and all eleven kit roles extend it (probed: the line appears once in each prompt); a role overlay that replaces `_base` would drop it (the Limitations do not say so) | none |
| 7 | info | src/ackit/data/roles/*/checklist.md | Ids consecutive and unique per role (DEV-01..13, PLN-01..11, REV-01..14, TST-01..12, and the other seven unchanged); the form `- [ ] **ID-NN**` kept; ACF030 passes through `validate` of the bundle and `test_roles_prompt.py` (42 passed) | none |
| 8 | info | src/ackit/prompt.py:33-47, _base.md.j2 | Verified: blocking unknowns first (a numbered unknown with `blocking: yes` also gets `[BLOCKING]`, matching the round-3 parser), "none recorded" for a module with nothing, the traps from the part with its path or from `## Rules and traps`, a missing module left out and named by `--explain` as "NOT FOUND", sub-modules at any depth in id order and a loop cut by `views.subtree`; no rule logic is repeated (the unknowns, limitations and the tree come from `knowledge` and `views`) | none |

## Resolution

Acceptance criteria:

- Module and sub-module context with Limitations, traps and unknowns, `[BLOCKING]` first, "none" lines, missing module left out and explained (met; see 1 for a module named twice).
- Traps from the part, else the section (met).
- Source rule in every kit role prompt (met, all eleven probed).
- Developer, reviewer, tester and planner duties as rules and checklist items, matching D12 (met; the wording in the rules, the checklist and `outputs.md` agree, see 3 and 5 for two small gaps).
- Checklist form, consecutive ids, ACF030, `--budget` keeping the unknowns (met; the fit is not promised, finding 2).
- Suite and strict validate (met).

SPEC (lines 232-234) and CHANGELOG (line 34) describe the same duties and ids as the role files. EV-T-033 is truthful: the 24 and 42 test counts and 791 passed reproduce. The task is `in-review`, which fits. No company, product, host or person names in the added role text or code.

## Verdict

approve. Minor findings only.
