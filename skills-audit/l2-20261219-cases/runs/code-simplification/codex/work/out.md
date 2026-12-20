# Simplifying `compute_price`

- Renamed `result` to `total` and gave each line a default price of zero. The loop now adds each line in one place. Nonpositive quantities still add zero without reading `unit`.
- Combined the nested coupon checks with `and` and removed the self-assignment. The checks still short-circuit in the original order, which matters for objects with custom comparisons.
- Return zero directly for a negative total. This keeps the original `< 0` comparison and preserves the type of a zero total.

I kept `is_member == True` because a truthy value such as `2` does not qualify. I also kept the per-line subtraction `line - line * 0.1` because multiplying by `0.9` can round differently.

Both existing tests passed before and after the change. A separate comparison against the original matched across 16 carts × 8 membership values × 9 coupons = 1,152 cases. It checked return types and values, exception types and arguments, and the order of recorded item lookups, comparisons, and arithmetic operations.
