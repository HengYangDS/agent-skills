# Glossary

The purchasing vocabulary shared by the team: what a customer selects before buying, what gets recorded once they commit to buying, and the move between the two.

## Language

**Cart**:
A mutable, pre-purchase selection of items with a running total. A **Cart** has no identity of its own and exists only while the customer is still choosing; it becomes an **Order** through **Checkout**.
_Avoid_: basket, bag

**Order**:
An identified purchase record with a status, created from the items of a **Cart**. An **Order** starts as a draft and is what payment and everything after it refer to.
_Avoid_: purchase, transaction

**Checkout**:
The action that turns a **Cart** into a draft **Order**. Say "during **Checkout**" or "the **Checkout** step"; the screen where it happens is the **Checkout page**.
_Avoid_: checkout as a state or a place ("in checkout", "at checkout")

## Needs ADR

**Order**: when an **Order** comes into existence. Today **Checkout** creates a draft **Order** before payment, so an unpaid order already has an identity and a status; the alternative is that an **Order** exists only once payment succeeds and the **Cart** stays a **Cart** until then. Choose one deliberately and record why.

**Cart**: what happens to a **Cart** after **Checkout**. Today it is not said whether the **Cart** is emptied, kept or discarded once it has produced an **Order**; the answer decides whether a customer can check out the same **Cart** twice.
