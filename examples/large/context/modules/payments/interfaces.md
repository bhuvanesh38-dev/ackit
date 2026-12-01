---
type: module-part
title: payments interfaces
status: draft
module: M-payments
part: interfaces
generated:
  by: ackit/2.0.0
  at: '2026-12-01T12:00:23Z'
review_by: '2027-05-30T12:00:23Z'
---

# payments interfaces

## Boundary

- Covers: The entry points (endpoints, screens, jobs, events and scripts) and their contracts.
- Not here: The runtime behaviour: each main flow step by step, with the components and tables it touches. -> `flows`
- Not here: The modules this one uses and those that use it, the external services and vendors, and the configuration it reads. -> `dependencies`

## Entry points

- `POST /payments/charge`: request `{order_id, amount}`, response `{status: paid|declined}`; called by checkout only.

## Known

none

## Unknown

none
