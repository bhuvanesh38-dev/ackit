---
type: test-evidence
title: 'Evidence for T-029 (rerun after the migration): Known, Unknown, Limitations rules and gate checks'
item: T-029
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T07:30:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_knowledge_close.py tests/test_review_fixes_round2.py tests/test_review_fixes_round4.py
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
```

## Results

```
focused tests: 151 passed
full suite: 882 passed, 1 skipped (rerun 2026-12-01, base f1589f7 plus the uncommitted F-006 changes)
ackit validate docs --strict: 214 documents, 0 error(s), 0 warning(s)
```

The first record, EV-T-029-known-unknown-limitations, is `partial` because the suite then failed only on the kit's own bundle, which had no
`migrated` record yet. That cause is gone: `docs/index.md` carries the record, and this rerun was made after the
task moved to `done` on 2026-12-01. The one test changed for this rerun is
`tests/test_review_fixes_round4.py::test_kit_bundle_closed_items_are_exempt_and_f004_draft_is_dated_after_the_file_existed`:
it now leaves out F-006 work by its `feature` field (not by an id prefix) and I-004 (fixed by T-024) and checks that F-006 work closed after the
migration is not exempt.

## Coverage

As in EV-T-029-known-unknown-limitations; nothing new is covered by this rerun.
