---
type: review
title: 'Review of T-010: adopter overlay content'
item: T-010
role: reviewer
verdict: approve
status: final
generated:
  by: ackit-dev/agent
  at: '2026-11-20T20:40:00Z'
---

## Scope

An independent read-only review by a separate agent, 2026-11-20, of an adopter overlay (its config, stage mapping, checks table and test) and the evidence, against a real store (read only): the gate script's checks, the script paths, the registry keys and the layout. The reviewer ran the overlay and leakage tests.

## Findings

| # | File:line | Severity | Finding | Resolution |
|---|---|---|---|---|
| 1 | evidence | major | The evidence named an organisation and failed the leakage test | Rewritten with neutral paths; leakage test passes |
| 2 | overlay config | major | `run` paths did not resolve from the stated working directory; the gate runs in commit mode and skips the code checks | Paths relative to the store root, verified against the real layout by a test; description states the mode |
| 3 | overlay config | major | An entry for a check that reads a diff on standard input could never fail (exit 0) | Entry removed; that check is hook only |
| 4 | overlay config | major | Entries for the checks that read pushed refs were vacuous under the kit (pushed refs on standard input) | Entries removed; hook only with the reason |
| 5 | checks table | major | Four of the six rule mappings were not the same fact | Dispositions rewritten (rule, rule plus gate, entry, hook only) with each gap; a larger `agents_md_max_lines` added |
| 6 | task, ADR, plan | minor | The planned split between rules and entries contradicted the result | Task wording corrected; the journal records the correction (signed-off documents are not edited) |
| 7 | stage mapping | minor | A separate file from the `mapping.yaml` ADR-0019 names; not validated by code | Stated in the checks table; left as a note for an adopter's migration |
| 8 | checks table | minor | The traceability script audits all folders | Stated |
| 9 | the store's rules folder | minor | Symlinks leave the bundle | Stated |
| 10 | tests | minor | Convoluted assertion; no path check; hand-made registry | Simplified; a real-layout test runs when the store root is given; P1 already ran the real registry |

## Resolution

All ten fixed or recorded; five tests pass, the real-layout test with the store root given.

## Verdict

approve, with the corrected scope: fewer entries and more hook-only checks than planned.
