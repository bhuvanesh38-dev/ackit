---
type: test-evidence
title: 'Evidence for T-041: clean install and smoke test in containers'
item: T-041
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T10:00:00Z'
---

## Commands

```bash
.venv/bin/python -m build --outdir /tmp/t041-dist
sha256sum /tmp/t041-dist/*
unzip -l /tmp/t041-dist/ackit-2.0.0-py3-none-any.whl
# guard, run from /tmp
PATH=<wheel venv>/bin PYTHONPATH=<repo>/src bash <repo>/tests/smoke/run-all.sh
PATH=<repo>/.venv/bin bash <repo>/tests/smoke/run-all.sh           # editable install
# one container per image; the repo is mounted read-only at /src, the dist dir at /dist
docker run --rm -v <repo>:/src:ro -v /tmp/t041-dist:/dist:ro -v run.sh:/run.sh:ro python:3.12-slim bash /run.sh
docker run --rm -v <repo>:/src:ro -v /tmp/t041-dist:/dist:ro -v run.sh:/run.sh:ro python:3.13-slim bash /run.sh
```

`run.sh` in each container: `pip install /dist/*.whl pytest`; copy the repo to `/work` without `src/`, `.git`, `.venv`, `.local`; from `/tmp` run `bash /work/tests/smoke/run-all.sh /work`; install `git` with apt (the history tests need it); copy the installed package's own files to `/work/src/ackit` (see Coverage); from `/work` run `python -m pytest -q -rfs`.

## Results

```
wheel  ackit-2.0.0-py3-none-any.whl  sha256 a17d26111135e28c40d9a64d4130359c21da411e28b11fc42fe7d5cbc2403b1e  (157 files, 124 under ackit/data/)
sdist  ackit-2.0.0.tar.gz            sha256 dce69b8ecc0174061e158c2d3694f1d3e9b90aff8ef11c2409a15ee0081837be  (not unpacked; 151 entries under src/ackit/data/ in its listing, folders included)
wheel vs src/ackit: diff -rq silent (same files and bytes); data files on disk 124, in the wheel 124

guard, PYTHONPATH=<repo>/src with the wheel venv: exit 3
  FAIL: ackit is imported from <repo>/src/ackit/__init__.py, not from a site-packages directory.
guard, editable install (.venv): exit 3, same message
smoke on the wheel venv, host (python 3.14): SMOKE OK: 165 commands

python:3.12-slim  python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016  (Python 3.12.16)
  ackit imported from /usr/local/lib/python3.12/site-packages/ackit/__init__.py
  smoke: SMOKE OK: 165 commands (examples/small 16 documents 0/0, examples/large 25 documents 0/0, strict)
  suite: 985 passed, 1 skipped in 410 s (skipped: tests/test_guard_baseline.py:139, no extra bundle configured)

python:3.13-slim  python@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7  (Python 3.13.18)
  ackit imported from /usr/local/lib/python3.13/site-packages/ackit/__init__.py
  smoke: SMOKE OK: 165 commands (examples/small 16 documents 0/0, examples/large 25 documents 0/0, strict)
  suite: 985 passed, 1 skipped in 383 s (same skip)
```

The wheel has all 34 template files, 11 role folders (each with `role.yaml`, `rules.md`, `checklist.md`, `outputs.md`, `prompt-guide.md`, `prompt.md.j2`) with `_base.md.j2`, and `ackit/data/types.yaml`. No packaging change was needed; `pyproject.toml` and the CHANGELOG are untouched.

## Coverage

Covered by `tests/smoke/run-all.sh` (165 exit-code checks per run): `init`; `validate` (strict, `--json`, on an incomplete bundle exit 1, on a clean bundle exit 0); `types` and `types --markdown`; `rules`; `role` (`list`, `list --json`, `check`, `path`, `new`); `ackit new` for all 27 types (28 documents with the large-feature and stage cases; module-part needs `--set part=` and `--set module=`; entry and workflow need `--set commands={build, lint, test}`; feature-stage needs `--set feature=` and `--set stage=`); `ackit prompt` for all 11 roles, plus `--part` and `--explain`; `index` and `index --write`; `board` and `backlog` (text and JSON); `module show` (with `--with-sub`, JSON); `task for-branch` (exit 1 when none); `link --check`; `checks run`; `ids assign`; `check --gate start` and `--gate handoff` (a draft task correctly exits 1); `status` (an illegal move exits 1, a legal move exits 0); `verify` with an `agent/` actor; `migrate --dry-run` (text and JSON); `export --okf` and `import --okf` (dry run and real). On copies of both examples: `validate --strict` (0 errors, 0 warnings), `index`, `board`, `backlog`, `migrate --dry-run`, `export`, `role list`, `prompt` for every role, and `ackit new` for every type that fits. The script also fails on any traceback in output.

Not covered: `branch resolve` (needs an environment registry and branch policy; `tests/test_acf13_branches.py` covers it and runs against the wheel); `import <store>` with a mapping file (the OKF round trip covers the import code path); `verify` with a `human:` actor (never written by an agent); macOS, Windows, alpine, Python 3.14 in a container (the host run used 3.14).

Suite against the wheel: `src/` is not copied to the container and not on `sys.path` (checked in the container: `ackit.__file__` is under `site-packages`). Four tests read files at `src/ackit/...` (data files and `registry.py`) and fail without them (first run: 946 passed, 4 failed, 9 skipped). The container copies the installed package's own files to `/work/src/ackit` so those tests read what the wheel ships. No test file was changed. `git` was missing from the slim images, so nine history tests were skipped in that first run; `apt-get install git` removes the skip.

Findings from the smoke run, not fixed here (outside this task's files):
- `ackit new entry` and `ackit new workflow` raise a Jinja traceback (`'commands' is undefined`, and `'str object' has no attribute 'items'`) when `--set commands=...` is not given. With `--set 'commands={build: b, lint: l, test: t}'` they work.
- `ackit import --okf <dir> --dest <new> --dry-run` writes the destination folder (the next real import into it then fails with "is not empty").

## Note 2026-12-01: first container run discarded

A first pair of runs used a wheel built at 14:55; the working tree changed after that (migrate, parts, role tests) and 18 and 20 tests failed against the older wheel (3.12 runs). The wheel was rebuilt from the current tree (hash above), diffed against `src/ackit` (identical), and both containers were rerun; the figures above are from the rerun. Evidence is valid for the tree as of that rebuild; any later change to `src/` needs a new wheel.

## Note 2026-12-01: rerun after the smoke-finding fixes (a new note; the figures above are as written)

The two defects this run found (`ackit new entry|workflow` without `commands`, and `import --okf --dry-run` writing the destination) were fixed with `tests/test_smoke_findings.py` (4 tests; the entry test fails without the fix). The wheel was rebuilt from the tree (sha256 `7c9c9306bfbe1a8f15207266745a75e4f947d44c2232aef95a6c98d8a93763d4`; unpacked `ackit/` is identical to `src/ackit/`) and both containers re-run with the same container script: `python:3.12-slim` (Python 3.12.16) `SMOKE OK: 165 commands`, 989 passed, 1 skipped; `python:3.13-slim` (Python 3.13.18) `SMOKE OK: 165 commands`, 989 passed, 1 skipped.

## Note 2026-12-01: smoke script change after the final review (a new note; the figures above are as written)

`tests/smoke/run-all.sh` now creates `entry` and `workflow` documents with no `--set commands`, so it exercises the fix of the first smoke finding instead of avoiding it. The script has not been rerun in the containers since this change; a rerun on the final wheel is due before the tag.

## Note 2026-12-01: rerun on the final tree after T-044 and T-045 (a new note; the figures above are as written)

Wheel sha256 `8c4542187c0ecb27ec1aad18c22624b3dc2c5e7c2cbd810635b0d927365505f6`, its contents equal to `src/ackit`; the source package and the wheel hold no leakage term in contents or paths. In `python:3.12-slim` (3.12.16) and `python:3.13-slim` (3.13.18): `SMOKE OK: 170 commands` (the script now creates `entry` and `workflow` without `--set commands`, and folder modules), and the full suite 1049 passed, 1 skipped on each.

## Note 2026-12-01: rerun after the final release review (a new note; the figures above are as written)

Rebuilt after ADR-0036 was accepted, the SPEC notes N2 and N4 were added and release-review finding 2 was fixed (`ackit new module` refuses an id the bundle has). Wheel sha256 `c4c06e29f34521478da65a2041792417fc6660ceacbee783f9112a2772a9cff3`, source package sha256 `b15782e55f1dc2deda4a1d0c80cb64da7f8a40058c7bcb2a6d7639eeca1ddcc3`. The unpacked wheel's `ackit/` is identical to `src/ackit/`; neither the wheel nor the source package holds a leakage term in contents or paths. Same container script and images as above: `python:3.12-slim` (3.12.16) `SMOKE OK: 170 commands`, 1050 passed, 1 skipped; `python:3.13-slim` (3.13.18) `SMOKE OK: 170 commands`, 1050 passed, 1 skipped. In both, `ackit` was imported from site-packages.
