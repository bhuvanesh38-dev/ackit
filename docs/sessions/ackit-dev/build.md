---
type: session
title: ackit build sessions
author: ackit-dev
status: draft
generated:
  by: ackit-dev/agent
  at: '2026-11-17T15:13:35Z'
---

# ackit build sessions

## 2026-12-01 (Tue, W49) - f-006-modules-tasks-boards @ none - module structure: intro, parts map and boundaries (T-045)

**Done:** T-045 built on the owner's sign-off: `Scope` is the module's intro; each part's responsibility is defined once (`parts` of `module-part`) and printed by the templates, `ackit new module-part`, `module show`, `ackit types` and SPEC; ACF056 (a part's `## Boundary`) and ACF057 (a folder module's `## Parts` map); the large example's `payments` is a folder module; the local pilots rewritten. ADR-0036 proposed. T-044 closed by the owner.

**Faced:** The pilots had written their map with a dash after the link and needed to point at the same part of a parent module; both are now accepted. A test helper inserted the boundary inside a changes entry; fixed.

**Decisions:** ADR-0036 (proposed): `Scope` is the intro rather than a new `Intro` section, so one fact keeps one home.

**Build:** suite 1049 passed, 1 skipped; all four bundles 0/0; containers 3.12 and 3.13 on the final wheel pass (EV-T-045, EV-T-041 note).

**Next:** Owner: ADR-0036 decision, T-045 close. Then the final release review, closing T-041 to T-043, F-006 and F-007; commit, history replacement and PR on the owner's word.

**Blockers:** none

## 2026-12-01 (Tue, W49) - f-006-modules-tasks-boards @ none - private names removed and the documents reworded (T-044)

**Done:** T-044 re-scoped to 3 points on the owner's decision (remove and reword, not rename) and signed. Every file of the release was reworded as the kit's own account: passages that existed only because of a private tool removed, identifying counts of a private store removed, the integration guide folded into ADOPTION section 11 and removed, nine actor values and six titles made generic. Two review rounds (REV-T-044-remove-and-reword, approve). Also: README, SPEC and CHANGELOG say ADR-0022 to ADR-0035 are all accepted.

**Faced:** The first pass had swapped names for generic words, which kept one product's story and damaged facts in records (a recorded command, quoted counts, an owner quote); the second pass reworded instead and put those right. Kit measurements dropped with the private counts were restored in EV-T-016.

**Decisions:** F-007 journal, 2026-12-01: remove and reword instead of renaming, and replace the public history at release with a force-push the owner asks for.

**Build:** `ackit validate docs --strict` 0/0, both examples 0/0, leakage scan of contents and paths clean, full suite passes (EV-T-044).

**Next:** Owner review of T-044; then T-045 (module structure), wheel rebuild and container rerun, final review, close the open tasks; commit, then the history replacement, each on the owner's word.

**Blockers:** none

## 2026-12-01 (Tue, W49) - f-006-modules-tasks-boards @ none - F-006 signed off and closed out; F-007 plan

**Done:** The owner signed off F-006 stages 01 to 05, the seven tasks above 2 points, and accepted ADR-0022 to ADR-0033. On the owner's word the agent moved T-024 to T-034 and I-004 to `done`; rerun evidence for T-029 and T-030 (`EV-T-029-…-rerun`, `EV-T-030-…-rerun`); `REV-T-024` now names I-004 too. The owner answered every open question with the suggestion (F-006 journal, 2026-12-01). The kit's development context lives in this repository; material from private code is kept in `.local/` (git-ignored). F-007 (finish, prove, adopt) written as the plan for the owner.

**Faced:** Closing T-029, T-030 and I-004 showed missing `pass` evidence and a review that did not name I-004; fixed as above. Two tests assumed no F-006 item was closed, and the leakage test walked `.local/`; both corrected (`tests/test_review_fixes_round4.py`, `tests/test_examples.py`). A consumer product name was in about 80 tracked files, not three.

**Decisions:** F-006 journal, 2026-12-01 (owner answers; development context in this repository).

**Build:** full suite, `ackit validate docs --strict` and both examples strict pass (figures in the evidence records).

**Next:** the owner signs off F-007 (`--signoff`, tier small); then its tasks.

**Blockers:** none

## 2026-11-28 (Sat, W48) - f-006-modules-tasks-boards @ none - SPEC, docs, decisions and migrate fixes (T-034)

**Done:** T-034, the last task of F-006: ADR-0022 to ADR-0033 written as `proposed` (one for each of D1 to D12), SPEC as one ACF 2.0 document with section 9 in code order, README, ADOPTION (moving to 2.0, projects and the status gate, the branch-to-task pre-push check, boards), CHANGELOG as a clean 2.0 entry, architecture, product, the integration guide, INTEROP, DOC-TYPES, the F-006 feature and journal. Fixes from the T-032 review: ACF014 judges the form of the version, `ackit migrate` keeps CRLF and a comment on `epic:`, lists leftovers again on a bundle already at 2.0, drops the epic guide comment; the history tool reads non-ASCII names.

**Faced:** The OKF import does not restore the root `migrated` record (found while writing INTEROP); documented as a limit, not fixed. A first edit of `migrate.py` with an empty search string corrupted the file; it was restored by removing the inserted text and the suite re-run.

**Decisions:** ADR-0022 to ADR-0033 stay `proposed`; no sign-off, waiver or acceptance was written. A version of `2.0.1` is an ACF014 error (only `MAJOR.MINOR` and a bare `MAJOR` are read).

**Build:** full suite, `ackit validate docs --strict` and both examples strict pass; `tests/test_spec_agree.py` (rule codes in code, SPEC and tests) and `tests/test_adoption_examples.py` (the ADOPTION examples run) are new. Evidence: EV-T-034-spec-docs-and-kit-migration.

**Next:** the owner reads and decides the ADRs and the open questions of 02-design; a later round takes the findings of REV-T-031, REV-T-033 and REV-round3-fixes (the last asks for changes: the history tool follows copied files); then commit and release.

**Blockers:** none

## 2026-11-23 (Mon, W48) - f-002-shared-store @ b3e23ee - session heading rule (F-005)

**Done:** F-005 built as task T-023: rule ACF045 (the session entry heading shape, a warning by default, an error with `severity: {ACF045: error}`), the on-hold status set documented in SPEC and ADOPTION with a test, CHANGELOG. ACF021 is unchanged. The kit's own first session entry now says `@ none`.

**Faced:** The owner asked why ACF021 is not tightened (kept separate: own severity, no upgrade break, reversible; see the journal). My earlier advice to sign off F-005 with `--status signed-off` was wrong (not a feature status); fixed by moving it to ready.

**Decisions:** ACF045 checks shape only. See the F-005 journal.

**Build:** full suite and `ackit validate docs --strict` pass; the guard test passes with its baseline unchanged.

**Next:** F-004 (T-018 to T-022). a consumer can set `severity: {ACF045: error}` and drop its own check after a release.

**Blockers:** none

## 2026-11-23 (Mon, W48) - f-002-shared-store @ 8a0a14a - one owner for each gate check (F-003)

**Done:** F-003 tasks T-013 to T-017: the ownership table and overlay entries, an equivalence harness that runs a shared store's gate on a scratch copy directly and through the kit (with safety guards, a loopback tracker stand-in and limits measurement), 39 commit-time and 18 push-time cases, and a result table for all 17 checks. E-002 criterion 3 now states what the table proves. F-004 and F-005 were designed and signed off by the owner; F-005 is ready.

**Faced:** The gate prints its collected warnings once, so the warnings of checks 8 to 11 never show (proven by their hint lines instead; recorded in the journal); a tracker answer carried between cases and a hook that ran nothing were both harness faults found by review; T-017 had 3 points and no human sign-off, so it waited as blocked until the owner signed.

**Decisions:** ADR-0021 (ticket links stay in the tracker). The results table claims one firing condition per check and lists the rest. Kit commits carry no tool trailer.

**Build:** `ACKIT_BETA_STORE=<store> .venv/bin/python -m pytest -q`: 358 passed, 1 skipped; `ackit validate docs --strict`: 0 errors. The real build and a real tracker were not run.

**Next:** F-003 review and done; then F-004 (T-018 to T-022; T-022 waits on real resolutions) and F-005 (ACF045). Later decisions: entry-file size, stage conversion, how to close F-002.

**Blockers:** none

## 2026-11-20 (Fri, W47) - main @ 581a93a - shared-store epic and analysis stage

**Done:** Epic E-002 (shared store support, ACF 1.3) and large feature F-002 created with `ackit new`; the epic, the feature and the first stage `01-analysis` written from a shared store's own design document, gate script, registry, sync hook, and a read-only evaluation of the store against the kit. Journal and log entries added.

**Faced:** The first reading in this session took the in-repository bundle as the kit's intended main use; the developer corrected it (the kit is meant for a shared store). The evaluation read only a sample of the store's Markdown files; the rest rests on counts and grep, and SPEC.md was not read in full.

**Decisions:** Kit first, then a consumer pilot, then a shared store (see the journal). No code before the F-002 design stage is signed off.

**Build:** `.venv/bin/ackit validate docs --strict`: 56 documents, 0 errors, 0 warnings. No source code changed, no tests run.

**Next:** `01-analysis` was signed off the same day; `02-design` and ADR-0015 to ADR-0019 (proposed) are written. The developer signs off or amends the design; then `03-plan`. Corrections made on the way: the registry already exists (in existing stores), the kit ships a generic registry shape and default branch policy, two separate configs, `code_lines` instead of `lines`. Not proven: the registry mapping, the two-writer id test, per-line document counts.

**Blockers:** none

## 2026-11-19 (Thu, W47) - main @ 7d9ea30 - ACF 1.2: points, runs, status command

**Done:** ACF 1.2 (points, runs, external_id; ACF031 to ACF034), `ackit status`, `ackit new --slug`, capped default slug, history on create, legal values in validator messages. I-002 tracked with the new commands; left at in-review.

**Faced:** The brief said `external_id` already existed; it did not (only a pass-through key), so it is now defined. The `new` command defaults an enum field to its first value (an issue got `severity: critical` unless set).

**Decisions:** ADR-0014 (proposed); see the journal.

**Build:** `.venv/bin/python -m pytest -q` and `ackit validate docs --strict`; see EV-I-002.

**Next:** A person reviews I-002; a consumer reads and writes the new fields against a real run.

**Blockers:** none

## 2026-11-17 (Tue, W47) - main @ none - build the kit v0.1

**Done:** Spec, type registry, validator (30 rules), gates, ten roles with overlays and custom roles, five stack packs, prompt generation with explain, import, CLI, tests.

**Faced:** The sandbox venv has no network; dependencies were copied from an existing environment. YAML `off` parsed as false.

**Decisions:** ADR-0002 to ADR-0012; see the journal.

**Build:** `.venv/bin/python -m pytest` passes; `ackit validate docs --strict` passes.

**Next:** Verify the important documents by a human; F-001 packaging.

**Blockers:** none
