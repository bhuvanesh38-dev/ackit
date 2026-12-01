---
type: task
id: T-027
title: 'Module hub: fields, folder modules, module parts and changes entries'
status: done
feature: F-006
points: 3
history:
- draft
- status: ready
  at: '2026-12-01T07:10:29Z'
  by: agent/claude
  note: T-027 ready (built and reviewed; owner signed off 2026-12-01)
- status: in-progress
  at: '2026-12-01T07:10:30Z'
  by: agent/claude
  note: T-027 in-progress (built and reviewed; owner signed off 2026-12-01)
- status: in-review
  at: '2026-12-01T07:10:30Z'
  by: agent/claude
  note: T-027 in-review (built and reviewed; owner signed off 2026-12-01)
- status: done
  at: '2026-12-01T07:10:30Z'
  by: agent/claude
  note: T-027 done (built and reviewed; owner signed off 2026-12-01)
generated:
  by: ackit/1.4.0
  at: '2026-11-27T18:16:58Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:06:02Z'
signoff:
  by: human:kit-owner
  at: '2026-12-01T07:06:02Z'
---

## Goal

Design D4 (ADR-0025): a module is the hub for one real part of the code. Module fields `parent`, `project`, `layer`; `path` as a string or a list; a folder module `modules/<slug>/module.md` (id `M-<slug>`, the one-file form still works); the new type `module-part` (`module`, `part`; the file is named for the part and lives in the module's folder); the `module.md` template (Scope, Known, Unknown, Limitations, Owners) and one template per part; `modules` as a reference on decision, rule, incident, ticket-resolution and test-evidence; rule ACF048 for `changes` entries. The Known/Unknown/Limitations rules (ACF050 to ACF053) are a later task. Modules touched: `src/ackit/data/types.yaml`, `src/ackit/data/templates/module.md.j2` and `module-part-*.md.j2`, `src/ackit/validate.py` (ACF016 folder module and part naming, ACF029 module `path`, ACF048), `src/ackit/scaffold.py` (template choice, part path, index group), `examples/large/context/modules/*.md` (new sections), SPEC sections 4, 5, 9, 11, `docs/DOC-TYPES.md`, `docs/CHANGELOG.md`, `tests/test_module_hub.py`, `tests/test_validate.py`.

## Acceptance criteria

- `module` accepts `parent`, `project`, `layer` and a `path` that is one path or a list; a `path` of another shape fires ACF029
- A folder module `modules/<slug>/module.md` has id `M-<slug>` and passes; a folder that does not match the id fires ACF016; a one-file module still passes
- `module-part` requires `module` (a reference) and `part` (one of the eight parts); its file name is the part and it sits beside its module's `module.md`, else ACF016
- The module sections are Scope, Known, Unknown, Limitations, Owners (ACF005 for a missing one); `ackit init` still drafts modules, `draft`, from the new template
- The kit ships `module.md.j2` and a template for each of the eight parts; `ackit new module-part` writes `modules/<slug>/<part>.md` from the part's template
- `modules` resolves as a reference on decision, rule, incident, ticket-resolution and test-evidence (ACF018 for an unknown module)
- ACF048 fires on a `changes` entry heading of the wrong shape, an unknown kind, a missing label (Version, Environments, Task, Docs updated) or an order that is not newest first, in a part file and in the `## Changes` section of a one-file module; valid entries pass
- SPEC section 9 row, `RULE_TEXT`, severity and the `CASES` test agree; `docs/DOC-TYPES.md` is regenerated; the full suite and `ackit validate docs --strict` pass

## Review fixes

After the second independent review: `ackit new module-part` checks `part` against the part list and `module` against the module id pattern before it builds the path, and exits 2 with a message when either is missing or wrong (nothing is written outside `modules/`); in a part file only headings that start with a date are entries, so a `## Notes` heading is prose and does not fire ACF048; the entry date must be a real calendar date (2026-13-45 fires ACF048); a non-string `module` on a part fires ACF016. Tests: `tests/test_review_fixes_round2.py`.

Third review (REV-round2-fixes finding 1, 3): `ackit new module-part --set part=P --set module=M-x` is refused with exit 2 when `M-x` is not a module in the bundle, and nothing is written (`scaffold.new_doc`); `ackit task for-branch` warns for every file that cannot be read, wherever it lives, not only under `work/tasks/` (it has no type, so it could be a task). Tests: `tests/test_review_fixes_round3.py`.

## Review fixes (round 5)

After REV-F-006 (2026-11-28): `ackit new module` defaults `id` to `M-<slug>` and refuses (exit 2) an `--set id=` outside `^M-[a-z0-9][a-z0-9-]*$`; ACF016 checks a module's own id against the same pattern (test added); `module show` prints `limitations: (empty)` for an empty draft section; `ackit new session` writes `author` from `--by` or `$ACKIT_AUTHOR` (REV-F-006 findings 3, 5, 8).

## Known

- The module and module-part types, their sections and templates are in `src/ackit/data/types.yaml` and `src/ackit/data/templates/`
- ACF048 reads changes entries through `src/ackit/changes.py`; the part-file location check is `module_part` in `src/ackit/validate.py`: EV-T-027-module-hub-and-parts

## Unknown

none

## Limitations

A module folder deeper than one level is not covered (EV-T-027-module-hub-and-parts, Coverage).
