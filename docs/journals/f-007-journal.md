---
type: journal
title: 'Journal: ACF 2.0 release'
status: draft
about: F-007
generated:
  by: ackit/2.0.0
  at: '2026-12-01T08:43:39Z'
---

<!-- ACF journal: Append-only record of decisions, corrections and findings for one feature or document set.
  writes: whoever made the decision | reviews: none | signs off: none
  update when: same turn as the decision or correction
  rules:
  - Entries: `## YYYY-MM-DD - kind: title`, kind is decision, correction, finding or note.
  - Newest first. Past entries are never edited; correct with a new entry.
  - Living docs state only current truth; history lives here.
-->

# Journal: ACF 2.0 release

Append-only. Newest entry first. Never edit a past entry; correct it with a new one. Kinds: decision, correction, finding, note.

## 2026-12-01 - finding: final release review approves; T-041 to T-043 closed

[REV-F-007-release-final](../reviews/REV-F-007-release-final.md) approves (no blocking or major finding). Its finding 2
(a one-file and a folder module of one slug could both be created) is fixed: `ackit new module` refuses an id the
bundle has. Delta finding N3 (nested wrong config shapes raise) is I-005, for 2.0.1. The wheel was rebuilt and rerun in
both containers (EV-T-041). REV-F-006 was rechecked on the final tree ([REV-F-006-recheck](../reviews/REV-F-006-recheck.md),
approve). The earlier F-007 review records were copied into `docs/reviews` with private names and local paths
replaced. F-006 and F-007 have their feature evidence (EV-F-006, EV-F-007) and wait for the owner's word to close.

## 2026-12-01 - decision: owner accepts ADR-0036 and closes T-045

The owner recorded `ackit verify` on ADR-0036 (a module is an intro plus parts that each own one responsibility) with
status accepted, and moved T-045 to done ("reviewed"). README, SPEC and the CHANGELOG now say ADR-0022 to ADR-0036
are all accepted. Validate 0/0; suite 1049 passed, 1 skipped.

## 2026-12-01 - decision: owner, remove and reword instead of renaming, and replace the public history

The owner's words: "can we do rewrite the history? and remove as much posible and reword it as overall picture not
just rename the words", then "yeah do it the both". This replaces the "generic words" part of the decision below.
(1) Private names are not renamed: each affected document is reworded so it reads as the kit's own account for any
adopter. Passages that exist only because of a private tool (its story, comparisons with it, why the kit was built
for it, peer notes, adoption-order lists) are removed; a generic subject stays only where a fact an adopter needs
would otherwise lose it. A whole document about one private tool is folded into a generic one or removed. (2) Records
are reworded the same way; their `at:`, ids, statuses, numbers and sign-offs stay. The nine `generated.by` actor values
that name a session after the tracker product become a generic actor, and the leakage list loses its exception, so it
has none. (3) The public history (one commit, ACF 1.4, no tags, forks or pull requests) is replaced at release by one
new first commit made from the 2.0 tree, with a force-push run only when the owner asks for it at that time.
T-044 is re-scoped to 3 points and needs the owner's sign-off before it starts again.

## 2026-12-01 - finding: review of the first T-044 pass (changes requested)

An independent review compared the tree before and after the first pass. Of 179 changed lines with a private name, 38
were removed and 111 were given a generic word (17 of them should simply have gone, about 45 more were borderline);
39 were renames only. No `at:`, `by:`, id, date or status changed. The substitution damaged facts in records: a
recorded command in T-039 became a grep for a generic phrase, three reviews quote a generic phrase as if it were the
name and its count, and the owner's quoted words in the F-006 journal were altered. The integration guide was still,
in substance, about one product's internals. The F-002 shared-store set, ADR-0015 to ADR-0020, E-002 and the F-002
handoff still describe one private store under generic wording. The leakage list is git-ignored, so the guard checks
nothing in a fresh clone. All of this goes into the re-scoped T-044.

## 2026-12-01 - decision: owner, generic names in records and a clear module structure

The owner's words: "do migrate it everything has generic if not required just remove it. i want to module as clear
breif intro and each files inside have their own clear boundry and responsibility so do make it design like that. do
rewrite existing module if required." Two decisions. (1) Names of the owner's private tools, stores, trackers and
sessions are replaced in every tracked file, records included, by generic words ("the context store", "an
orchestrator", "a team pipeline", "a tracker", "another session"), or removed where the sentence needs no name; the
names join the leakage list so they cannot come back. The integration guide keeps its subject but not the product
name in its text. (2) A module reads as a short intro plus files that each own one clear responsibility: `module.md`
opens with a brief intro (what the module is and why it exists) and a map of its parts, one line per part saying what
that part owns; every part file states its boundary (what it covers, and what it does not, with the part that does);
the kit defines each part's responsibility once, and the templates, SPEC, the examples and the two local pilots
follow it. Existing modules are rewritten where needed. Tasks: T-044 (names) and T-045 (module structure).
The install URL appears only in ADOPTION step 1 (owner: "put this only here").

## 2026-12-01 - decision: closed items with no history are listed at migration (final review, finding 1) and the review fixes

REV-F-007-acf-2-0-release (changes-requested; two major, no blocking). Fixes made, each with tests in `tests/test_final_review_fixes.py`.

- Decision (lead, finding 1): the owner's rule "items closed before the migration are exempt, not rewritten" (F-006 journal, owner answer 4) now holds for 1.0 and 1.1 bundles that closed items by hand with no `history`. `ackit migrate` writes `migrated.closed_without_history: [<ids>]`, every task and issue in a closed status (category closed) with no or an empty `history` at that moment. `exempt.is_exempt` treats such an item as exempt while it is still closed and no `history` entry is dated at or after `migrated.at` (the guard that plain-string closes already have). An item closed by hand after the migration is not in the list, so not exempt. Nothing is rewritten in the items. A value that is not a list, and a non-string entry, are ignored; no validation rule exists for the `migrated` record, so none was added. `--dry-run`, `--json` and the text output report the list; a bundle already at 2.0 is not changed by a second run; `ackit index --write` keeps the whole `migrated` mapping. SPEC sections 5 and 13 and ADOPTION section 10 (steps 2 and 6) say so. The F-006 design note D8 is a signed record and is left as written. Not covered by the list, on purpose: a closed item whose `history` is non-empty but does not end in its status (for example `[draft]` and then closed by hand); it is still not exempt and needs a history ending in its status or an `evidence_waiver` (ADOPTION step 2 says so).
- Finding 1a: ADOPTION installs from the repository (`pip install "git+https://github.com/<owner>/ackit@v2.0.0"`) and says the name `ackit` on PyPI belongs to another project; README says the same. `pyproject.toml` has no `[project.urls]`, so `<owner>` stays a placeholder until the owner names the public location.
- Findings 2, 9, 10: ADOPTION says to take `tools/history-from-git.py` from the repository at the release tag; "the built-in roles" (eleven, `support` added to README) and the three missing types in README; a repository-path source in a `Known` bullet is written in backticks (ADOPTION, SPEC).
- Findings 3 and 4: README, SPEC section 13 and CHANGELOG say ADR-0022 to ADR-0033 and ADR-0035 are accepted and ADR-0034 is proposed.
- Finding 5: `tests/smoke/run-all.sh` creates `entry` and `workflow` without `--set commands`; T-041 Unknown says the two findings were fixed; a dated note was appended to EV-T-041 (the containers were not rerun for this change).
- Findings 6 and 7: a write failure in `migrate` is a message and exit 2 (the root `index.md` is written last); an unparseable file is listed under "needs a person" (exit 1).
- Finding 8: `ackit new module-part` on a one-file module exits 2 and names the folder move.
- Finding 11: ACF054 counts only a `test-evidence` with `status: final`; the kit's own evidence all passes.
- Finding 18: a wrongly shaped `types`, `status_sets`, `severity` or `agents_md_max_lines` is reported (ACF029, ACF046, ACF029, ACF013) and the default is used; no traceback.
- Left alone: findings 12, 19, 20 (owner decisions) and 13 to 16, 21 (info).

## 2026-12-01 - finding: template friction from the pilots (T-042), left for after 2.0

Bringing the two pilots to the final template (EV-T-042-pilots-final-template) worked: both validate 0/0 and the
subtree rollup lists blocking unknowns first. Friction found, none of it blocking the release, kept as input for the
first post-2.0 round and the one-month trial: `path_exclude` has no negation, so a module inside an all-product folder
cannot be narrowed to its own files; two modules can claim the same file and nothing declares slice ownership or
checks overlap; `## Doc disagreements` and `## Tests` are not checked (no required issue link; test paths rot); a
module with no `rules-and-traps` part has no home for a doc disagreement; the one-home rule is not checked (parent and
child stated the same unknown, and two documents gave different counts for one fact); an issue that only fixes a
doc still has to fill Reproduction, Cause and Fix; a `file:line` source alone does not satisfy ACF050 on a part, so
lifted bullets need `@ <commit>` by hand; `module show` prints Limitations on one line; a scratch bundle needs an entry
file with four sections. Owner decides after the release which, if any, become tasks.

## 2026-12-01 - correction: review of T-035 and T-040

Fixes after REV-T-035-040 (verdict approve, findings 1 to 10).

- `description_from` (migrate): a line is a list item only with a marker and a following space (`- `, `* `, `+ `, `1. `, `1) `), so `**bold**` and `*emph*` start a paragraph; a leading fenced block (``` or ~~~) and every HTML comment, multi-line ones included, are skipped; a numbered list ends the paragraph; the description is cut at 200 characters on a word boundary and ends with an ellipsis (no rule limits `description`, so 200 is the kit's own choice). Empty falls back to Scope, then the title. Parametrized tests in `tests/test_migrate.py`.
- Decision, part `module:` as a path: the type text always said the id; validation resolved a path too, so the gate and `module show` (which compare ids) skipped such a part, a fail-open hole. No place in the kit accepts a path for this field by design, so the rule is now "the id": `module` on a part that resolves to a module but is not that module's id is an ACF016 error with a message naming the id; an id that resolves to nothing stays ACF018. Gate, `module show` and the prompt keep matching by id, now through one helper `views.parts_of`.
- Decision, `## Unknown` required on a part: an optional section misspelt `## Unkown` hid a blocking unknown from the gate, the rollup and the prompt. Both `Known` and `Unknown` are now required on a part (a lone `none` allowed), so the typo is ACF005. The `optional_sections` key had no other user, so it was removed from `types.yaml`, `knowledge_rules` and `ackit types --markdown`. This supersedes the text of the entry "how T-035 declares the part sections" (past entries stay as written) and the "optional Unknown" in the F-007 design; ADR-0034 (still proposed), SPEC, DOC-TYPES, the part templates (they already carried the heading) and tests are updated.
- Role prompt: "Module context" now lists the unknowns of a module's parts with the module's own, blocking first, naming the part file. The collection is `views.scope_unknowns`, which `module show`, the start gate and the prompt all call (one owner). Every module and sub-module the prompt prints gets its own parts' unknowns, so the depth is the prompt's existing sub-module depth.
- ADOPTION section 10: steps 1 and 4 say a part needs `## Known` (source and `@`, or `none`) and `## Unknown` (or `none`); step 6 no longer calls ACF003 an error (it is a warning).
- Counts and references: "nine part templates" is eight (CHANGELOG, T-035 Known); T-035 acceptance says `--with-sub`; the `knowledge_rules` line reference is current.
- Not changed: findings 11 to 14 (info, no action); the F-007 design text still says "optional `## Unknown`", left as the record of the plan.

## 2026-12-01 - decision: how T-035 declares the part sections

The plan said "add them where the required sections per type are declared". A part needs `Known` required and `Unknown` optional, which the one `sections` list cannot say, so `types.yaml` gains an `optional_sections` key (used by `module-part` only); `knowledge_rules` reads both lists and `ackit types --markdown` prints an "Optional sections" line. The `changes` part also gets `## Known` and `## Unknown`, placed after its entries; ACF048 reads only date-led headings, so they are not entries. In `module show` the rollup is sorted blocking first (a stable sort), each line carries `document` and `part` (JSON keys added, none removed; the text line ends with the document in parentheses). The start gate names the part file in its failure detail. The task's Unknown (depth for parts of sub-modules) is answered in its Known: parts are read from the same module-id set as the sub-modules.

## 2026-12-01 - correction: two plan lines that the build showed were wrong

The signed-off plan (F-007, Plan) is left as written; these replace two of its lines. Step 2 says `path_exclude` is read
"wherever the module's paths are read (`module show`, the history tool)": the history tool does not read a module's
`path` at all (it dates a document's own file), so `path_exclude` is read by the ACF029 check and `module show` only
(T-036 Limitations; REV-T-036-039 finding 4). Step 5 says to regenerate the examples so `generated.by` reads 2.0.0:
the examples carry `ackit/0.1.0`, which no rule ties to the package version, so they were not regenerated (T-039;
REV-T-036-039 finding 5).

## 2026-12-01 - finding: review of T-036 to T-039

REV-T-036-039 approved with minor findings. Fixed before closing: the `path_exclude` check now refuses Windows forms
(`\` separators, drive letters, UNC), `~`, surrounding spaces, control characters and duplicates, and SPEC, ADR-0035
and the template say so (finding 1, 12 new test values); the package description says ACF 2.0 (finding 2); the
integration guide's title and description no longer carry the product name, so the generated index does not either
(finding 3); the CHANGELOG names ADR-0035 (finding 8). Not changed: evidence `generated.at` stamps rounded later than
the `in-review` move (finding 6, cosmetic), and no unknown-field rule for `path_exclude` on other types (finding 7,
the kit has no unknown-field rule for any field).

## 2026-12-01 - note: journal started

Created for F-007.
