---
type: test-evidence
title: 'Evidence for T-042: two local pilot module sets against the final template'
item: T-042
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T10:30:00Z'
---

## Commands

Run on a scratch bundle built around the pilot sets (module folders copied under its `modules/`; a minimal `ackit.yaml`, `index.md` and `AGENTS.md`; minimal issue documents created with `ackit new issue`). The content is private and git-ignored, so only counts are recorded here. Pilot A is a single module with 8 parts; pilot B is a tree of 1 parent and 4 children with 22 parts.

```bash
ackit validate <local pilot bundle> --strict          # before, on the pilots as written for the 1.4 template
ackit index --bundle <local pilot bundle> --write
ackit validate <local pilot bundle> --strict          # after
ackit module show <pilot B parent id> --with-sub --bundle <local pilot bundle>
ackit module show <pilot A id> --bundle <local pilot bundle>
```

## Results

- Size: 6 modules, 30 parts, 36 pilot documents; 8 issue documents and 1 entry file added as scaffold (45 documents in the bundle).
- Errors before: pilot A 17 (ACF005 x16, ACF050 x1), pilot B 45 (ACF005 x44, ACF050 x1); scaffold 1 (ACF028). ACF005 was a missing `Known` or `Unknown` section on every part; ACF050 was prose in a module's `Known`.
- Errors after: 0 for both pilots and for the bundle; warnings 0.
- `module.md` `Known` bullets before: 86. After: 6 stay at module level, 70 moved to a part's `Known`, 5 moved to a `## Tests` list, 5 retired (3 duplicates, 2 replaced by one corrected bullet in a part). 25 further bullets were lifted from part bodies into part `Known` lists.
- `Unknown` bullets before: 38 (module level). After: 42 in all documents, of which 3 blocking; 2 stay at module level, 35 were moved to parts, 1 retired as a duplicate, 5 were added.
- Parts with `Known: none`: 8; parts or modules with `Unknown: none`: 12.
- `path_exclude` added to 2 modules; `path` turned into a list on 1; `## Tests` added to 6 modules (18 paths, all checked to exist); `## Doc disagreements` in 4 parts with 19 entries, each linked to one of 8 local issue documents.
- Rollup: the subtree `module show` of pilot B lists the 2 blocking unknowns first (each in a part of a different child), then 31 non-blocking, each with its part file; the issues linked to the tree are listed. Pilot A lists its 1 blocking unknown (in a part) first.

## Coverage

Content checks (facts re-read against the code) were done for the facts that moved and looked stale; 2 corrections were made (a test count and a mentions count that two documents stated differently). Not covered: no fact was re-verified that did not move. Friction found in the template is recorded in the task's Limitations.

## Note 2026-12-01: recheck after T-045 and the release-review fix (a new note; the figures above are as written)

The pilots were rewritten for the module structure of T-045 (each part has `## Boundary`; each folder module has a `## Parts` map). Rechecked on the final tree: `ackit validate <local pilot bundle> --strict` gives 45 documents, 0 errors, 0 warnings; 6 modules and 30 parts as above; `ackit module show <pilot B parent id> --with-sub` exits 0 and lists the 2 blocking unknowns; `ackit module show <pilot A id>` exits 0. `.local/` is ignored by git and no file under it is tracked (`git ls-files .local` is empty).
