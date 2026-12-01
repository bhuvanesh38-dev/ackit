---
type: test-evidence
title: 'Evidence for T-040: migration rehearsals on eight bundles'
item: T-040
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T09:40:00Z'
---

## Commands

Each bundle was copied (`cp -a`) to a scratch folder and everything ran on the copy, with the 2.0.0 working copy of the kit. Per copy: `ackit validate <copy> --strict`, `ackit migrate --bundle <copy> --dry-run`, `ackit migrate --bundle <copy>`, `ackit index --bundle <copy> --write`, `ackit validate <copy> --strict`, `ackit board --bundle <copy>`, `ackit module show <id> --bundle <copy>` for every module, a second `ackit migrate`, then the manual steps of `docs/ADOPTION.md` section 10 and `validate --strict` once more. Originals: `git status --porcelain | wc -l` and `git rev-parse HEAD` of the repository holding each bundle, plus a hash of every file of each bundle, taken before and after: identical (below).

## Results

Acceptance goal: each copy reaches strict 0 errors, or each remaining error has a section 10 step. "After migrate" is after `migrate` and `index --write`, before any manual step; "after steps" is after the manual steps (warnings left carry a step 7).

| Label | ACF before | Before | Dry run | After migrate | After steps | Section 10 steps used | Result |
|---|---|---|---|---|---|---|---|
| adopter-A | 1.4 | 163 docs, 71 errors, 3 warnings | 10 change(s) | 0 errors, 0 warnings | 0 errors, 0 warnings | none | pass |
| adopter-B | 1.3 | 93 docs, 97 errors, 15 warnings | 41 change(s) | 11 errors, 36 warnings | 0 errors, 14 warnings | 1, 6 (11 tasks: Limitations/Known/Unknown); 7 (ACF045) | pass |
| adopter-C | 1.4 | 27 docs, 1 errors, 0 warnings | 1 change(s) | 0 errors, 0 warnings | 0 errors, 0 warnings | none | pass |
| adopter-D | 1.4 | 96 docs, 96 errors, 2 warnings | 40 change(s) | 1 errors, 3 warnings | 0 errors, 1 warnings | 1, 6 (1 task); 7 (ACF008) | pass |
| adopter-E | 1.4 | 99 docs, 102 errors, 2 warnings | 42 change(s) | 1 errors, 3 warnings | 0 errors, 1 warnings | 1, 6 (1 task); 7 (ACF008) | pass |
| adopter-F | 1.3 | 35 docs, 2 errors, 4 warnings | 1 change(s) | 1 errors, 4 warnings | 0 errors, 4 warnings | 3, 6 (status maps); 7 (ACF008) | pass |
| adopter-G | 1.4 | 155 docs, 71 errors, 3 warnings | 10 change(s) | 0 errors, 0 warnings | 0 errors, 0 warnings | none | pass |
| adopter-H | 1.1 | 13 docs, 1 errors, 1 warnings | 1 change(s) | 0 errors, 1 warnings | 0 errors, 1 warnings | 7 (ACF008) | pass |

- `migrate` takes a 1.1 bundle (adopter-H) and 1.3 bundles (adopter-B, adopter-F) directly; no intermediate step was needed. Version spread: 1.4 x5 (A, C, D, E, G), 1.3 x2 (B, F), 1.1 x1 (H).
- Everything `migrate` did matched its dry run; every run exited 0 and a second run on each copy printed "already at ACF 2.0; nothing to migrate" (exit 0). `board` and every `module show` (14 modules each in adopter-D and adopter-E; the other six have no `modules/` folder) exited 0. Boards show moves as "undated" because the copies carry no git history (`--history-dates` not run).
- Errors left after `migrate`, all bundle-side and each covered by a step: ACF053 x11 (adopter-B), x1 (adopter-D), x1 (adopter-E): an open task with empty `Limitations` (step 1); ACF046 x1 (adopter-F): a replaced `work` status set without `category`/`evidence` (step 3). Warnings left: ACF025 (empty `Known`/`Unknown`, step 1), ACF045 x14 (adopter-B) and ACF008 (adopter-D x1, E x1, F x4, H x1), all present before the move (step 7). `--strict` exits 1 while a warning is left, so adopter-B, D, E, F and H need step 7 to reach exit 0; the acceptance goal (0 errors) is met.
- ACF005 (96, 95, 101 and 69 per bundle), ACF054 and ACF003 went away with `migrate` alone.

## Kit fixes

One kit defect, in `src/ackit/migrate.py` (`description_from`): the `description` written into a converted epic came from the first physical line of its Goal, so a hard-wrapped Goal gave a description cut mid-sentence (several real epics ended on a comma). It now joins the first paragraph (stops at a blank line, a list, a table, a quote, a heading, a comment or a fence). Test: `test_epic_description_joins_a_hard_wrapped_first_paragraph` in `tests/test_migrate.py`. No other validator or migrate defect showed up on the eight bundles. After the fix all eight were re-run from fresh copies; the numbers above are from that run.

## Docs

`docs/ADOPTION.md` section 10 gained steps 6 (what the rehearsal found: errors left after `migrate`) and 7 (warnings that predate the move, and how to clear them).

## Originals unchanged

Before and after the rehearsals, in each repository that holds a bundle: `git status --porcelain | wc -l` and `git rev-parse HEAD` were identical for all eight (two repositories carried uncommitted changes of their own, the same count before and after; the bundle path of one of them showed none), and a hash over every file of each bundle (outside `.git`) was identical for all eight. Nothing was written to an original: migrate, index and the manual steps ran on copies only.

## Kit checks after the fix

- `pytest -q` in the working copy: 925 passed, 1 skipped, 2 failed in 341.76s. The two failures were `test_examples.py::test_shipped_bundles_validate_strict[docs]` (the new evidence files were not yet listed in `docs/index.md`: ACF024; fixed with `ackit index --bundle docs --write`, re-run green) and `test_review_fixes_round4.py::test_kit_bundle_closed_items_are_exempt_and_f004_draft_is_dated_after_the_file_existed`, which fails without any T-040 change: it treats only F-006 work as closed after the migration, and T-036 to T-039 (feature F-007) are closed after it too, so they are not exempt. That test needs F-007 added to its `f006` helper; it is not changed here.
- `ackit validate docs --strict`: 240 documents, 0 errors, 0 warnings. `examples/small/context` and `examples/large/context` strict: 0 errors, 0 warnings.

## Coverage

Copies only; the real migrations are F-007 plan step 11. `tools/history-from-git.py` and `--history-dates` were not exercised (the copies have no git history). The manual steps on the copies used rehearsal wording (`none known`, `none`); a person writes the real bullets.

## Note 2026-12-01: fixes after REV-T-035-040

Correction: the line "ACF005 (96, 95, 101 and 69 per bundle), ACF054 and ACF003 went away with `migrate` alone" is right about the outcome, but ACF003 is a warning, not an error (every raw output shows `WARN ACF003`); the errors that went away were ACF005, ACF014 and ACF054. `docs/ADOPTION.md` section 10 step 6 now says so. `description_from` was fixed further (a `*`/`**` start is prose, a leading fenced block and multi-line HTML comments are skipped, a numbered list ends the paragraph, the text is cut at 200 characters on a word boundary), so the "Kit fixes" paragraph above lists only its first stage. Rerun on 2026-12-01: full suite 985 passed, 1 skipped (393 s); `validate docs --strict` 242 documents, 0 errors, 0 warnings; both examples strict 0 and 0.
