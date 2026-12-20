# Sales

The customer's path from choosing goods to owning a paid order.

## Language

**Cart**:
A mutable working set of items a customer is considering buying, which exists only before purchase and carries no identity or status.
_Avoid_: Basket, bag, checkout, draft order

**Checkout**:
The act of turning a **Cart** into an **Order**: its items are copied into a new **Order** that awaits payment. It is an operation, not a thing, so it cannot be stored, referenced, or owned, and "a checkout" never means the items or the resulting order.
_Avoid_: Checkout session, checkout page as a state holder, "in the checkout" (for the **Cart**)

**Order**:
A commitment to buy the items captured at **Checkout**, identified by its own id and tracked by status; it is created as a draft and becomes paid through payment, independent of the **Cart** afterwards.
_Avoid_: Purchase, transaction, "cart", "checkout"
