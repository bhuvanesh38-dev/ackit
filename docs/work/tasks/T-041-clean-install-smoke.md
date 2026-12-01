---
type: task
id: T-041
title: Clean install and smoke test in containers
status: done
feature: F-007
points: 2
assignee: agent/claude
history:
- draft
- status: ready
  at: '2026-12-01T09:24:18Z'
  by: agent/claude
  note: 'Plan clear: smoke script, wheel build, two container runs'
- status: in-progress
  at: '2026-12-01T09:24:18Z'
  by: agent/claude
  note: Start gate passed; building smoke script
- status: in-review
  at: '2026-12-01T09:59:22Z'
  by: agent/claude
  note: Smoke script, wheel check and both container runs pass; evidence EV-T-041
- status: done
  at: '2026-12-01T13:32:01Z'
  by: agent/claude
  note: REV-F-007-release-final approve; final wheel rerun in 3.12 and 3.13 (EV-T-041)
generated:
  by: ackit/1.4.0
  at: '2026-12-01T07:55:14Z'
---

<!-- ACF task: A unit of work, small enough for one agent session; usually under a feature, and it may have a parent task.
  writes: planner or developer | reviews: reviewer | signs off: reviewer
  update when: status changes
  rules:
  - Names the module(s) it touches.
  - `feature` is optional; `parent` (optional) is another task, within `trees.max_depth` and without a loop (ACF049).
  - `assignee` is the person or agent doing it; `branch` the work branch; `tracker_refs` a list of `{kind, key}` (ACF034).
  - Acceptance criteria are checkable.
  - `points` (optional) is in the configured scale; above `signoff_max` it is split before it is ready, above `auto_start_max` it needs `signoff`.
  - `runs` (optional) records each run: id, at, outcome, and optionally tokens, turns, commit, by.
  - `Known` bullets each carry a source and no hedge word; `Unknown` bullets each say `find:` and `blocking: yes|no`; `Limitations` is not empty past draft (ACF050 to ACF053). A `blocking: yes` unknown stops the start gate.
  - Closed with evidence required: a passing test-evidence for the task, or `evidence_waiver: {reason, by: human:<id>, at}` (ACF054); for each module it names, a changes entry whose Task label names it or a `## Knowledge capture` section (ACF055). Tasks closed before the bundle's migration are exempt.
-->

## Goal

Build sdist and wheel; in `python:3.12-slim` and `python:3.13-slim` install the wheel and run, outside the checkout, `tests/smoke/run-all.sh` (new): assert `ackit.__file__` is under site-packages, call every subcommand, `ackit new` for every type and `ackit prompt` for every role on an empty bundle and on both examples; run the full suite against the installed wheel. Modules touched: `tests/smoke/run-all.sh`, `pyproject.toml` (package data only if a file is missing).

## Acceptance criteria

- The smoke script fails when run against the source tree instead of an installed wheel
- Both containers: smoke script exit 0 and full suite passes against the wheel
- Evidence records image digests, wheel hash and command output counts

## Known

- `requires-python` is `>=3.12`: `pyproject.toml:10`
- Docker is installed: checked: `command -v docker` @ 2026-12-01
- The smoke script refuses to run unless `ackit` is imported from a site-packages directory: `tests/smoke/run-all.sh`, proved with `PYTHONPATH=src` and with the editable install (exit 3): `docs/evidence/EV-T-041-clean-install-smoke.md`
- The wheel carries the same 124 files under `ackit/data/` as the source tree, including `types.yaml` and every role: `docs/evidence/EV-T-041-clean-install-smoke.md`
- The smoke script ran 165 commands with exit 0 in `python:3.12-slim` and `python:3.13-slim` against the installed wheel: `docs/evidence/EV-T-041-clean-install-smoke.md`

## Unknown

- None open. The two defects the smoke run found (`ackit new entry` and `ackit new workflow` raised a traceback without `--set commands=...`; `ackit import --okf --dry-run` wrote the destination) were fixed afterwards (`tests/test_smoke_findings.py`); the smoke script now calls `new entry` and `new workflow` without `--set commands`: find: nothing to find, blocking: no

## Limitations

Linux containers only (Debian-based `python:*-slim`); no macOS or Windows run, no musl (alpine) image. `ackit.__file__` under `site-packages` is the install check; a wheel built from a different tree than the one tested is possible, so the evidence records the wheel hash. Four suite tests read repo files under `src/ackit/`; in the container they are given the installed package's own files at that path (a copy, not on `sys.path`). `branch resolve`, `import <store>` and `verify` with a `human:` actor are not run by the script (reasons in its header). The suite needs `git` for the history tests, so `git` is installed in each container with apt.
