# Ordering

Ordering covers how a shopper’s selection becomes a request to buy those items.

## Language

**Cart**:
The collection of items a shopper can add to or change before **Checkout**.
_Avoid_: Basket, draft order

**Checkout**:
The step that creates a draft **Order** from the items in a **Cart**. Payment is a separate step.
_Avoid_: Payment, order

**Order**:
The record of a shopper’s request to buy the items selected at **Checkout**. It has its own identity and status, even while still an unpaid draft.
_Avoid_: Cart, receipt
