---
type: task
id: T-029
title: Known, Unknown and Limitations rules and gate checks
status: done
feature: F-006
points: 3
history:
- draft
- status: ready
  at: '2026-12-01T07:10:32Z'
  by: agent/claude
  note: T-029 ready (built and reviewed; owner signed off 2026-12-01)
- status: in-progress
  at: '2026-12-01T07:10:32Z'
  by: agent/claude
  note: T-029 in-progress (built and reviewed; owner signed off 2026-12-01)
- status: in-review
  at: '2026-12-01T07:10:33Z'
  by: agent/claude
  note: T-029 in-review (built and reviewed; owner signed off 2026-12-01)
- status: done
  at: '2026-12-01T07:10:33Z'
  by: agent/claude
  note: T-029 done (built and reviewed; owner signed off 2026-12-01)
generated:
  by: ackit/1.4.0
  at: '2026-11-27T18:16:59Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:06:03Z'
signoff:
  by: human:kit-owner
  at: '2026-12-01T07:06:03Z'
---

## Goal

Design D7 (ADR-0028): a task and a module carry the sections Known, Unknown and Limitations, and the kit checks them. Rules ACF050 (a source on each Known bullet, and `@ <commit or date>` on a module), ACF051 (hedge words, `knowledge: {hedge_words}`), ACF052 (`find:` and `blocking: yes|no` on each Unknown bullet), ACF053 (Limitations not empty past draft); the start gate fails on a blocking unknown on the item or on a module it names, the hand-off gate fails on one on the item and warns on other unknowns; one parser reads the sections for the rules and the gates. The shared exemption helper for items closed before a migration (D11) is built here and used by T-030 too. Modules touched: new `src/ackit/knowledge.py`, new `src/ackit/exempt.py`, `src/ackit/validate.py` (`knowledge_rules`, `knowledge_config`, `require_sections`), `src/ackit/gates.py`, `src/ackit/scaffold.py` (`build_index` keeps `migrated`), `src/ackit/data/types.yaml`, `src/ackit/data/templates/task.md.j2` and `module.md.j2`, SPEC sections 4, 5, 9, 10, `docs/DOC-TYPES.md`, CHANGELOG, `tests/test_knowledge_close.py`, `tests/test_validate.py`.

## Acceptance criteria

- `task` requires the sections Known, Unknown, Limitations (ACF005 for a missing one); the task and module templates carry them as guidance comments, not content; a comment-only section is empty
- ACF050 fires on a Known bullet with no source and passes each source form (URL, markdown link, backticked path with or without `:line`, document id, `checked: <check> @ <commit or date>`); on a module it also needs `@ <7-40 hex or YYYY-MM-DD>`
- ACF051 fires on a hedge word as a whole word or phrase, case-insensitive, and not inside a code span, link or URL; `knowledge.hedge_words` replaces the defaults; an unusable `knowledge` block is reported once at `ackit.yaml` and the default is used
- ACF052 fires on an Unknown bullet without `find:` or without `blocking: yes|no`; plain text such as `none` is not an unknown
- ACF053 fires on an empty Limitations past draft (once, not also as ACF025); `none known` passes
- The start gate has a `blocking-unknowns` check that fails on a `blocking: yes` unknown on the item or on a module it names; the hand-off gate fails on one on the item and warns (`open-unknowns`) on the others
- Nothing in these rules or the gates applies to an item exempt under D11 (`exempt.is_exempt`, T-030 acceptance)
- SPEC section 9 rows, `RULE_TEXT`, severities and the `CASES` test agree; `docs/DOC-TYPES.md` is regenerated; the full suite passes; `ackit validate docs --strict` passes or its failures are listed as needing the owner


## Review fixes

Third review (REV-T-029 findings 1 to 5): numbered items (`1.`, `1)`) are bullets and fenced code blocks are not read (`knowledge.bullets`); `find:` is case-insensitive like `blocking:`, and a bullet that says `blocking:` more than once is reported by ACF052 and blocks while any says yes (`Unknown.ambiguous`); link text is not read for hedge words, as the SPEC says; a backticked source must be a path (a `/` with a file-like last part or `:line`, or `name.ext`; not `1.2`), an `M-<slug>` or `R-<slug>` id counts only when backticked or the id of a document in the bundle (`has_source` takes the bundle's ids), and a date after `@` must be a real calendar date. Not changed: a plain paragraph or a table under `Unknown` is still not an unknown. Tests: `tests/test_review_fixes_round3.py`.

## Review fixes (round 4)

Fourth review (REV-round3-fixes findings 3 and 4): text under `Known` or `Unknown` that is not a list item (a paragraph or a table row) is now reported, ACF050 and ACF052 (`knowledge.stray_text`), so a blocking unknown cannot hide in prose; HTML comments, blank lines, fenced code and a lone `none` or `none known` are not reported, and a plain line that follows a bullet without a blank line, or an indented one, still continues it. A backticked source is a token with a `/` and a file-like last part, a token ending in `:line`, a trailing-`/` directory with another `/` inside (`src/ackit/`), or a bare file name ending in one of py, java, js, ts, tsx, jsx, go, rb, kt, sql, yaml, yml, json, toml, md, sh, xml, html, css, gradle, properties, txt, cfg, ini; `x.y.z.w`, `foo.bar` and `Makefile` are not sources. The placeholder paragraphs the large example's three modules carried under `Known` and `Unknown` became a comment and `none`. Tests: `tests/test_review_fixes_round4.py`.

## Known

- The shared parser is `src/ackit/knowledge.py`; the validator and the gates both call it: `src/ackit/validate.py`, `src/ackit/gates.py`
- The design text is D7: `docs/work/features/F-006-modules-tasks-and-boards/02-design.md`
- Tests and the real run are recorded in EV-T-029-known-unknown-limitations

## Unknown

- How many 1.4 task documents in an adopter's bundle lack the three headings, find: `ackit migrate` (T-032) adds them, blocking: no

## Limitations

The kit checks the shape of a Known bullet (a source, no hedge word), not whether the fact is true. A bullet whose source is a bare word in backticks without `/` or an extension is not a source. Until `ackit migrate` exists a 1.4 task fails ACF005 for the three headings.
