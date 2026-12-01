---
type: task
id: T-026
title: Status gate on moves, and the verify transition check
status: done
feature: F-006
points: 2
history:
- draft
- status: ready
  at: '2026-11-28T02:59:57Z'
  by: agent/claude
  note: T-026 ready
- status: in-progress
  at: '2026-11-28T02:59:57Z'
  by: agent/claude
  note: T-026 in-progress
- status: in-review
  at: '2026-11-28T02:59:57Z'
  by: agent/claude
  note: T-026 in-review
- status: done
  at: '2026-12-01T07:10:38Z'
  by: agent/claude
  note: T-026 done (built and reviewed; owner signed off 2026-12-01)
generated:
  by: ackit/1.4.0
  at: '2026-11-27T18:16:58Z'
---

## Goal

Design D2 (ADR-0023): `status_gate` (bundle level and per project, project keys win) runs the hand-off gate before a move in `ackit status` and `ackit verify --status`; a failing gate refuses the move; `ackit verify --status` checks the transition table. Modules touched: `src/ackit/gates.py` (`status_gate_result`), `src/ackit/scaffold.py` (`check_move`, `MoveRefused`, `set_status`, `verify_doc`), `src/ackit/statuses.py` (`gate_for`), `src/ackit/cli.py` (`status`, `verify --bundle`), SPEC section 6, `tests/test_status_gate.py`.

## Acceptance criteria

- With `status_gate: {enabled: true}` and the new status in `on` (default in-review, done), `ackit status` on a work item runs the hand-off gate first; a failing gate prints the checks, exits 1 and leaves the file byte-identical
- A project's `status_gate` keys win over the bundle's; the gate is off by default and does not apply to documents that are not work items
- `ackit verify --status` refuses an illegal transition or unknown status (exit 1, file unchanged) and runs the same gate; re-verifying at the current status only records the signature; outside a bundle it checks the transition against the core registry with no gate
- `verify_doc` called without a bundle behaves as before
- The full suite and `ackit validate docs --strict` pass

## Review fixes

After the independent review (REV-T-026): `ackit verify --status` refuses an unknown type and an unparsable file and checks the transition table also for a document outside any bundle (against the core registry, with no gate; it no longer exits 2 for a missing bundle); an enabled status gate whose block is unusable no longer switches itself off silently: the move is refused with a configuration error (exit 2, file unchanged) and ACF047 reports the block (the refuse option was chosen, a string `on` is not coerced); `ackit verify` finds its bundle by the nearest `ackit.yaml`, else the nearest `index.md` that carries `acf_version`. Tests: `tests/test_review_fixes_t024_026.py`.

After the second independent review: an unquoted `on:` key (PyYAML reads it as the boolean True) made `status_gate: {enabled: true, on: [done]}` refused with ACF047 and exit 2; the key name `on` is kept and a boolean True key is read as `on` at bundle and project level and in the validator (`statuses.normalise_gate`). The criterion on `ackit verify --status` without a bundle is now: outside a bundle it checks the transition against the core registry with no gate (it does not exit 2). Tests: `tests/test_review_fixes_round2.py`, which read literal YAML text.

## Review fixes (round 5)

After REV-F-006 (2026-11-28): the start and hand-off gates no longer test the status names `ready`, `in-progress`, `in-review` and `done`: start passes the `in-progress` category or `open` with a legal transition into `in-progress`; hand-off passes `in-progress` with a legal transition into a closed `evidence: required` status, into a `status_gate.on` status, or into an `in-progress` status that moves straight into such a closed status (`blocked` fails, a renamed `qa` passes, `on-hold` fails); a dependency is done when closed with `evidence: required`; the scoped-validation failure prints the rule message; `ackit status` into a closed status prints ACF054, ACF055 and other errors as a warning block (exit 0, move kept) (REV-F-006 findings 1 and 2).

## Known

- `gate_for` leaves the status gate off unless it is enabled: `src/ackit/statuses.py`
- `status_gate_result` runs the hand-off gate before a move and a failing gate refuses it: `src/ackit/gates.py`, EV-T-026-status-gate
- An unquoted `on:` key, which PyYAML reads as the boolean True, is read as `on`: `src/ackit/statuses.py`, `tests/test_review_fixes_round2.py`

## Unknown

none

## Limitations

The gate runs only for work items and only when enabled for the document's project or the bundle.
