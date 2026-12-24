# Storefront

The shopping and purchasing context: how a customer's intended purchases become a recorded order.

## Language

**Cart**:
A temporary, mutable set of items a customer intends to buy. A **Cart** has no identity or status of its own and is not a record of anything agreed.
_Avoid_: Basket, bag, draft order

**Checkout**:
The act of turning a **Cart** into an **Order**. It is a process, not a thing: there is no "a checkout" to store, list or pass around.
_Avoid_: Checkout as a synonym for **Order**, checkout page, checkout record

**Order**:
The durable record of a customer's commitment to buy a set of items, created by **Checkout**. An **Order** has its own identity and a status that moves from draft to paid.
_Avoid_: Purchase, transaction, sale

## Pending ADR

**Order** needs an ADR: an **Order** is created in draft status at **Checkout**, before payment, rather than only after payment succeeds. This is a deliberate, hard-to-reverse choice (persisted status, identifiers issued before payment) and a future reader will wonder why unpaid drafts are called **Orders**.
