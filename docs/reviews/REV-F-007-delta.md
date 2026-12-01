---
type: review
title: 'Delta re-review of F-007 (ACF 2.0, ackit 2.0.0) after the final-review fixes'
item: [F-007, T-041, T-042, T-043]
role: reviewer
verdict: approve
status: final
generated:
  by: agent/claude
  at: '2026-12-01T11:00:00Z'
---

## Scope

Read-only delta review of `<copy 2>` against `<copy 1>` (diff of src, tests, SPEC, README, ADOPTION, CHANGELOG, journal, T-041, EV-T-041). Checked findings 1, 1a, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 18 of REV-F-007-acf-2-0-release by probe. Not covered: the later change by the lead after the freeze (`ackit new module --folder`, its two tests, the new smoke-script lines, SPEC ~150, ADOPTION step 4, CHANGELOG); the lead told me it exists and I did not see it. The container re-run of the smoke script was not repeated (the delta tree needs the lead's later change to pass it, see N1).

## Verification

- Full suite from source: **1024 passed, 1 skipped** (446 s). `validate docs --strict`: 245 documents, 0/0. `examples/small/context` 16 and `examples/large/context` 25, strict, 0/0.
- Hygiene: the terms of `tests/.leakage-terms`, home-directory paths, e-mail addresses over the whole frozen tree: no hit.
- Config fuzz (4 changed keys, 3720 runs, 10 commands each, incl. nested wrong values): see N3.

## Per-finding

| # | Result | Evidence |
|---|---|---|
| 1 | Fixed | 1.4 bundle with 3 tasks and an issue closed without history (absent and `history: []`): `migrate` lists them (text, `--dry-run`, JSON), writes `migrated.closed_without_history`; strict shows no ACF005/054/055 for the tasks (issue shows only my 1.x fixture's own missing fields); second run "already"; `ackit index --write` keeps the list. |
| 1a | Fixed | ADOPTION and README no longer say `pip install ackit`; `<owner>` placeholder in the git URL is stated in the journal (owner must fill before publishing). |
| 2 | Fixed | ADOPTION says to take the tool from the repository at the tag. |
| 3, 4 | Fixed | README, SPEC, CHANGELOG: 0022-0033 and 0035 accepted, 0034 proposed. (0034 still needs the owner's `verify` before tagging, unchanged.) |
| 5 | Fixed in the delta; superseded | EV-T-041 has two dated notes; the smoke script no longer passes `--set commands`. The first note claims a container re-run at 989 passed; the tree now has 1024 tests and the script changed again after the lead's later edit, so a rerun on the final wheel is still due (the second note says so). |
| 6 | Fixed | Probe: read-only task file, migrate exits 2 with "migration interrupted at <file> ... rerun is safe", `index.md` still 1.4; after chmod, rerun exit 0 and `index.md` 2.0. |
| 7 | Fixed | A file with no frontmatter is listed under "need a person" with the parser message, exit 1. |
| 8 | Fixed (see N1) | `new module-part` on a one-file module exits 2 with the exact move. |
| 9, 10 | Fixed | roles via `ackit role list`, `support` and the three types in README, backticked path in ADOPTION/SPEC. |
| 11 | Fixed (see N2) | A draft test-evidence no longer satisfies ACF054; a final one does. |
| 18 | Fixed for the four named top-level shapes | `status_sets`, `types`, `severity`, `agents_md_max_lines` give ACF046/ACF029/ACF029/ACF013 with the default used, no traceback; codes are documented in SPEC section 9 and CHANGELOG. ACF029 for `types`/`severity` is a stretch of that rule's meaning but acceptable, as it is documented. Deeper shapes: N3. |

## Major-1 design: bypass analysis

Probed in a migrated bundle:

- Item closed by hand after migration, no history, not in the list: **not exempt** (ACF005, 054, 055 reported). No bypass.
- Id of such an item added to `closed_without_history` by hand: exempt. This is a hand edit of the root index; it is the same class as the documented residual gap for plain strings (a hand-written plain string after the migration), and no worse: in both a person edits a file to gain an exemption, and the list is visible in one place (`index.md`), arguably easier to audit in review than a per-item string. Not documented in SPEC as a residual gap; add one sentence (N4).
- Item in the list, then reopened by hand and moved by `ackit status` (in-review, done): history entries are dated at or after `migrated.at`, so it **stops being exempt**. Good. The tool cannot reopen a `done` item (final status), so reopening is always a hand edit.
- Item in the list, reopened by hand and reclosed by hand with no tool move: exempt again (probed: open it shows the required sections errors, reclosed they vanish). Same hand-edit gap as above.
- Reused id: `ackit new` takes max+1, so a listed id is reused only if the highest-numbered item was deleted; a new item hand-closed with that id is then exempt. Edge, requires deletion plus hand close.
- A closed item whose history exists but does not end in its status is still not exempt, as ADOPTION now states.

Conclusion: the design honours "closed before the migration are exempt, not rewritten" (no history is written to old items) and opens no bypass beyond the already documented hand-edit gap.

## Findings

| # | Severity | Finding | Fix |
|---|---|---|---|
| N1 | major, already addressed by lead (not seen by me) | In the delta tree, fix 8 broke `bash tests/smoke/run-all.sh` (`new-module-part` on the one-file `M-smoke` exits 2): T-041's own script failed on a fresh venv install (exit 1). No unit test covers the script, so the suite stayed green. The lead reports adding `new module --folder`, a script update and two tests; I did not review that. | Rerun the script in a fresh venv and the two containers on the final tree before the tag; update EV-T-041 with a dated note. |
| N2 | minor | ACF054 hard-codes `status: final`. A project that replaces the `record` status set (via `status_sets`) with values lacking `final` can never satisfy ACF054 except by a human `evidence_waiver` (probed with `[draft, accepted]`). The message names `status: final`, so it is discoverable, and the default set is unaffected. | Document in SPEC that a custom `record` set must keep `final`, or test the status's category/`human_verified` rather than the literal. |
| N3 | minor (2.0.1) | Nested wrong shapes still raise: `types: {task: {sections: 5}}` (`validate`, `check`: TypeError in `is_exempt` caller) and `types: {task: {status_set: 5}}` (`statuses.work_set_names`). The fixer's check validates only the top-level shape. Pre-existing code; 3 of 3720 runs. `status_sets: {x: 5}` and `{work: 5}` did not crash. | Extend `config_shape_problems` one level, or wrap per-type reads. |
| N4 | info | SPEC does not list "id added to `closed_without_history` by hand" next to the existing residual gap. | One sentence. |
| N5 | info | `<owner>` placeholder remains in the ADOPTION install URL; findings 12, 19, 20 (owner decisions) intentionally untouched. | Owner fills before publishing. |

## Verdict

approve. All listed findings are fixed. No blocking or major finding remains in the frozen delta except N1, which the lead says is already fixed after my freeze and which must be confirmed by the smoke rerun.

## Resolution

Release recommendation: releasable once (1) the lead's post-freeze change passes `tests/smoke/run-all.sh` in a fresh venv and the containers, with a dated EV-T-041 note, (2) the owner verifies ADR-0034, and (3) the `<owner>` URL is filled. N2 to N4 can go to 2.0.1 or be a one-line SPEC note.

Lead, 2026-12-01: (1) the smoke script and the full suite passed in `python:3.12-slim` and `python:3.13-slim` on the final wheel (EV-T-041, dated notes); (2) the owner accepted ADR-0034 (and later ADR-0036); (3) the install URL is the public repository, named once in ADOPTION step 1 (N5). N2 and N4: a sentence each in SPEC (the ACF054 row; "Items closed before a migration"). N3 is issue I-005, for 2.0.1. N1 was confirmed by the smoke rerun. The record was edited for publication: private names and local paths were replaced (`<copy N>` is a frozen copy of the tree, `<scratch>` the reviewer's work folder) and the generating model's name was shortened to `agent/claude`.
