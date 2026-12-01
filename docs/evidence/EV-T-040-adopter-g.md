---
type: test-evidence
title: 'Evidence for T-040: migration rehearsal, adopter-G'
item: T-040
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T09:30:00Z'
---

## Commands

All on a copy (`cp -a`) of the bundle, made at the start; the original was not written. `<copy of adopter-G>` below; `ackit` is the 2.0.0 working copy of the kit.

```bash
ackit validate <copy of adopter-G> --strict          # before
ackit migrate --bundle <copy of adopter-G> --dry-run
ackit migrate --bundle <copy of adopter-G>
ackit index --bundle <copy of adopter-G> --write
ackit validate <copy of adopter-G> --strict          # after migrate
ackit board --bundle <copy of adopter-G>
ackit board --bundle <copy of adopter-G> --mode done --last month --group-by category
ackit migrate --bundle <copy of adopter-G>           # second run: nothing to migrate
# then the manual steps below, then validate --strict again (exit 1 while a warning is left: `--strict` fails on warnings)
```

## Results

- `acf_version` before: 1.4. `migrate` took it directly (no intermediate step).
- Before: `155 documents: 71 error(s), 3 warning(s)`; findings: ACF003 warn x3, ACF005 error x69, ACF014 error x1, ACF054 error x1.
- Dry run: `ACF 1.4 -> 2.0, 10 change(s)`; epics converted 3, features with `epic` turned into `tracker_refs` 5, modules `Responsibility` to `Scope` 0, documents given empty `Known`/`Unknown`/`Limitations` headings 1, files with links rewritten 0. The real run matched the dry run, exit 0 (nothing left for a person in the report).
- After migrate and `index --write`: `155 documents: 0 error(s), 0 warning(s)`; findings: none.
- After the manual steps: `155 documents: 0 error(s), 0 warning(s)`; findings: none.
- Second `migrate`: "already at ACF 2.0; nothing to migrate", exit 0. `index --write` after `migrate` changed only `index.md` (the entries of moved epics) or nothing.
- `board`: exit 0, undated: 26 (entries of the moved bundle are plain strings, so a board counts them as undated until `--history-dates` dates them). no `modules/` folder in this bundle, so `module show` has nothing to show.

## Manual steps

none

## Kit fixes

One, found on this bundle's epics: the `description` that `migrate` writes into a converted epic took only the first physical line of the Goal, so a hard-wrapped Goal gave a description that stopped mid-sentence. It now joins the first paragraph. Test: `test_epic_description_joins_a_hard_wrapped_first_paragraph` in `tests/test_migrate.py`. Details in `EV-T-040-migration-rehearsals`.

## Coverage

The copy has no git history, so `tools/history-from-git.py` and `--history-dates` were not run here; history entries stay plain strings (shown "undated" on a board). The real migration is F-007 plan step 11, on the owner's word.
