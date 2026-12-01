---
type: review
title: 'Recheck of F-006 review findings'
item: F-006
role: reviewer
verdict: approve
status: final
generated:
  by: agent/claude
  at: '2026-12-01T13:45:00Z'
---

## Scope

Recheck of findings 1 to 8 of the F-006 review (verdict changes-requested) against the current code. The working tree was frozen into `<copy>` (tracked plus untracked, not ignored; six tracked paths that no longer exist on disk were skipped by tar), installed non-editable into a venv under `<scratch>`, and each original case was reproduced on a fresh bundle under `<scratch>/b1`. Read-only: nothing in the source folder or in git was changed. `<copy>` is ackit 2.0.0. Focused tests (`test_gates_categories`, `test_status_gate`, `test_status_categories`): 40 passed. The full suite was not run.

## Findings

| # | original severity | result | evidence |
|---|---|---|---|
| 1 | major | fixed | Project `web` with `draft, ready, in-progress, qa, done, cancelled`, category and evidence maps, `status_gate: {enabled: true, on: [qa, done]}`. Gate refused `in-progress -> qa` while Limitations, test-evidence and session were missing (`FAIL scoped-validation ACF053`, `FAIL test-evidence`, `FAIL session-entry`); status line read `PASS status: ... in-progress category, with a transition into a closed status that needs evidence or into one of status_gate.on ['qa', 'done']`. After limitations, evidence and a session entry were added: `ackit status T-001 qa` passed, and `qa -> done` was also accepted (the original case was a permanent refusal). `in-review` is not a status of the project, and is rejected as unknown. SPEC section 10 handoff now defines the check by category and transitions. |
| 2 | minor | fixed | Task with no project (gate off), `in-review -> done`, no evidence: exit 0, stdout `T-002: in-review -> done (...)`, stderr `warning: T-002 is now 'done' and validation reports 2 error(s); the move is kept:` then the ACF053 and ACF054 lines. Same for the gated project's `qa -> done` (ACF054 warning, move kept, exit 0). Matches SPEC section 6 ("Status gate"). |
| 3 | minor | fixed | `ackit new module "Core" --folder` without `--set id=` wrote `id: M-core`. `ackit new module "Y" --set id='M-../../q'` exit 2: `a module id must match ^M-[a-z0-9][a-z0-9-]*$ (got 'M-../../q')`, nothing written. |
| 4 | minor | fixed | `ackit --version` prints `ackit 2.0.0`; new documents carry `generated.by: ackit/2.0.0`. |
| 5 | minor | fixed (with a note) | `new session "s2" --by alice` writes `author: alice`; `ACKIT_AUTHOR=carol` writes `author: carol`. With neither set it still writes `author: ''` and validate reports ACF004; that is the unchanged "left out when neither is set" behaviour described in `--help`, and the original finding asked only for the flag and the variable. |
| 6 | minor | fixed | The 19 regexes of the leakage terms file (not in the frozen tree, since it is git-ignored; read from the source folder) run case-insensitively over `<copy>` file contents and file paths: 0 content hits, 0 path hits. |
| 7 | info | accepted | `docs/ADOPTION.md:136-143` still shows the core `work` set (gates `in-review`, `done`); it is correct as written. The renamed-status case is not shown in ADOPTION, but it works (finding 1) and is covered by the SPEC text and the focused tests. No sentence was added; none is needed now that the gate reads categories. |
| 8 | info | no change needed | `ackit module show M-empty` on a draft module with an empty Limitations section prints `limitations: (empty)`, so empty is now distinguished from `none known`. |

## Resolution

Nothing open: every finding is fixed or accepted. Finding 5 note (an empty `author` when neither `--by` nor `$ACKIT_AUTHOR` is set) is the documented behaviour of `--help`.

## Verdict

approve. All eight findings are fixed or accepted on the current code; the main case (project-defined statuses with the status gate) now works end to end, and the closed-status evidence behaviour matches the SPEC. Two limits of this recheck: the full test suite was not rerun, and a `CHANGELOG.md` was not in the frozen copy, so no CHANGELOG claims were checked.
