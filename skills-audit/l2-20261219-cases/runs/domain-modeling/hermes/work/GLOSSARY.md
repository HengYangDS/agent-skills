# Sales

The language for a customer assembling a purchase, committing it, and paying for it.

## Language

**Cart**:
A customer's working set of items before commitment. It can be edited or abandoned at any time without consequence.
_Avoid_: Basket, bag

**Checkout**:
The act of committing a **Cart** as an **Order**. It names a transition, not a stored object or a screen.
_Avoid_: Checkout session, order placement (as a noun)

**Order**:
The committed record of what a customer agreed to buy, created by **Checkout**. It has its own identity and a status that advances as it is paid and fulfilled.
_Avoid_: Purchase, transaction
