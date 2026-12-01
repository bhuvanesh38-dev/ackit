---
type: decision
id: ADR-0028
title: Every task and module states what is known, unknown and limited
status: accepted
description: 'Task and module carry Known, Unknown and Limitations sections: a Known bullet has a source
  and no hedge word, an Unknown bullet says how it will be found and whether it blocks, Limitations is
  never empty past draft'
date: '2026-11-28'
generated:
  by: agent/claude-sonnet-5-5
  at: '2026-11-28T09:55:42Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T07:06:11Z'
history:
- proposed
- status: accepted
  at: '2026-12-01T07:06:11Z'
  by: human:kit-owner
---

## Context

The owner asked that nothing be assumed: every task and module states what is known, what is not and its limits (01-analysis, "Known, unknown and limitations"). Most past corrections in this project were unchecked claims (01-analysis, change list). A rule can make a missing source visible but cannot tell a wrong source from a right one.

## Options

1. A convention in the role prompts only: no format change. Cost: nothing is checked, so it decays.
2. Required sections only (ACF005): the headings exist. Cost: they can hold anything, including hedged guesses.
3. Required sections with layered rules: ACF050 a source on each `Known` bullet (a URL, a markdown link, a repository path, a document id or `checked: <check> @ <commit or date>`, and on a module also `@ <commit or date>`), ACF051 no hedge word inside `Known` (`knowledge.hedge_words`, default list kept), ACF052 each `Unknown` bullet says `find:` and `blocking: yes|no`, ACF053 `Limitations` not empty past draft (`none known` allowed). The start gate fails while a `blocking: yes` unknown remains on the item or a module it names; hand-off fails on one on the item and warns on the others.

## Decision

Option 3, read by one parser (`knowledge.py`) for validation and gates. The rules apply to items not closed before the bundle's migration (ADR-0032).

## Why

Layers mean no single rule has to be perfect: the heading is required, the source is required, the hedge is refused, the unknown is owned (owner, 2026-11-27, and the hedge-word list kept in round 3 point 5). A guess has a place, `Unknown`, so the author is not tempted to hide it in `Known`.

## Consequences

Easier: a reader sees at once what is verified and what is open, and a blocking unknown stops the start. Harder: writing a task costs more, and a source can be cited and still misread, or a hedge word avoided; only the reviewer catches a wrong source, so the reviewer step stays. Breaks: every open 1.4 task and module fails ACF005 until the three headings are added (`ackit migrate` adds them empty) and then fails ACF053 past draft until a person fills them. Supersedes: none.
