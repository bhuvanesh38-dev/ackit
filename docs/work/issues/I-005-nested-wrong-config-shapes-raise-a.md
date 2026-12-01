---
type: issue
id: I-005
title: Nested wrong config shapes raise a traceback
status: draft
severity: low
history:
- draft
generated:
  by: ackit/2.0.0
  at: '2026-12-01T13:23:23Z'
---

<!-- ACF issue: A bug or defect report and its fix.
  writes: tester or developer | reviews: reviewer | signs off: reviewer
  update when: as the cause becomes known
  rules:
  - Reproduction is concrete enough to run.
  - Done needs test evidence of the fix and a review record (or a person's `evidence_waiver`, ACF054).
  - `points` and `runs` (optional) follow the same rules as on a task.
-->

## Symptom

In the F-007 delta review (finding N3, [REV-F-007-delta](../../reviews/REV-F-007-delta.md)), a configuration fuzz of 3720 runs
gave 3 tracebacks, all from a wrong shape one level inside `types` in `ackit.yaml`. Planned for 2.0.1.

## Expected

A wrong nested value is reported as a validation error, as the four top-level shapes already are (ACF046, ACF029,
ACF013), and the default is used. No traceback.

## Reproduction

In a bundle made with `ackit init`, set `types: {task: {sections: 5}}` in `ackit.yaml`, then run `ackit validate` or
`ackit check`: TypeError (reached through the caller of `is_exempt`, `src/ackit/exempt.py:56`). Set
`types: {task: {status_set: 5}}` instead: TypeError in `work_set_names` (`src/ackit/statuses.py:140`).

## Cause

`config_shape_problems` (`src/ackit/bundle.py:40`) checks only the top-level shape of each configuration key, so a
per-type value of the wrong type reaches code that expects a list or a string.

## Fix

Not started. Either extend `config_shape_problems` one level into `types`, or guard the per-type reads.
