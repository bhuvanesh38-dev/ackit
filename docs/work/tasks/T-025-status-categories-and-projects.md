---
type: task
id: T-025
title: Status categories, projects and the status-set resolver
status: done
feature: F-006
points: 3
history:
- draft
- status: ready
  at: '2026-12-01T07:10:28Z'
  by: agent/claude
  note: T-025 ready (built and reviewed; owner signed off 2026-12-01)
- status: in-progress
  at: '2026-12-01T07:10:28Z'
  by: agent/claude
  note: T-025 in-progress (built and reviewed; owner signed off 2026-12-01)
- status: in-review
  at: '2026-12-01T07:10:28Z'
  by: agent/claude
  note: T-025 in-review (built and reviewed; owner signed off 2026-12-01)
- status: done
  at: '2026-12-01T07:10:29Z'
  by: agent/claude
  note: T-025 done (built and reviewed; owner signed off 2026-12-01)
generated:
  by: ackit/1.4.0
  at: '2026-11-27T18:16:58Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:06:02Z'
signoff:
  by: human:kit-owner
  at: '2026-12-01T07:06:02Z'
---

## Goal

Design D1 (ADR-0022): status sets gain `category` and `evidence` maps; the core `work` set maps its statuses; `ackit.yaml` gains a `projects` block (repositories, status_sets, status_gate); one resolver `statuses.set_for(doc, config, registry)` chooses the set everywhere; rules ACF046 and ACF047. Modules touched: new `src/ackit/statuses.py`, `src/ackit/validate.py`, `src/ackit/scaffold.py`, `src/ackit/bundle.py` (`Bundle.status_set` removed in favour of the resolver), `src/ackit/data/types.yaml`, SPEC sections 6 and 9, the on-hold block in SPEC and ADOPTION, `tests/test_status_categories.py`, `tests/test_validate.py`.

## Acceptance criteria

- The core `work` set carries `category` (draft, ready open; in-progress, in-review, blocked in-progress; done, cancelled closed) and `evidence` (done required, cancelled none)
- A project's `status_sets` replace sets by name for documents whose `project` is that id; `set_for` is the only function that picks a document's set, and validate and `ackit status` use it
- ACF046 fires on a work set (core, bundle or project) with an unmapped status, an unknown category, or a closed status with no valid `evidence`; a valid set passes
- ACF047 fires on a `project` that is not a key of `projects` (else not a registry repository id when a registry is configured), and on an unusable `projects` or `status_gate` block without a traceback; free text passes when neither is configured
- SPEC section 9 rows, `RULE_TEXT`, `DEFAULT_SEVERITY` and the `CASES` test agree; the documented on-hold block carries the maps
- The full suite and `ackit validate docs --strict` pass

## Review fixes

After the independent review (REV-T-025): a project status set that cannot be read (no `values`, `initial` or `transitions`) no longer crashes validation, because `set_for` falls back to the bundle's set (and the kit's when the bundle's set is unusable) and the validator reports it (ACF046 for a work set, ACF047 for another); a non-mapping `projects` entry no longer counts as a known project; `status_gate.on` naming a status the work set lacks is reported (ACF047); ACF046 checks every set a work type uses (task, issue, feature and any type on the `work` set), not only the set named `work`; the SPEC section 9 rows are in code order. Tests: `tests/test_review_fixes_t024_026.py`.

Third review (REV-T-025, REV-round2-fixes finding 7): the Known bullet that `set_for` is "the one place" is made true where a document is involved and reworded for the registry-only reads. A new document's initial status now comes from the set that governs it (`scaffold.default_meta` calls `statuses.set_for`, so a `project` named in `--set` selects the project's set); the `ackit types` listing and `importer.py` read the kit registry only (no bundle configuration is loaded there) and stay as they were. Test: `tests/test_review_fixes_round3.py` (`test_new_task_starts_in_the_initial_status_of_its_project_set`).

## Review fixes (round 5)

After REV-F-006 (2026-11-28): gates and the dependency test read the resolved set's category, evidence and transitions through `statuses.set_for` (REV-F-006 finding 1); `ackit new module` id default and pattern (finding 3) are covered under T-027.

## Review fixes (round 6)

ACF027, ACF032 and the large-feature stage order (ACF017) read the resolved set's category, `evidence` and `transitions` instead of core status names, through `statuses.left_initial`, `is_pause` and `finishing` (the hand-off helpers moved from `gates.py` to `statuses.py`; `gates.py` re-exports them); the ACF012 done-requirements test reads closed with `evidence: required`. Core results unchanged. Tests: `tests/test_validate_categories.py` (9, with a `todo, doing, qa, shipped, dropped` project set).

## Known

- `statuses.set_for` picks the status set of a document for validation, `ackit status`, `ackit verify --status`, the gate and the initial status of a new document: `src/ackit/statuses.py`, `src/ackit/scaffold.py`
- The `ackit types` listing and the importer read the kit registry only and do not pick a set per document: `src/ackit/cli.py`, `src/ackit/importer.py`
- The core `work` set carries the `category` and `evidence` maps: `src/ackit/data/types.yaml`
- ACF046 and ACF047 report an unusable status set or project block instead of raising: `src/ackit/validate.py`, EV-T-025-status-categories-and-projects

## Unknown

none

## Limitations

`category` and `evidence` are checked on the sets a work type uses; other status sets are not mapped.
