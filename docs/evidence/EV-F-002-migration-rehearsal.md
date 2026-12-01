---
type: test-evidence
title: 'Evidence for F-002: migration rehearsal on a copy of an adopter store'
item: F-002
result: partial
status: final
generated:
  by: ackit-dev/agent
  at: '2026-11-23T09:00:00Z'
---

## Commands

```bash
# a throwaway copy outside every repository; the live store is only read; personal folders and tool folders are left out
cp -rL <store>/<project> /tmp/mig/src && rm -rf /tmp/mig/src/developers /tmp/mig/src/.git
.venv/bin/ackit import /tmp/mig/src --mapping <the adopter overlay's mapping.yaml> --dest /tmp/mig/bundle
.venv/bin/ackit validate /tmp/mig/bundle --json
```

## Results

First run: many files mapped, with 100 errors and 922 warnings. Three kit-side causes were found and fixed: every file of a feature folder was imported as its own feature (99 file-name errors), feature files were not named after their id (3 errors), and relative links did not follow moved files. After the fixes: **1 error and 142 warnings**.

- The one error is ACF013: the entry file is over the budget of 150 lines after import (the source entry plus the section stubs the import adds). Cutting the entry file is a content change in the source store, not a kit change.
- The 142 warnings are ACF008 links that point outside the imported folder (to other repository folders and scripts). The kit cannot repair those.
- Consumer paths: the entry file stays `AGENTS.md` and the rules folder `rules/` with the same file names (a listing of both sides is identical). The links under the code clones are unchanged by construction: `consumer_layout` names them and `ackit link --check` verifies them; the adopter's installer creates them.
- Not converted: a feature folder's stage files (analysis, frs, tdd, test-plan, implementation, journal) are imported as `reference` documents under `reference/features/`, not as a large feature with stage documents. The adopter overlay's stage mapping states the intended mapping; the conversion is not implemented.

## Coverage

Epic criteria after this run: validation clean on a migrated copy: **not met** (1 error, 142 warnings, for the reasons above); entry at 150 lines or fewer: **not met** (store content); characters loaded for a typical task against the baseline: **not measured**; paths Claude Code reads unchanged: **met for the entry file and rules folder** (list identical), links verified by `link --check` on a real clone only when the adopter's installer has run. Nothing in the live store or any code repository was changed.
