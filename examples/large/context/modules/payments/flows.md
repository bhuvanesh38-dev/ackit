---
type: module-part
title: payments flows
status: draft
module: M-payments
part: flows
generated:
  by: ackit/2.0.0
  at: '2026-12-01T12:00:23Z'
review_by: '2027-05-30T12:00:23Z'
---

# payments flows

## Boundary

- Covers: The runtime behaviour: each main flow step by step, with the components and tables it touches.
- Not here: The entry points (endpoints, screens, jobs, events and scripts) and their contracts. -> `interfaces`
- Not here: The tables and columns the module owns or reads, their keys and relations, and the migrations that made them. -> `data`

## Flow: pay for an order

1. Checkout calls the charge entry point with the order id and amount (see [interfaces](interfaces.md)).
2. Payments asks the provider to charge the card and waits for its answer.
3. Payments records the result and returns paid or declined to checkout.

## Known

none

## Unknown

none
