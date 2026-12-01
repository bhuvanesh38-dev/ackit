---
type: review
title: 'Review of T-045: module structure'
item: T-045
role: reviewer
verdict: approve
status: final
generated:
  by: agent/claude
  at: '2026-12-01T12:13:04Z'
---

## Scope

Reviewed the T-045 diff (frozen copy): `parts.py` (ACF056, ACF057, map_line, add_to_map), its wiring in `validate.py`, `scaffold.py`, `views.py` and `cli.py`, the `parts` definition in `types.yaml`, the module and part templates, SPEC section 5 and the rule table, ADOPTION, CHANGELOG, README, DOC-TYPES, ADR-0036, both examples, and the local pilots (counts only here). Ran `tests/test_module_structure.py` (19 passed), both examples under `validate --strict` (0/0), and scratch bundles for edge cases (CRLF files, a comment-only `## Parts`, `## Parts` as the last section, a sub-module folder, a one-file module, a folder module without parts, a bundle-added part, a re-run of `new module-part`). The full suite was not run.

## Findings

1. minor, `src/ackit/parts.py:25` (`_named_parts`): "names another part" is a whole-word match anywhere in the `Not here` text, so ordinary prose passes, for example `Not here: user data` or `schema changes` counts as naming `data` or `changes`. ACF056 therefore proves the bullet has a part word, not that it points at the owner. Acceptable for a first rule; a stricter form would require a backticked name, a `<part>.md` or a link.
2. minor, `src/ackit/parts.py:109` and `src/ackit/scaffold.py:190`: `add_to_map` splits and rejoins with `\n`, and `scaffold` reads and writes through text mode, so a CRLF `module.md` is rewritten wholly as LF when `new module-part` adds a line. Content is unaffected. A module with no `## Parts` and no `## Known` gets `## Parts` without a blank line before it (`parts.py:101`).
3. minor, `src/ackit/parts.py:90`: for a part the bundle adds to the `part` enum without a `parts` entry, `map_line` writes the placeholder `what this part owns`, which passes ACF057 (non-empty). The placeholder can stay in the map unnoticed. The generated `Not here` lines use the bare part name for such a part, and the template for it does not exist, so ACF005 fires on the new file (existing behaviour). Consider a warning or leaving the description empty so ACF057 fails until it is written.
4. minor, `src/ackit/scaffold.py:190`: the map line is skipped only when the exact line is already present. If `new module-part --overwrite`-style re-creation happens after the author edited the description, a second line is added and ACF057 reports "lists twice". A plain re-run without overwrite stops with "exists" before touching the map (verified), so the common case is idempotent.
5. minor, `src/ackit/types.yaml` (`module-part`) and `src/ackit/validate.py:365`: an empty `## Scope` (comment only) passes at any status; only the heading is required (ACF005), and "brief" is guidance only. The task wording "a missing intro is an error" is met for a missing heading only. State this in SPEC or add an ACF025-style empty check for `Scope` past draft.
6. minor, "defined once": the owner text lives once in `types.yaml` `parts`, printed by the part templates, `new module-part`, `module show` (`owns`), `types --markdown` (DOC-TYPES) and, as a table, SPEC section 5. The SPEC table is a hand-kept copy; `test_each_part_is_defined_once...` compares it with the registry, so drift fails a test. One small restatement remains: `module-part-changes.md.j2:10` ("one entry per change, newest first") repeats the `changes` definition, and SPEC lists part names again in the `environments` / `rules-and-traps` sentence (extra duties, not the definition). Generated parts also copy each other part's owner text into their `Not here` lines, which is intended (the author trims them) but means an existing document will not follow a later wording change.
7. info, `src/ackit/parts.py:9` / `validate.py`: a bundle that overrides `module-part.sections` with the old list silently drops the ACF005 check for `Boundary` (ACF056 still checks a present section). A bundle that narrows the `part` enum makes older generated `Not here` lines that name a removed part fail ACF056 on the next run. Both fit the 2.0-not-released note in ADR-0036.
8. info, docs: SPEC (section 5, ACF056, ACF057), ADOPTION step 4 and section 11, CHANGELOG, DOC-TYPES, README and ADR-0036 agree with the code on: dash allowed after the map link (`parts.py:17`, SPEC, ADR), cross-module link allowed in `Not here` (`../<module>/<part>.md`), map required only when parts exist (verified: folder module without parts and one-file module validate clean). ADR-0036 is `proposed` as the task requires; README and CHANGELOG say so. Edge cases checked clean: map in the last section, comment-only `## Parts`, a sub-module folder (only the same-folder parts are matched), file name versus `part` (ACF016 stays the guard), the part in the `module.md` frontmatter split.
9. info, examples: `examples/large` payments reads as intro, map, parts, each part with a `Boundary`; `examples/small` has no modules folder, so nothing to check there. Both validate strict 0/0. Example module `Owners` still carries the template placeholder sentence (pre-existing).
10. minor, test gaps (`tests/test_module_structure.py`): no test for CRLF, a bundle-added part (finding 3), a sub-module folder beside parts, the dash separator and a link with a fragment in the map, the `## Parts` last-section and comment-only paths of `add_to_map` (only two shapes are covered), the re-run of `new module-part`, the frontmatter split in `scaffold`, or `types --markdown` output (covered only through DOC-TYPES text). ACF056 `Covers:` with a different case is untested.
11. info, pilots (private details in the private file): 6 modules, 36 module documents, validate strict 0/0. Every module opens with a Scope that reads as an intro (about 80 to 140 words in one paragraph, longer than the "two to four sentences" in the guidance) and a map with one line per part; each part carries a Boundary. A spot check of 3 modules against the backup found the counts and symbols that left the module intro still present in the parts; no fact was found lost.

## Resolution

Open: lead to resolve.

Lead, on this review's findings (2026-12-01): 2 fixed: `add_to_map` keeps the body's line endings and puts a blank line before a new `## Parts`, and `ackit new module-part` reads and writes the module file as bytes (tests `test_add_to_map_keeps_crlf_and_a_blank_line_before_a_new_section`). 4 fixed: `ackit new module-part` adds a map line only when the map has no entry for the part, so an entry the author reworded is kept (test `test_a_reworded_map_entry_is_not_added_twice`). 1 accepted: a whole-word part name is the simplest check that a `Not here` bullet points somewhere; a reviewer judges whether it reads well. 3 accepted: a part a bundle adds without a definition gets a placeholder its author replaces. 5 accepted: an empty `Scope` is ACF025 past draft (a warning), as for any required section; the kit does not judge the length of an intro. 6 accepted: the SPEC table is guarded by a test against the registry, and the `changes` template keeps its writing rule (append-only, entry format), which is how to write the part, not what it owns. 7: the CRLF and reworded-entry cases are now tested; the dash, the cross-module link and sub-module folders were tested by the reviewer and by `test_a_link_to_the_same_part_of_another_module_counts`.

## Verdict

approve. No blocking or major findings. Findings 1 to 5 and 10 are worth a follow-up task; none needs to hold the merge.
