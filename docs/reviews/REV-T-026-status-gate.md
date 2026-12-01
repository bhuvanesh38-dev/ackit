---
type: review
title: 'Review of T-026: status gate and the verify transition check'
item: T-026
role: reviewer
verdict: changes-requested
status: draft
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T09:00:00Z'
---

## Scope

An independent read-only review of the frozen copy (f1589f7 plus the uncommitted change), 2026-11-28, against `02-design.md` and the acceptance criteria of T-026. The reviewer re-ran the full suite (467 passed, 1 skipped) and `ackit validate docs --strict` (178 documents, 0 errors, 0 warnings), and ran adversarial probes through the test fixtures.

## Findings

| # | Severity | File:line | Finding | Resolution |
|---|---|---|---|---|
| 1 | blocking | src/ackit/scaffold.py:233-235 | `verify --status` skips the transition and gate check silently when the document is not in the bundle's docs, has a parse error, or has an unknown type. Probed: a task file outside the bundle moved `draft -> done`; a task with `type: nosuchtype` moved `in-progress -> done`; both exit 0. `ackit status` raises for these cases, so the bypass D2 and I-004's neighbour close is still open for them | When `status` and a bundle are given, raise `ValueError` for a document not found in the bundle, with an error, or with an unknown type, as `check_move` does; keep the same-status attest as the only skip |
| 2 | major | src/ackit/statuses.py:94 | `gate_for` ignores a whole `status_gate` block when any key is invalid, so `{enabled: true, on: "done"}` or `enabled: "false"`-style typos leave the gate silently off while the move succeeds (probed, exit 0). The validator reports ACF047, but `ackit status` does not; a gate that fails open is the unsafe direction | Keep the valid keys, or refuse the move when the block is invalid |
| 3 | minor | src/ackit/statuses.py:`gate_problems` | `on` may name a status that is not in any status set; nothing reports it, so the gate never fires (probed: no ACF047) | Check `on` against the work set's values |
| 4 | minor | src/ackit/cli.py:299-306 | `_bundle_of` takes the nearest parent with `index.md`, so a nested folder holding an `index.md` is taken as the bundle and the document is then not found (which feeds finding 1) | Prefer `ackit.yaml`, or search for it first |
| 5 | minor | src/ackit/scaffold.py:`verify_doc` | A verify at the current status skips the check by design; `doc.status or initial` comparison is fine, but when `--signoff`/`verified` are written before a refused move nothing is written (checked: check_move runs before any write) - correct | none |
| 6 | minor | docs/evidence/EV-T-026-status-gate.md | Claims the verify transition check is covered; no test covers a document outside the bundle or of unknown type, which is where it fails. 174 documents is also stale (178) | Add the tests with the fix |
| 7 | info | src/ackit/gates.py:`status_gate_result` | Gate runs on the file as it stands before the move, for work items only, default off; project keys win key by key (matches D2). `check_move` runs before any write, so a refused move leaves the file byte-identical (tests/test_status_gate.py) | none |

## Resolution

Acceptance criteria: gate before move, exit 1, checks printed, file byte-identical (met); project keys win, off by default, non-work skipped (met); verify refuses illegal transition and unknown status, runs the gate, same-status signature only, exit 2 without a bundle (met for a document the bundle knows; not met for the cases in 1); `verify_doc` without a bundle unchanged (met); suite and validate (met).

## Verdict

changes-requested. Finding 1 leaves the verify bypass open for documents the bundle cannot resolve; finding 2 makes the gate fail open on a typo.
