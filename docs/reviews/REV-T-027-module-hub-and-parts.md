---
type: review
title: 'Review of T-027: module hub, module parts, ACF048'
item: T-027
role: reviewer
verdict: changes-requested
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T13:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted change), 2026-11-28, against `02-design.md` D4 and the acceptance criteria of T-027. The reviewer re-ran the full suite (560 passed, 1 skipped; tests/test_module_hub.py 36 passed) and `ackit validate docs --strict` (183 documents, 0 errors, 0 warnings), regenerated `ackit types --markdown` (equal to docs/DOC-TYPES.md apart from the page wrapper and a blank line), and probed the rules through the test fixtures and the CLI.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | major | src/ackit/scaffold.py:138-139 | `ackit new module-part --set module=... --set part=...` builds the file path from the two raw values before any check. Probed: `part=../../evil` wrote `modules/billing/../../evil.md`, `module=../x` wrote `modules/../x/flows.md` (outside `modules/`, and a longer `../` run leaves the bundle). A missing `part` falls through to `modules/x.md`, which then fires an unrelated ACF016 | Check `part` against the enum and `module` against the module `id_pattern` (and that the module exists) before building the path; refuse with a clear error |
| 2 | minor | src/ackit/validate.py:`change_entries` (level 2, part file) | In a part file every `##` heading is taken as an entry, so a normal section such as `## Notes` fires ACF048 ("heading 'Notes' must be ..."). Probed. D4 says entries are `##` in the part file, so this is by design, but it makes the part file entries-only | Say so in the SPEC row and the template, or ignore `##` headings that do not start with a date |
| 3 | minor | src/ackit/validate.py:`change_entries` | The date in an entry heading is matched by shape only: `2026-13-45 - fix: x` passes, and the ordering check then sorts such strings | Parse with `dt.date.fromisoformat` and report as the heading shape |
| 4 | minor | src/ackit/validate.py:`module_part` | `module` as a list (`module: [M-a]`) does not resolve (`str(list)`), so the location check is skipped and the part passes in any folder (probed: `modules/q/flows.md`). ACF018 accepts a list reference, so nothing reports it | Require `module` to be a single string (ACF016 or ACF004), as the criterion says "a reference" |
| 5 | minor | src/ackit/scaffold.py:ID_FORMAT | `ackit new module` writes no `id`, so the new module fails ACF004 until `--set id=M-<slug>` (pre-existing, but the hub makes `new module` then `new module-part` the normal flow). The part is also written for a one-file module's folder, where ACF016 then fires | Allocate `M-<slug>` in `new module`, or note it in the guide |
| 6 | info | src/ackit/validate.py:`module_part`, `file_name` | Folder-module id and location rules verified: `modules/<slug>/module.md` with id `M-<slug>` passes; `modules/b/module.md` with `M-a`, `modules/module.md` and `modules/e/other.md` fire ACF016; a nested `modules/c/d/module.md` with id `M-d` passes; a part beside a one-file module, in a deeper folder or with a name other than its part fires ACF016 | none |
| 7 | info | src/ackit/validate.py:`change_entries` | ACF048 verified: shape, unknown kind (case sensitive), missing label (colon inside or outside the bold, either spelling), non-newest order, in a part file and in `## Changes` of a one-file module (entries after the section ends are not read); a `####` sub-heading and a sibling `###` outside the section are ignored; valid entries pass | none |

## Resolution

Acceptance criteria:

- Module fields and `path` as string or list, other shapes ACF029 (met; types.yaml module `optional`, validate.py `doc_typed`; bad shapes probed through tests/test_module_hub.py).
- Folder module id and ACF016, one-file module (met; validate.py `file_name`).
- `module-part` requires `module` and `part`, file named for the part and beside `module.md`, else ACF016 (met, with 4).
- Module sections and `ackit init` drafts (met; types.yaml, templates/module.md.j2, tests).
- Templates for the module and the eight parts, `ackit new module-part` writes `modules/<slug>/<part>.md` (met for valid input; not safe for hostile input, finding 1).
- `modules` as a reference on the five types, ACF018 for an unknown module (met; types.yaml refs).
- ACF048 (met, findings 2 and 3 are edge cases).
- SPEC row (SPEC.md:278), `RULE_TEXT`, severity `error`, CASES `c048` (tests/test_validate.py) agree; ACF016 SPEC row and RULE_TEXT: the SPEC row names folder modules and parts, RULE_TEXT still says "id format and file naming" (acceptable). `docs/DOC-TYPES.md` regenerated and consistent; suite and validate pass (met).

Generic-kit rule: no company, host or person names in added text (grep clean; "jira" appears only as a generic tracker kind in tests and the F-006 research documents).

Builder decision: module-part errors reuse ACF016 - agree: the rule is "id format and file naming", the location of a part is a naming fact, and a new code would add a SPEC row for one condition.

## Verdict

changes-requested. One path-building flaw in `new module-part` (1); the rest is minor.
