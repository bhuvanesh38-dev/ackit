---
type: test-evidence
title: 'Evidence for T-030: evidence at close and knowledge capture'
item: T-030
result: partial
status: final
generated:
  by: agent/claude
  at: '2026-11-28T09:31:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_knowledge_close.py
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
```

## Results

```
tests/test_knowledge_close.py: 82 passed (T-029 and T-030 cases together)
full suite: 669 passed, 1 skipped, 1 failed
  failed: tests/test_examples.py::test_shipped_bundles_validate_strict[docs]
ackit validate docs --strict: 186 documents, 82 errors, 0 warnings
```

The failure is the kit's own bundle, as in EV-T-029-known-unknown-limitations: with no `migrated` record in `docs/index.md` nothing is exempt, so the 1.4-era closed tasks fail ACF005 for the three headings and T-006 (done, no test-evidence) fails ACF054. No ACF055 fires on the kit's bundle (its tasks name no module). The migration record is the `ackit migrate` task's to write; none was added. Result is `partial` for that reason.

## Coverage

Covered: ACF054 with no evidence, fail and partial results, another item's evidence, a list `item`, a pass; waivers (two date forms accepted; agent actor, bare name, blank reason, bad date, missing keys, a string and a list rejected); cancelled and open items not checked; an issue's waiver satisfies the test-evidence part of ACF012; ACF055 with the changes part, the `## Changes` section, a different task, `T-0011` not matching `T-001`, a Knowledge capture section, a comment-only section, each of two modules, no modules; the exemption cases listed in EV-T-029-known-unknown-limitations. Not covered: a waiver `at` later than the close date (not checked by design).

## Note 2026-11-28: plain-string close after the migration (a new note; the figures above are as written)

`exempt.is_exempt`: a plain-string close is exempt only while no `history` entry of the item is dated at or after `migrated.at` (`ackit status` always writes dated entries). Residual gap, in SPEC section 5 and the Limitations of T-030: a hand edit that writes a plain string after the migration, on an item with no dated entry after it, is still exempt. Tests: `tests/test_review_fixes_round4.py` (a plain close with no later dated entry is exempt; with an entry dated after, or at, the migration it is not; the kit's own 25 closed items are all exempt). Full suite: 856 passed, 1 skipped in 323 s (before this round: 808 passed, 1 skipped; 47 new tests in `tests/test_review_fixes_round4.py`, 1 in `tests/test_history_from_git.py`). `ackit validate docs --strict`: 211 documents, 0 error(s), 0 warning(s); both examples strict: 16 and 25 documents, 0 errors; `ackit migrate --bundle docs --dry-run`: nothing to migrate.
