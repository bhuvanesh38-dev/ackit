---
type: test-evidence
title: 'Evidence for T-040: migration rehearsal, adopter-D'
item: T-040
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T09:30:00Z'
---

## Commands

All on a copy (`cp -a`) of the bundle, made at the start; the original was not written. `<copy of adopter-D>` below; `ackit` is the 2.0.0 working copy of the kit.

```bash
ackit validate <copy of adopter-D> --strict          # before
ackit migrate --bundle <copy of adopter-D> --dry-run
ackit migrate --bundle <copy of adopter-D>
ackit index --bundle <copy of adopter-D> --write
ackit validate <copy of adopter-D> --strict          # after migrate
ackit board --bundle <copy of adopter-D>
ackit board --bundle <copy of adopter-D> --mode done --last month --group-by category
ackit migrate --bundle <copy of adopter-D>           # second run: nothing to migrate
# then the manual steps below, then validate --strict again (exit 1 while a warning is left: `--strict` fails on warnings)
```

## Results

- `acf_version` before: 1.4. `migrate` took it directly (no intermediate step).
- Before: `96 documents: 96 error(s), 2 warning(s)`; findings: ACF003 warn x1, ACF005 error x95, ACF008 warn x1, ACF014 error x1.
- Dry run: `ACF 1.4 -> 2.0, 40 change(s)`; epics converted 1, features with `epic` turned into `tracker_refs` 10, modules `Responsibility` to `Scope` 14, documents given empty `Known`/`Unknown`/`Limitations` headings 27, files with links rewritten 1. The real run matched the dry run, exit 0 (nothing left for a person in the report).
- After migrate and `index --write`: `96 documents: 1 error(s), 3 warning(s)`; findings: ACF008 warn x1, ACF025 warn x2, ACF053 error x1.
- After the manual steps: `96 documents: 0 error(s), 1 warning(s)`; findings: ACF008 warn x1.
- Second `migrate`: "already at ACF 2.0; nothing to migrate", exit 0. `index --write` after `migrate` changed only `index.md` (the entries of moved epics) or nothing.
- `board`: exit 0, undated: 20 (entries of the moved bundle are plain strings, so a board counts them as undated until `--history-dates` dates them). `module show` on all 14 modules: exit 0 each.

## Manual steps

Step 1 and 6: one task in `in-review` with empty `Limitations` (ACF053 error, ACF025 warning x2): applied on the copy as for adopter-B. ACF008 x1 (link to a missing file, present before the move): step 7, not applied.

## Kit fixes

One, found on this bundle's epics: the `description` that `migrate` writes into a converted epic took only the first physical line of the Goal, so a hard-wrapped Goal gave a description that stopped mid-sentence. It now joins the first paragraph. Test: `test_epic_description_joins_a_hard_wrapped_first_paragraph` in `tests/test_migrate.py`. Details in `EV-T-040-migration-rehearsals`.

## Coverage

The copy has no git history, so `tools/history-from-git.py` and `--history-dates` were not run here; history entries stay plain strings (shown "undated" on a board). The real migration is F-007 plan step 11, on the owner's word.
