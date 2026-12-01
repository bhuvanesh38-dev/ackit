---
type: review
title: 'Review of T-029: Known, Unknown, Limitations rules and gate checks'
item: T-029
role: reviewer
verdict: approve
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T14:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted F-006 work), 2026-11-28, against `02-design.md` D7 and D11 and the acceptance criteria of T-029. The reviewer re-ran the full suite (669 passed, 1 skipped, 1 failed: `tests/test_examples.py::test_shipped_bundles_validate_strict[docs]`, as EV-T-029 states; 292 s), `ackit validate docs --strict` (188 documents, 82 errors: 81 ACF005 over 27 tasks, 1 ACF054 on T-006), and probed the parser, the rules and the gates on fresh bundles (about 150 probes).

Migration experiment: the bundle copied to a temp folder with `migrated: {from: "1.4", at: "2026-11-28T12:00:00Z"}` added by hand to the root `index.md` validates with 15 errors, all ACF005 (three headings on each of the draft tasks T-022, T-031, T-032, T-033, T-034). The closed tasks and T-006 become exempt. So the claim holds, and what is left is exactly what D11 gives to `ackit migrate` ("adds empty Known, Unknown, Limitations headings to ... open tasks"). `ackit index --write` keeps the record through a round trip (flow or block form, date-only `at` stays a date; a non-mapping `migrated` is dropped).

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | minor | src/ackit/knowledge.py:55 (`bullets`) | Only `-`, `*`, `+` bullets are read. An `Unknown` written as a numbered list, a paragraph or a table is not an unknown: `1. x find: a blocking: yes` and `Need X. find: a, blocking: yes` pass ACF052 and the hand-off gate (probed: `blocking-unknowns` passes). A `Known` in the same shapes escapes ACF050 and ACF051 (probed: `1. fact probably`, `Probably fine, no source.` give no finding). EV-T-029 admits tables and numbered lists; the design says "bullet", so this is within contract, but a blocking unknown can be hidden by formatting alone | Treat a numbered item as a bullet, and report non-bullet text under Unknown (other than `none`) as ACF052 |
| 2 | minor | src/ackit/knowledge.py:30 (`_BLOCKING`) vs :29 (`_FIND`) | `blocking:` matches case-insensitively, `find:` does not: `Find: x` is "no find" while `Blocking: Yes` blocks. With two `blocking:` words in one bullet (or a continuation line) the first wins, so `blocking: no ... more text blocking: yes` is not blocking | Make both case-insensitive; fail closed when a bullet holds both yes and no |
| 3 | minor | src/ackit/knowledge.py:119 (`hedges_in`) | The criterion and the SPEC row say links are not read, but only the URL part is dropped: the link text is read (`[probably](x)` hedges). Code spans, bare URLs, `unlikely`, `assuming`, `seemsx`, `should  be` (two spaces or a tab) and the phrase `I  think` behave as specified | Drop the whole link, or say "link target" in the criterion and the SPEC row |
| 4 | minor | src/ackit/knowledge.py:24, :25 | False positives for a source: a backticked `1.2` or `x.y.z.w` or `/` (path pattern is "contains a dot-word or a slash"), and `R-squared` or `M-pesa` in prose (the `[MR]-slug` id form). A date or commit after `@` is matched by shape only: `@ 2026-13-45` passes ACF050 on a module and in `checked:` | Require a letter in the path stem; check the date with `date.fromisoformat`; this is the cost of the allowed id forms and is a limitation worth one line in SPEC |
| 5 | minor | src/ackit/knowledge.py:55 | Bullets are cut from a fenced code block too: a Known section holding a fenced list yields bullets (`- x ```` joined with the closing fence line) and a false ACF050 | Skip fenced lines as `bundle.headings` already does |
| 6 | minor | src/ackit/exempt.py:24, :38 | A closed item whose last history entry has an unparsable `at` (`garbage`) or whose status was edited by hand with no matching last entry (ACF007 fires, ACF050/054 do not) is exempt whenever a `migrated` record exists; so is a plain-string `done` after the migration. It is the stated rule (undated close and a record) and ACF007 still reports the hand edit, but writing `history: [..., done]` is enough to skip D7 and D8 on new work | Treat a present-but-unparsable `at` as "not exempt"; consider that a plain-string close made after migration should be dated by `ackit status` only |
| 7 | info | src/ackit/exempt.py:38 | Date comparison verified: date-only is midnight UTC, naive is UTC, offsets compare correctly (`01:00+05:00` on the day is the previous evening UTC, exempt against a midnight record); a close at the instant is not exempt (`<`); a date-only close on the day of a mid-day datetime record is exempt, on the day of a date-only record it is not. A reopen then close after the record is not exempt (last entry judged). Open items, no record, an unusable `migrated.at`: not exempt | none |
| 8 | info | src/ackit/validate.py:454 | ACF005 for the three headings reads guidance-comment-only text as empty (probed: comment-only Limitations fires ACF053, not ACF025, once; comment-only Known fires ACF025 past draft); sections at `###` level count; sub-headings inside a section are included in it | none |
| 9 | info | src/ackit/gates.py:88-105 | Start gate: blocking unknown on the item and on a named module fail (probed both); an unresolved module is left to `modules-resolve`. Hand-off: fail on blocking, `open-unknowns` warn on `blocking: no`, a `blocking: yes` without `find:` also fails; an exempt item skips both. Parsing of nested bullets (indent joined into the parent), `*`/`+`, `none`, a hidden unknown in an HTML comment, `blocking:yes`, `yesterday` (not yes/no, so ACF052) all behave as intended | none |
| 10 | info | EV-T-029, docs | EV says "26 tasks lack the three headings"; 27 do (T-001 to T-023 and T-031 to T-034). EV says 186 documents; the bundle now has 188 (the two later review records). Both are small and the note in EV-T-025..028 says the figure was true when written | Correct the 26 |

## Resolution

Acceptance criteria:

- `task` requires the three sections; templates carry guidance comments; a comment-only section is empty (met: types.yaml task `sections`, `templates/task.md.j2`, `module.md.j2`, validate.py:454-466).
- ACF050 sources and the module `@` (met, all sixteen forms probed; see 4 for false positives; `T-12`, `ADR-28`, `justaword`, `checked: pytest` fire).
- ACF051 (partly: whole word and phrase, case-insensitive, code span and URL met; links met only for the target, see 3; `knowledge.hedge_words` replaces the defaults; a bad block is reported once at `ackit.yaml`, validate.py:722).
- ACF052 (met; plain `none` is not an unknown; see 1 and 2 for formatting gaps).
- ACF053 (met: validate.py:698-720, once and not also ACF025; `none known` passes).
- Gates (met: gates.py:88-105, probed).
- Exemption through one helper (met: `exempt.is_exempt` used by ACF005, knowledge_rules, close_rules and both gates; see 6).
- SPEC section 9 rows ACF050..ACF053 (SPEC.md:286-289), `RULE_TEXT`, severities and the `CASES` test agree; `docs/DOC-TYPES.md` equals `ackit types --markdown` apart from the page wrapper (met).
- Suite and strict validate (met as the criterion allows: failures are listed as the owner's, and the experiment above shows what is left).

No company, product, host or person names in the added text (grep over the diff and the new files).

## Verdict

approve. Minor findings only; 1 and 6 are the two worth fixing before the 1.5 release because they let a blocking unknown or the D7/D8 rules be skipped by writing style.
