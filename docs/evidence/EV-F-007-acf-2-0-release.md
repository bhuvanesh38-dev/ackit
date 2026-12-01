---
type: test-evidence
title: 'Evidence for F-007: ACF 2.0 release'
item: F-007
result: pass
status: final
generated:
  by: agent/claude
  at: '2026-12-01T14:30:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q
ackit validate docs --strict
ackit validate examples/small/context --strict
ackit validate examples/large/context --strict
python -m build                                    # wheel and source package, then the container script of EV-T-041
```

## Results

Every task of F-007 is done, each with its own passing evidence:

- T-035: [EV-T-035-parts-state-their-own-facts](EV-T-035-parts-state-their-own-facts.md)
- T-036: [EV-T-036-module-path-exclude](EV-T-036-module-path-exclude.md)
- T-037: [EV-T-037-module-template-text](EV-T-037-module-template-text.md)
- T-038: [EV-T-038-support-role-module-duties](EV-T-038-support-role-module-duties.md)
- T-039: [EV-T-039-release-text-and-version](EV-T-039-release-text-and-version.md)
- T-040: [EV-T-040-adopter-a](EV-T-040-adopter-a.md), [EV-T-040-adopter-b](EV-T-040-adopter-b.md), [EV-T-040-adopter-c](EV-T-040-adopter-c.md), [EV-T-040-adopter-d](EV-T-040-adopter-d.md), [EV-T-040-adopter-e](EV-T-040-adopter-e.md), [EV-T-040-adopter-f](EV-T-040-adopter-f.md), [EV-T-040-adopter-g](EV-T-040-adopter-g.md), [EV-T-040-adopter-h](EV-T-040-adopter-h.md), [EV-T-040-migration-rehearsals](EV-T-040-migration-rehearsals.md)
- T-041: [EV-T-041-clean-install-smoke](EV-T-041-clean-install-smoke.md)
- T-042: [EV-T-042-pilots-final-template](EV-T-042-pilots-final-template.md)
- T-043: [EV-T-043-release-review](EV-T-043-release-review.md)
- T-044: [EV-T-044-generic-names](EV-T-044-generic-names.md)
- T-045: [EV-T-045-module-structure](EV-T-045-module-structure.md)

- The full suite in the working repository: 1050 passed, 1 skipped. `ackit validate docs --strict`, `examples/small/context` (16) and `examples/large/context` (27), each strict: 0 errors, 0 warnings.
- The final wheel installed (not editable) in `python:3.12-slim` and `python:3.13-slim`: `SMOKE OK: 170 commands` and 1050 passed, 1 skipped in each ([EV-T-041](EV-T-041-clean-install-smoke.md), note after the final release review).
- Release reviews: [REV-F-007-acf-2-0-release](../reviews/REV-F-007-acf-2-0-release.md) (changes-requested, resolved), [REV-F-007-delta](../reviews/REV-F-007-delta.md) (approve), [REV-F-007-release-final](../reviews/REV-F-007-release-final.md) (approve).

## Coverage

Feature-level summary of the task evidence; no new test. Not covered: the git history is not scanned for leakage, because it is replaced by one new root commit at release (F-007 journal). Open for 2.0.1: I-005.
