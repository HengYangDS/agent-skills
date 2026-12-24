# Ordering

Ordering covers how a shopper selects items and creates an order for payment.

## Language

**Cart**:
The shopper’s current selection of items for **Checkout**.
_Avoid_: Basket, draft order

**Checkout**:
The step that creates a draft **Order** from the items in a **Cart**.
_Avoid_: Payment, order confirmation

**Order**:
A record of the items selected for purchase at **Checkout**. An **Order** begins as a draft and can exist before payment.
_Avoid_: Cart, payment, receipt
