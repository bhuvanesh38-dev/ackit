---
type: module
id: M-payments
title: payments
description: Takes payment for placed orders through the payment provider
status: draft
path: payments
generated:
  by: ackit/0.1.0
  at: '2026-11-17T15:14:40Z'
review_by: '2027-05-16T15:14:40Z'
---

# payments

## Scope

Takes payment for a placed order: it asks the payment provider to charge the card, records the result and tells checkout whether the order is paid. It exists so that no other module talks to the provider. It does not price the order (checkout) or hold the product list (catalog).

## Parts

- [flows](flows.md): The runtime behaviour: each main flow step by step, with the components and tables it touches.
- [interfaces](interfaces.md): The entry points (endpoints, screens, jobs, events and scripts) and their contracts.

## Known

<!-- Facts about this module, one bullet each, with where it was checked. -->

## Unknown

- How refunds are started, find: ask the payments owner, blocking: no

## Limitations

Refunds are not described yet; see Unknown.

## Owners

Who is accountable (see [responsibilities](/responsibilities.md)).
