---
type: review
title: 'Review of the T-025 and T-026 review fixes'
item: T-026
role: reviewer
verdict: changes-requested
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T13:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted change), 2026-11-28, of the eight fixes made after REV-T-025-status-categories-and-projects and REV-T-026-status-gate. The reviewer re-ran the full suite (560 passed, 1 skipped; tests/test_review_fixes_t024_026.py 20 passed, test_status_gate.py 10, test_status_categories.py 13) and `ackit validate docs --strict` (183 documents, 0 errors, 0 warnings), and tried to reproduce each original failure on a fresh bundle through the CLI.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | major | src/ackit/statuses.py:`gate_for`, `gate_problems` | The key `on` is a boolean in YAML 1.1: `yaml.safe_load('status_gate: {enabled: true, on: [done]}')` gives `{'enabled': True, True: ['done']}`. Probed on a bundle: the documented, hand-written `status_gate: {enabled: false, on: [in-review, done]}` fires ACF047 ("`status_gate.True` is not a known key") and, with `enabled: true`, `ackit status` is refused with exit 2 (the new fail-closed rule). Only a quoted `"on"` works. The tests build the config as a Python dict and dump it (PyYAML quotes `on` there), so none reads a hand-written file; SPEC and ADOPTION show the unquoted spelling in prose | Treat the key `True` as `on` when reading the block (and in `gate_problems`), or document the quoting and add a test that loads literal YAML text |
| 2 | minor | docs/work/tasks/T-026-status-gate.md:35 | The criterion still says "without a bundle it exits 2"; the behaviour and the note at line 41 now say the core-registry transition check runs and no gate. Evidence and CHANGELOG agree with the new behaviour | Edit the criterion line |
| 3 | minor | docs/work/tasks/T-025-*.md, T-027, T-028 | T-025, T-027 and T-028 are still `draft` with evidence `pass` (T-026 is `in-review`) | Move the tasks through their statuses |

## Resolution

Each fix, reproduced against the original failure:

1. T-025 finding 1, a project `status_sets.work: {}` (fixed): `ackit validate` reports ACF046 `projects.p1.status_sets.work must be a status set ...`, no traceback, and `ackit status` on a document of that project moves it using the bundle's set (statuses.py `usable_set`, `set_for`).
2. T-025 finding 2, a non-mapping project entry counted as a known project (fixed): `known_projects` keeps only mapping entries (statuses.py:`known_projects`).
3. T-025 finding 3, ACF046 only over `work` (fixed): `work_set_names`, `category_problems` check every set a work type uses and each project's.
4. T-025 finding 4 and 5, SPEC row order and counts (fixed): ACF046 and ACF047 follow ACF045 in SPEC.md:275-277; evidence says 183 documents, as validated.
5. T-026 finding 1, `verify --status` outside a bundle, with an unknown type, an unparsable file (fixed): probed, a task outside the bundle `draft -> done` exits 1 with the transition error; `draft -> ready` outside passes against the core registry; unknown type and unparsable file exit 1, inside and outside a bundle (scaffold.py:`verify_doc`, `check_transition`).
6. T-026 finding 2, gate failing open on a bad block (fixed, see 1): a bad block no longer switches an enabled gate off; the move exits 2 (`GateConfigError`); `enabled: "false"` also refuses; `enabled: false` with a valid `on` stays off. The fix is correct in direction but exposes finding 1.
7. T-026 finding 3, `on` naming a status the work set lacks (fixed): ACF047 reports it (probed with a quoted `"on": [nosuch]`).
8. T-026 finding 4, nested `index.md` taken as the bundle (fixed): a document under a folder with its own `index.md` is found through the bundle's `ackit.yaml` (`_bundle_of`, probed); T-026 finding 6 (tests) is covered by the new test file.

Builder decision: none of the six listed is in dispute; "refuse" over "keep the valid keys" for a bad gate block is the safe direction (agree), given finding 1 is fixed.

## Verdict

changes-requested. All eight fixes hold on the probes, but finding 1 means the documented `status_gate` spelling cannot be used in a real `ackit.yaml`.
