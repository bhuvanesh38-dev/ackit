---
type: product
title: ackit
description: Why the kit exists and for whom
status: draft
generated:
  by: ackit/0.1.0
  at: '2026-11-17T15:12:45Z'
---

# ackit

## Purpose

Agents (and people) work better when a repository carries its own small, typed, checkable context: what the product is, how to build and test it, which rules never bend and why, what was decided and why, and what happened in each working session. ackit defines that as a standard (ACF 2.0) and ships the tools to scaffold, validate, and turn it into role prompts. Since 2.0 it is also a knowledge base organised by code module: one basic task as the only work unit, a check that finished work leaves its knowledge in the module, and read-only boards; planning (epics, sprints, releases, dates) stays in the team's tracker.

## Users

- Developers and teams adopting agent context in any repository, big or small.
- Workflow orchestrators that start agent jobs and need a gate and a prompt per role.
- Agents themselves, which read the entry file first and load the rest on demand.

## Goals

- One spec any tool can implement; a reference validator with exit codes for CI.
- Every document type has a template, rules for the document, and an owner.
- A role prompt can be generated for any role from the bundle alone.
- Adopting needs one command and answers only to what cannot be inferred.
- Work leaves its knowledge behind: each task and module says what is known (with its source), what is not and its limits, and a task closes with evidence or a person's reason.

## Non-goals

- No hosting, no network service, no vendor, host or ticket-tool lock-in.
- Not an agent runner; it supplies context and gates, an orchestrator runs jobs.
- Not a planner: no epics, sprints, releases, dates or capacity, and no two-way tracker sync; the tracker keeps those and the kit links to it through `tracker_refs`.
- No organisation-specific content in the core; that lives in adopter overlays.
