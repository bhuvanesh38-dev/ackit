---
type: test-evidence
title: 'Evidence for T-029: Known, Unknown, Limitations rules and gate checks'
item: T-029
result: partial
status: final
generated:
  by: agent/claude
  at: '2026-11-28T09:30:00Z'
---

## Commands

```bash
.venv/bin/python -m pytest -q tests/test_knowledge_close.py tests/test_review_fixes_round2.py
.venv/bin/python -m pytest -q
.venv/bin/ackit index --bundle docs --write
.venv/bin/ackit validate docs --strict
```

## Results

```
tests/test_knowledge_close.py + tests/test_review_fixes_round2.py: 104 passed
full suite: 669 passed, 1 skipped, 1 failed (baseline before this task: 560 passed, 1 skipped)
  failed: tests/test_examples.py::test_shipped_bundles_validate_strict[docs]
ackit validate docs --strict: 186 documents, 82 errors, 0 warnings
```

The one failing test and the 82 errors are the kit's own 1.4 bundle failing the new rules, not a defect in them: 26 tasks lack the three required headings (ACF005, 3 each: T-001 to T-023 closed, T-022 and T-031 to T-034 draft) and closed T-006 has no test-evidence (ACF054). They clear when `ackit migrate` writes `migrated: {from, at}` into `docs/index.md` (the closed items become exempt) and the open tasks get their sections. T-024 to T-030 carry sourced Known/Unknown/Limitations and pass. Result is `partial` for that reason.

## Coverage

Covered: each source form of ACF050 (16 forms) and the bullets without one, the module `@ <commit or date>` marker, continuation lines, guidance comments not counted; ACF051 per default hedge word, whole-word and code-span cases, `knowledge.hedge_words` replacing the defaults, five bad configurations; ACF052 (find, blocking, bad value, plain `none`); ACF053 and ACF025 not doubling, comment-only Limitations; ACF005 for the three headings; the task template; start gate (item, named module, not named) and hand-off gate (fail on blocking, warn on others); the exemption helper (no record, before, after, on the instant, undated, no history, unusable record, open item, cancelled, gates); `ackit index --write` keeps `migrated`; the `CASES` test for ACF050 to ACF055; fixtures of older tests carry the three headings. Not covered: a Known bullet inside a table or numbered list (only `-`, `*`, `+` bullets are read).

## Note 2026-11-28: fourth review round (a new note; the figures above are as written)

ACF050 and ACF052 now also report text under `Known` or `Unknown` that is not a list item (`knowledge.stray_text`): a paragraph or a table row fires, a lone `none` or `none known`, HTML comments, blank lines and fenced code do not; a plain line right after a bullet, or an indented one, still continues it. A backticked token is a source when it has a `/` and a file-like last part, ends in `:line`, is a directory with a trailing `/` and another `/` inside, is a dot file, or is a bare file name ending in a listed extension (py, java, js, ts, tsx, jsx, go, rb, kt, sql, yaml, yml, json, toml, md, sh, xml, html, css, gradle, properties, txt, cfg, ini); `x.y.z.w`, `foo.bar` and `Makefile` are not. Tests: `tests/test_review_fixes_round4.py` (prose and table under Unknown, prose under Known, 7 non-prose forms, 9 non-sources, 11 sources). Test fixtures that used a one-letter paragraph under `Known` or `Unknown` now say `none`; the large example's three modules carried placeholder paragraphs there and now carry a comment and `none`. Full suite: 856 passed, 1 skipped in 323 s (before this round: 808 passed, 1 skipped; 47 new tests in `tests/test_review_fixes_round4.py`, 1 in `tests/test_history_from_git.py`). `ackit validate docs --strict`: 211 documents, 0 error(s), 0 warning(s); both examples strict: 16 and 25 documents, 0 errors; `ackit migrate --bundle docs --dry-run`: nothing to migrate.
