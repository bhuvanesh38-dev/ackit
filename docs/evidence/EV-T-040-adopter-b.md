---
type: test-evidence
title: 'Evidence for T-040: migration rehearsal, adopter-B'
item: T-040
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T09:30:00Z'
---

## Commands

All on a copy (`cp -a`) of the bundle, made at the start; the original was not written. `<copy of adopter-B>` below; `ackit` is the 2.0.0 working copy of the kit.

```bash
ackit validate <copy of adopter-B> --strict          # before
ackit migrate --bundle <copy of adopter-B> --dry-run
ackit migrate --bundle <copy of adopter-B>
ackit index --bundle <copy of adopter-B> --write
ackit validate <copy of adopter-B> --strict          # after migrate
ackit board --bundle <copy of adopter-B>
ackit board --bundle <copy of adopter-B> --mode done --last month --group-by category
ackit migrate --bundle <copy of adopter-B>           # second run: nothing to migrate
# then the manual steps below, then validate --strict again (exit 1 while a warning is left: `--strict` fails on warnings)
```

## Results

- `acf_version` before: 1.3. `migrate` took it directly (no intermediate step).
- Before: `93 documents: 97 error(s), 15 warning(s)`; findings: ACF003 warn x1, ACF005 error x96, ACF014 error x1, ACF045 warn x14.
- Dry run: `ACF 1.3 -> 2.0, 41 change(s)`; epics converted 1, features with `epic` turned into `tracker_refs` 5, modules `Responsibility` to `Scope` 0, documents given empty `Known`/`Unknown`/`Limitations` headings 31, files with links rewritten 3. The real run matched the dry run, exit 0 (nothing left for a person in the report).
- After migrate and `index --write`: `93 documents: 11 error(s), 36 warning(s)`; findings: ACF025 warn x22, ACF045 warn x14, ACF053 error x11.
- After the manual steps: `93 documents: 0 error(s), 14 warning(s)`; findings: ACF045 warn x14.
- Second `migrate`: "already at ACF 2.0; nothing to migrate", exit 0. `index --write` after `migrate` changed only `index.md` (the entries of moved epics) or nothing.
- `board`: exit 0, undated: 42 (entries of the moved bundle are plain strings, so a board counts them as undated until `--history-dates` dates them). no `modules/` folder in this bundle, so `module show` has nothing to show.

## Manual steps

Step 1 and 6: 11 tasks in `in-progress` or `in-review` had empty `Limitations` (ACF053, error) and empty `Known` and `Unknown` (ACF025, warning x22): applied on the copy with `none known` under `Limitations` and `none` under `Known` and `Unknown` (rehearsal wording; a person writes the real bullets). ACF045 x14 (session heading shape, warning, present before the move): step 7, not applied.

## Kit fixes

One, found on this bundle's epics: the `description` that `migrate` writes into a converted epic took only the first physical line of the Goal, so a hard-wrapped Goal gave a description that stopped mid-sentence. It now joins the first paragraph. Test: `test_epic_description_joins_a_hard_wrapped_first_paragraph` in `tests/test_migrate.py`. Details in `EV-T-040-migration-rehearsals`.

## Coverage

The copy has no git history, so `tools/history-from-git.py` and `--history-dates` were not run here; history entries stay plain strings (shown "undated" on a board). The real migration is F-007 plan step 11, on the owner's word.
