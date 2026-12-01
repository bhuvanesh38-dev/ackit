---
type: decision
id: ADR-0035
title: A module may exclude paths
status: accepted
date: '2026-12-01'
generated:
  by: ackit/1.4.0
  at: '2026-12-01T07:56:12Z'
verified:
- by: human:kit-owner
  at: '2026-12-01T09:03:50Z'
history:
- proposed
- status: accepted
  at: '2026-12-01T09:03:50Z'
  by: human:kit-owner
---

## Context

A module's `path` names the directories or files it owns (ADR-0025). The pilots showed a module that is "everything in a shared package except the part another module owns": with `path` alone the module can only list every file it does own, and the list goes stale as files are added (06-journal, 2026-12-01, owner answers to the open questions).

## Options

1. File lists in `path` only: no new field. Cost: a concern inside a shared package needs every file named, and the list rots.
2. A new optional field `path_exclude: [glob, ...]` on `module`, read wherever the module's paths are read: "everything in `path` except these". Cost: one more field to check and describe.
3. Exclusion syntax inside `path` (a leading `!`): one field. Cost: it changes the meaning of existing values and every reader of `path` must parse it.

## Decision

Option 2. A module may carry `path_exclude`, a non-empty list of distinct relative globs, each written with `/`: no surrounding spaces or control characters, no leading `/`, `\` or `~`, no drive letter, no `..` segment; ACF029 checks the shape as it does `path`. `ackit module show` prints it (text and JSON). The kit core runs no git (ADR-0016), so no command selects commits by it; a consumer such as the history tool of an adopter reads it.

## Why

It keeps `path` unchanged and its readers unaffected, and states the exclusion where a reader of the module looks. A separate field is checked with the same shape rule as `path`, so a bad value fails early.

## Consequences

Easier: a module inside a shared package is described by one `path` and a short exclusion list. Harder: a reader that selects files by `path` must also apply `path_exclude`; the kit does not. The globs are not evaluated by the kit, only checked for shape. Amends: ADR-0025 (the module's fields). Supersedes: none.
