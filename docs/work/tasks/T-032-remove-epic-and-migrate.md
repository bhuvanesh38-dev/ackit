---
type: task
id: T-032
title: Remove epic, ACF 2.0 and ackit migrate
status: done
feature: F-006
points: 5
history:
- draft
- status: ready
  at: '2026-12-01T07:10:35Z'
  by: agent/claude
  note: T-032 ready (built and reviewed; owner signed off 2026-12-01)
- status: in-progress
  at: '2026-12-01T07:10:35Z'
  by: agent/claude
  note: T-032 in-progress (built and reviewed; owner signed off 2026-12-01)
- status: in-review
  at: '2026-12-01T07:10:36Z'
  by: agent/claude
  note: T-032 in-review (built and reviewed; owner signed off 2026-12-01)
- status: done
  at: '2026-12-01T07:10:36Z'
  by: agent/claude
  note: T-032 done (built and reviewed; owner signed off 2026-12-01)
generated:
  by: ackit/1.4.0
  at: '2026-11-27T18:17:00Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:06:03Z'
signoff:
  by: human:kit-owner
  at: '2026-12-01T07:06:03Z'
---

## Goal

Design D10 and D11 (ADR-0031, ADR-0032): the `epic` type leaves the kit, new bundles are ACF 2.0, and `ackit migrate` moves an older bundle once. ACF014 fails a root index below 2.0 with a message that names `ackit migrate`; `ackit migrate [--bundle B] [--history-dates FILE] [--dry-run] [--json]` sets `acf_version` and `migrated: {from, at}`, turns `epic:` on a feature into `tracker_refs`, turns each epic document into a `reference` document under `reference/epics/` (links rewritten), renames the module section Responsibility to Scope, and adds empty Known, Unknown and Limitations headings to modules and to tasks that are not closed. `tools/history-from-git.py` (outside the package) dates plain `history` entries from git for `--history-dates`. The kit's own bundle and `examples/` are migrated with the tool. Modules touched: `src/ackit/migrate.py` (new), `src/ackit/cli.py`, `src/ackit/validate.py` (ACF014, ACF012), `src/ackit/scaffold.py` (index keeps the version), `src/ackit/data/types.yaml`, the business-analyst role, `tools/history-from-git.py`, SPEC sections 5, 9, 13, `docs/DOC-TYPES.md`, CHANGELOG, `tests/test_migrate.py`, `tests/test_history_from_git.py`.

## Acceptance criteria

- No `epic` type, template, `epic` reference on `feature`, `children-done` check or business-analyst ownership of epics remains in `src/`, `SPEC.md`, `docs/DOC-TYPES.md`, the non-history docs, `examples/` and the tests (history documents are unchanged)
- `ackit init` writes `acf_version: "2.0"`; ACF014 fails a root index with a lower version and names `ackit migrate`; `ackit index --write` keeps the version it finds
- `ackit migrate` writes the root index record, the `tracker_refs` (the epic's `external_id`, else its id), the reference documents with `former_type`, `former_id` and a `description`, the updated links, the Scope rename and the empty headings; it edits only those lines
- A second run changes nothing; a bundle already at 2.0 is a no-op with a message; `--dry-run` writes nothing and lists the changes; exit codes are 0 done, 1 something needs a person (listed), 2 usage or a missing bundle
- `--history-dates` replaces plain entries with the dated mappings where the statuses line up, never overwrites a mapping, and leaves a document whose statuses do not line up as written, with a note
- `tools/history-from-git.py` runs `git` by argument list with the standard library only and is tested against a throwaway repository with set commit dates; `src/ackit` still imports no network library and starts no child process (tripwire tests)
- The kit bundle `docs/` and both examples are migrated with the tool; `ackit validate docs --strict` reports 0 errors and 0 warnings; SPEC sections 9 and 13, `RULE_TEXT` and the CHANGELOG agree; the full suite passes

## Review fixes (round 4)

Fourth review (REV-round3-fixes findings 1, 2 and 5): `tools/history-from-git.py` follows renames and no longer follows a copy: the walk stops at the commit where git reports the file as added or copied (`git log --follow` follows copies of identical files whatever the configuration), so a file is never dated from another file's history; every status of a document's history that the file showed is dated, one that git never showed stays plain. The kit's own bundle was re-dated with the fixed tool against the read-only kit repository (one-off script; see the dated note in EV-T-032): F-004 `draft` now carries 2026-11-23T08:00:24Z (commit 0bae8ec) and the range note is corrected. A plain-string close is exempt only while no `history` entry of the item is dated at or after `migrated.at` (`exempt.is_exempt`); a hand edit to a plain string after the migration, on an item with no later dated entry, stays a residual gap (SPEC section 5). The OKF import writes the root `migrated` record back (`okf.import_okf`, INTEROP). Tests: `tests/test_history_from_git.py`, `tests/test_review_fixes_round4.py`.

## Known

- The design text is D10 and D11 in [the design](/work/features/F-006-modules-tasks-and-boards/02-design.md)
- The exemption of items closed before the migration reads `migrated.at` through `src/ackit/exempt.py:21`
- The migration, tool and tests are recorded in EV-T-032-remove-epic-and-migrate

## Unknown

- Whether an adopter wants `former_history` kept on the reference documents or dropped, find: ask adopters after the migration, blocking: no
- What a bundle whose `ackit.yaml` declares its own `epic` type should have migrated, find: the owner decides; the tool leaves such documents alone, blocking: no

## Limitations

The migration is one way and runs once: a bundle at 2.0 is never changed by it, so a leftover it lists must be fixed by hand. The history tool dates a status by the first commit at which the file's `status` was that status, so a bundle published in one commit gets only its final statuses dated. Links are rewritten only in the `[text](target)` form outside code.
