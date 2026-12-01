---
type: test-evidence
title: 'Evidence for T-044: private names removed and the documents reworded'
item: T-044
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T11:40:00Z'
---

## Commands

`<terms file>` is the local, git-ignored `tests/.leakage-terms` (one case-insensitive regex per line; it holds the private names). It has no exception pattern. Before = the tree just before T-044 (restore point 15); after = the tree at restore point 18.

```bash
grep -rniP -f <terms file> --exclude-dir=.git --exclude-dir=.local --exclude-dir=.venv . | grep -v leakage-terms   # contents: expect none
find . -path ./.git -prune -o -path ./.local -prune -o -path ./.venv -prune -o -print | grep -iP -f <terms file>    # paths: expect none
# frontmatter of every document before and after, compared (awk between the first two `---` lines)
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
.venv/bin/ackit validate examples/small/context --strict
.venv/bin/ackit validate examples/large/context --strict
.venv/bin/python -m pytest -q
```

## Results

- Before: 64 files held a line with a private name (count of files with a hit, run over the before tree). After: no hit in any file's contents or path.
- More than 100 files differ from the before tree. The work was a rewording, not a rename: passages that existed only because of a private tool were removed (its story, comparisons with it, peer notes, adoption-order lists, private paths and task ids), and each affected document now reads as the kit's own account for any adopter; a generic subject stays only where a fact would lose its subject. The independent review (`REV-T-044-remove-and-reword`) counts removed, reworded and renamed-only changes.
- The integration guide is removed; its generic content (gate calls, what a tool writes, the stable contract, suggested agent, work tracking, what 2.0 changes for a 1.x tool) is ADOPTION section 11, and every link points there. Product-specific sections (one tool's modes, template files and migration) were dropped. `tests/test_release_text.py` checks the guide is gone and section 11 exists.
- Frontmatter: the only changes are nine `generated.by` values from an actor named after the tracker product to `agent/claude` (ADR-0015 to ADR-0020, EV-T-001, EV-T-002, REV-T-001), six titles and one description that named an adopter's store or its check count (EV-F-002-migration-rehearsal, EV-T-010, EV-T-017, REV-T-010, T-005, T-010; the F-003 description), the kit's own former name in eight titles, and T-044's own fields. No `at:`, id, status or sign-off changed.
- Records the first pass had damaged were put right: the T-039 recorded command is a search with the terms file, with its count; three reviews give "the private product name" with their counts; the owner's quote in the F-006 journal is reported speech without the name.
- README and the adopters README no longer describe adopter folders this repository does not ship.
- A second round, after the first independent review asked for changes, removed what still told one private story with only a word changed: a comparison with one tool's adapter internals (T-003), a private class and config key (EV-T-005), a private codebase's history (F-006 analysis and journal, ADR-0029), the detailed account of one gate script (the F-003 set, T-010 to T-017 and their evidence and reviews) and of one support tool (the F-004 set), and the counts that identify a private store (gate check counts, file counts, commit counts, branch counts). Numbers about the kit itself (test counts, ids, dates of kit decisions, review hit counts) stay. References to adopter files this repository does not ship now say so.
- Not about names, made in the same tree: README, SPEC and CHANGELOG say ADR-0022 to ADR-0035 are all accepted, and `tests/test_parts_knowledge.py` expects ADR-0034 `accepted` (the owner accepted it on 2026-12-01).
- `docs` 247 documents, 0 errors, 0 warnings; both examples 0/0; full suite 1026 passed, 1 skipped.

## Coverage

Covered: every file outside `.git`, `.local` and `.venv`, contents and paths. Not covered: the public history, which still holds the old commit until it is replaced at release (owner decision, a separate force-push); the leakage list is local and git-ignored, so a fresh clone does not run it.
