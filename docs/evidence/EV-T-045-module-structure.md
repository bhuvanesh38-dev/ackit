---
type: test-evidence
title: 'Evidence for T-045: module structure'
status: final
item: T-045
result: pass
generated:
  by: ackit/2.0.0
  at: '2026-12-01T12:40:02Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
.venv/bin/ackit validate examples/small/context --strict
.venv/bin/ackit validate examples/large/context --strict
.venv/bin/ackit validate <local pilot bundle> --strict          # the two pilot module sets, kept outside the repository
.venv/bin/python -m build --outdir <dist>                         # wheel and source package; wheel contents compared with src/ackit
grep -rliP -f <terms file> <unpacked wheel> <unpacked source package>
docker run python:3.12-slim / python:3.13-slim: install the wheel, smoke script, full suite   # tests/smoke/run-all.sh
```

## Results

- Full suite: 1049 passed, 1 skipped (`tests/test_module_structure.py`: the boundary rule ACF056, the parts map ACF057, `ackit new module-part` keeping the map (a reworded entry is not added twice, line endings kept), the one definition of each part printed by the templates, SPEC, DOC-TYPES and `module show`, and the one-file module template without a map; `test_validate.py` has a firing case for each new rule).
- `docs` 250 documents, small example 16, large example 27 (the `payments` module is now a folder module with `flows` and `interfaces` parts), the local pilot bundle 45: each 0 errors, 0 warnings.
- Pilots: 6 module files and 30 part files rewritten; every module opens with its intro and a parts map, every part with its boundary; facts moved, not dropped (independent spot-check of three modules).
- Wheel `ackit-2.0.0-py3-none-any.whl` sha256 `8c4542187c0ecb27ec1aad18c22624b3dc2c5e7c2cbd810635b0d927365505f6`, contents equal to `src/ackit`; source package sha256 `b16a3e522011a5639506f2e74393a145eb7a5de67d450e804cf2c86403a27714`; leakage terms: 0 files and 0 paths in either.
- Containers on that wheel: Python 3.12.16 and 3.13.18, smoke `SMOKE OK: 170 commands`, suite 1049 passed, 1 skipped on each.
- Review: REV-T-045-module-structure, approve; minor findings 2 and 4 fixed, the rest accepted with reasons.

## Coverage

Covered: the new rules, the scaffolding, the views and the generated reference, the shipped examples and the pilots. Not covered: an adopter bundle written with 2.0 before this change (none exists; 2.0 is not released); the length of an intro, which the kit does not judge (the pilot intros are 80 to 140 words).
