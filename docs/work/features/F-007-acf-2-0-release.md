---
type: feature
id: F-007
title: 'ACF 2.0 release: finish, prove, adopt'
status: done
tier: small
history:
- draft
- status: ready
  at: '2026-12-01T07:54:12Z'
  by: agent/claude
  note: F-007 signed off by the owner 2026-12-01
- status: in-progress
  at: '2026-12-01T07:54:12Z'
  by: agent/claude
  note: 'F-007 started: tasks created'
- status: in-review
  at: '2026-12-01T18:00:00Z'
  by: human:kit-owner
  note: release
- status: done
  at: '2026-12-01T18:00:01Z'
  by: human:kit-owner
  note: release
generated:
  by: ackit/1.4.0
  at: '2026-12-01T07:40:17Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:53:45Z'
signoff:
  by: human:kit-owner
  at: '2026-12-01T07:53:45Z'
---

<!-- ACF feature: A deliverable change. tier small = one document; tier large = a folder of staged documents signed off in order.
  writes: business-analyst (requirements), architect (design), developer (plan, tasks) | reviews: reviewer | signs off: human owner per stage
  update when: every stage change; journal on every decision
  rules:
  - Large features: stages analysis, design, plan, tasks, test-plan, journal; a stage is signed off before the next is started.
  - Small features carry `signoff` before status ready.
  - Done needs test evidence, a review record and a journal entry.
-->

## Goal

Make ACF 2.0 something other people can adopt, not only something that passes its own tests. Three parts, in this
order, as the owner set on 2026-12-01 ("prepare plan 1st, fully test the 2.0, then adapt with others"):

1. **Finish.** Build the owner's answers to the F-006 open questions (F-006 journal, 2026-12-01) and make the
   pre-publishing fixes.
2. **Prove.** Test 2.0 the way an adopter meets it: a clean install, every command, the migration of every real
   1.4 bundle on this machine (on copies), and an independent review of the whole release.
3. **Adopt.** Release 2.0.0, then move the other bundles to 2.0 one at a time, each on its owner's word, with an
   upgrade guide that the rehearsals have tested.

## Acceptance criteria

- Every owner answer of 2026-12-01 that needs a change is built, has tests, and SPEC, the templates and ADOPTION
  agree with it (`tests/test_spec_agree.py` passes).
- The version is 2.0.0 everywhere it is printed (`ackit --version`, `generated.by`, CHANGELOG with a date), and README,
  SPEC and `registry.py` name no consumer product (see Design).
- A wheel built from the repository installs into a fresh Python 3.12 and a fresh 3.13 container; the full suite passes in
  both; a scripted smoke run of every command passes against an empty bundle and against both examples.
- Every real 1.x bundle on this machine (8: five at ACF 1.4, two at 1.3, one at 1.1; Plan step 6) migrates on a copy, and each copy reaches
  `ackit validate --strict` 0 errors, or each remaining error has a manual step written in ADOPTION section 10.
  The originals are not touched.
- The kit's own new work for this feature runs through the 2.0 lifecycle (task, start gate, evidence, hand-off,
  review, done) without hand edits to status or history.
- An independent read-only review of the release finds no open `blocking` finding.
- No company name and no material from private code is in a tracked file (the leakage test passes, and
  rehearsal evidence names bundles by a neutral label).
- Adoption by others happens only after the owner merges the release PR, one bundle at a time, each on its owner's
  word.

## Design

**Where things live.** The kit's development context lives in this repository only. Material taken from
private code stays in `.local/`, which git ignores, because this repository is public. Public evidence names a rehearsed bundle by a label (`adopter-A` … `adopter-H`); the map from
label to real path is in `.local/`.

**The owner's answers, as changes.**
- *Parts carry their own facts.* Every `module-part` template gets `## Known` and an optional `## Unknown`; ACF050,
  ACF051 and ACF052 check them as they check a module. `module.md` keeps only cross-cutting Known facts (template
  guidance). `ackit module show` rolls up the Unknown (blocking first) and Limitations of the module, its parts and
  its sub-modules. Rejected: a Known list only on the module (the first pilot showed facts stated twice).
- *Defects.* A known product defect is an issue (`I-…`), and the module's Limitations links it; Limitations stays
  "limits of this description". Template guidance and one SPEC sentence; no new type.
- *`path_exclude`.* A module may carry `path_exclude: [glob, …]`, checked like `path` (ACF029: a list of relative
  strings, no `..`), and read wherever the module's paths are read (`module show`, the history tool). Rejected:
  file lists in `path` only (a concern inside a shared package needs "everything here except").
- *Tests, configuration, disagreements.* `module.md` gets a `## Tests` list of test paths; the `environments` part's
  guidance names per-environment configuration; `rules-and-traps` gets a `## Doc disagreements` section whose
  entries each link an issue to fix the doc.
- *Decision records.* The two format changes amend accepted decisions, so each gets a new `proposed` ADR for the
  owner: ADR-0034 "a module part states its own facts" (amends ADR-0025 and ADR-0028) and ADR-0035 "a module may
  exclude paths" (amends ADR-0025). `## Known` is required on every part, like on a module: 2.0 is not released, so
  no adopter has parts yet; the examples are updated in the same task and the two local pilots after it.
- *Support role.* The support prompt gains module duties: read the Limitations, `rules-and-traps` and blocking
  unknowns of the modules a ticket names, and say when a ticket shows a module doc is wrong.
- *Release text.* `README.md:75`, `SPEC.md:338` and `src/ackit/registry.py:18` say
  "an orchestrator" for any tool that runs agent jobs; the integration guide is folded into ADOPTION section 11
  (T-044; see the journal). Version 2.0.0; ACF stays `2.0` (ACF014 reads `MAJOR.MINOR`).

Every other answer of 2026-12-01 confirms what F-006 built and needs no change.

**How others adopt.** A 1.4 bundle fails `validate` on 2.0 until it is migrated, so the upgrade path is:
pin `ackit<2` to stay, or run `ackit migrate --dry-run`, then `ackit migrate`, then the manual steps of ADOPTION
section 10. The rehearsals in this feature decide what those manual steps are. A consumer that reads 1.4
history only breaks on 2.0 (ADOPTION section 11 lists the breaks), so a bundle such a consumer reads moves only after
the consumer is fixed.

## Plan

Tasks get ids when this feature is signed off. Points in brackets; above 2 needs the owner's task sign-off.

**Finish**
1. Parts carry Known/Unknown: templates, ACF050–052 on parts, rollup in `module show`, tests, SPEC [3].
2. `path_exclude`: field check, `module show`, history tool, tests, SPEC [2].
3. Template text: `## Tests` in `module.md`, defects as issues, `## Doc disagreements`, `environments` guidance [1].
4. Support role module duties, with the prompt test [1].
5. README, SPEC, `registry.py` say "an orchestrator"; version 2.0.0 in `pyproject.toml`, `__init__.py`, CHANGELOG
   dated; regenerate the examples so `generated.by` reads 2.0.0 [1].
   Check for each: its focused tests, the full suite, `ackit validate docs --strict`, both examples strict.
5a. Close F-006: move the feature to `done` (agent move, as for its tasks; REV-F-006, the task evidence and the
   journal are its done requirements) once steps 1 to 5 pass, on the owner's word [0].

**Prove**
6. Migration rehearsals on copies in `/tmp`, originals read-only [3]. Bundles: the old kit `docs/` and the other real bundles on this machine (ACF 1.4: five; 1.3: two; 1.1: one;
   two are near-copies of others, kept because their versions or histories differ). For each: `migrate --dry-run`, `migrate`, `validate --strict`, `board`,
   `module show` where modules exist; record counts and every manual step. Fix the kit where the cause is the kit;
   write ADOPTION section 10 steps where the cause is the bundle.
7. Clean install [2]: build sdist and wheel; in `python:3.12-slim` and `python:3.13-slim` containers install the
   wheel (not editable) and run, from a directory outside the checkout, a smoke script (`tests/smoke/run-all.sh`,
   new) that first asserts `ackit.__file__` is under site-packages (so a wheel missing templates, role files or
   `data/` fails), then calls every subcommand, `ackit new` for every type and `ackit prompt` for every role, on an
   empty bundle and on both examples, and checks exit codes. The full suite also runs in each container against
   the installed wheel.
8. Module docs end to end [1]: re-validate the two local pilots after step 1; `module show` on the large pilot tree
   shows the rolled-up blocking unknowns. Results go in `.local/`; public evidence states counts only.
9. Independent release review [2]: a separate read-only reviewer on a frozen copy reads the full diff from `f1589f7`,
   SPEC, ADOPTION and the rehearsal evidence; findings fixed with tests and re-reviewed.

**Release (owner)**
10. Owner signs off this feature's done; then, on the owner's word each time: commit on
    `f-006-modules-tasks-boards`, push, PR to `main`. The owner merges by hand and tags `v2.0.0`.

**Adopt (each on its owner's word, one at a time)**
11. Order: bundles with no consumer dependency first; a bundle read by a consumer after that consumer is fixed; a
    shared store last, through its own PR. Each: migrate on a branch, strict 0/0, that repository's own
    tests, a PR. Lessons go back into ADOPTION section 10.
12. Then the one-month trial (plan in `.local/`).

## Test plan

- Unit and rule tests for steps 1 to 4 (new files `tests/test_parts_knowledge.py`, `tests/test_path_exclude.py`,
  prompt and template tests extended); `tests/test_spec_agree.py` covers any new rule text.
- Full suite, kit bundle strict, both examples strict after every task.
- Containers: 3.12 and 3.13, wheel install, full suite, `tests/smoke/run-all.sh`.
- Rehearsals: one test-evidence record per bundle label with the dry-run counts, the after-migrate validate counts
  and the manual steps; a summary table in the feature's evidence.
- Leakage: `tests/test_examples.py` leakage check plus a grep of tracked files for the labels' real names before
  each commit.
- Review record with verdict, and a re-review after fixes.

Evidence: test-evidence records `EV-F-007-*` and `EV-T-*` per task; review `REV-F-007-*`.
