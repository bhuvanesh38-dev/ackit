---
type: test-evidence
title: 'Evidence for T-043: independent release review'
item: T-043
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T14:00:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q                       # in the working repository, where tests/.leakage-terms exists
ackit validate docs --strict
ackit validate examples/small/context --strict
ackit validate examples/large/context --strict
```

## Results

- Three review rounds, each by a separate read-only reviewer on a frozen copy: [REV-F-007-acf-2-0-release](../reviews/REV-F-007-acf-2-0-release.md)
  (changes-requested, two major), [REV-F-007-delta](../reviews/REV-F-007-delta.md) (approve) and
  [REV-F-007-release-final](../reviews/REV-F-007-release-final.md) (approve, two minor findings and one info).
- No open blocking or major finding. Release-final finding 2 was fixed with the test
  `test_new_module_refuses_an_id_the_bundle_has`; finding 1 was handled by running the suite in the working
  repository. Delta finding N3 is issue I-005, planned for 2.0.1.
- After the fixes: full suite 1050 passed, 1 skipped; the kit's docs 255 documents, the small example 16 and the large example 27, each strict with 0 errors and 0 warnings.
- The wheel and the containers were rerun after the fixes (EV-T-041, note of 2026-12-01 after the final release review).

## Coverage

The reviews covered the diff from `f1589f7`, SPEC, ADOPTION, the rehearsal evidence, edge-case probes of the new
rules and a leakage scan of the working tree. Not covered: the git history was not scanned for leakage. It is replaced
by one new root commit at release (F-007 journal), so it is not published.
