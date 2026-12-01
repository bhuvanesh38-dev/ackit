---
type: test-evidence
title: 'Evidence for T-010: an adopter overlay for the shared store'
item: T-010
result: pass
status: final
generated:
  by: ackit-dev/agent
  at: '2026-11-20T20:30:00Z'
---

## Commands

```bash
ACKIT_BETA_STORE=<store root> .venv/bin/python -m pytest -q <the adopter overlay's tests/test_store_config.py>
.venv/bin/python -m pytest -q tests/test_examples.py
.venv/bin/python -m pytest -q
```

## Results

```
overlay config test: 5 passed (the real-layout test ran with the store root given, read only)
tests/test_examples.py (leakage test): 4 passed
```

A1: the overlay's config (registry mapping through `source_file` and key paths, branch policy, workspace, consumer layout, the entry-file budget and two process-check entries) is read by the kit's own parsers with no problem; a registry shaped like a real adopter's resolves through the mapping; and with the store root given, both entries' scripts exist relative to it. Proof P1 (T-005) already ran the same mapping against a read-only copy of a real registry with zero differences.

A2: the overlay's checks table gives each check of the adopter's gate a disposition (rule, rule plus gate, entry, hook only) and the test fails if a number is missing, a disposition is unknown, or an entry is unused. This corrects the planning estimate that most document checks map to rules and most code checks to entries: the independent review of T-010 showed that the kit's rules cover fewer of the document checks than assumed (a different field, a different file or only the format) and that most code and process checks cannot be run by a command that gets no standard input and no hook context (a check that reads a diff on standard input, a check that reads the pushed refs). They stayed hooks until T-012 gave the runner standard input.

## Coverage

Not done: the entries were not run against the live store (the store is only read; an adopter's migration decides when). The stage mapping is validated only against the kit's stage names. The gate entry runs the adopter's gate in commit mode; which of its findings block is the gate's own decision.
