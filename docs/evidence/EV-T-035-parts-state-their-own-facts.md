---
type: test-evidence
title: 'Evidence for T-035: parts state their own facts'
item: T-035
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T09:30:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_parts_knowledge.py tests/test_module_hub.py tests/test_views.py tests/test_spec_agree.py
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
.venv/bin/ackit validate examples/small/context --strict
.venv/bin/ackit validate examples/large/context --strict
```

## Results

```
tests/test_parts_knowledge.py: 31 passed (new)
full suite: 956 passed, 1 failed, 1 skipped in 351 s; the one failure
  (tests/test_review_fixes_round4.py, kit-bundle exemption helper, unrelated to this task) was fixed by
  the lead during the run and passes on rerun (47 passed): 957 passed, 1 skipped in total (before: 926 passed, 1 skipped)
ackit validate docs --strict: 232 documents: 0 error(s), 0 warning(s)
ackit validate examples/small/context --strict: 16 documents: 0 error(s), 0 warning(s)
ackit validate examples/large/context --strict: 25 documents: 0 error(s), 0 warning(s)
```

## Coverage

Covered: a part without `## Known` fails ACF005 (also on the `changes` part, whose date-led entries are unaffected by the extra heading); an empty Known past draft is ACF025; a lone `none` passes; an unsourced Known bullet fails ACF050; a bullet without `@ <commit or date>`, or with an impossible date, fails ACF050; the three `@` forms pass; a hedge word fails ACF051; an Unknown bullet without `find:` or `blocking:` and Unknown prose fail ACF052; a good Unknown bullet passes; a one-file module is unchanged; `module show` (JSON) lists unknowns of the module, its parts and with `--with-sub` of sub-modules and their parts, blocking first, each with `document` and `part`, and keeps the old keys; the text output names the document on each unknown and limitation; the start gate fails on a `blocking: yes` unknown in a part of a named module (detail names the part file), passes on a non-blocking one, ignores parts of a module the task does not name, and reads parts of sub-modules; the nine part templates carry both sections, the module template says it keeps cross-cutting facts, and `ackit new module-part` output for every part is accepted; SPEC and ADR-0034 (proposed, amends ADR-0025 and ADR-0028) agree; `docs/DOC-TYPES.md` matches `ackit types --markdown` and the SPEC rule rows agree (existing tests).

Not covered: neither example carries a `module-part`, so none was changed; a part's `Limitations` is not required and its rollup is exercised only through the module's; the two local pilots are updated in a later task.

## Note 2026-12-01: fixes after REV-T-035-040

Correction: "the nine part templates" above is eight (the `part` enum has eight values and there are eight `module-part-*.md.j2` files; the ninth template is `module.md.j2`). After the review fixes: `## Unknown` is now required on a part (so a misspelt heading fails ACF005), `optional_sections` is removed, `module` on a part must be the module's id (a path is ACF016), the role prompt's "Module context" lists the parts' unknowns, and ADR-0034, SPEC, DOC-TYPES and the tests follow. Rerun on 2026-12-01: full suite 985 passed, 1 skipped (393 s); `validate docs --strict` 242 documents, 0 errors, 0 warnings; `examples/small/context` 16 and `examples/large/context` 25 documents, both 0 and 0.
