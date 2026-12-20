# Data Context

Rules for analysing the data in this folder. Read them before writing any query.

Each fact carries its source: **(owner)** was stated by the data owner; **(observed)** was read from `orders.csv`
on 2026-12-19, when it held 3 rows. Anything under "Open questions" is not known yet: ask, do not guess.

## Tables

### `orders` (`orders.csv`)

- **Grain:** in the sample, one row per money movement: a paid order (`status = 'paid'`) or a refund
  (`status = 'refund'`). A refund is its own row with its own `order_id`, and no column links it to the order it
  refunds. (observed in 3 rows; confirm with the owner)
- **Key:** `order_id`, unique and non-null in the sample (observed). A CSV enforces no constraint, so check
  uniqueness again on new extracts.

| Column         | Type              | Meaning                                                                          |
| -------------- | ----------------- | -------------------------------------------------------------------------------- |
| `order_id`     | integer           | Row identifier.                                                                  |
| `customer`     | text              | Customer **name**, not an ID. `'test_account'` is an internal test row (owner).  |
| `amount_cents` | integer           | Integer cents (owner). Refunds are negative (owner). Currency: open.             |
| `status`       | text              | Values seen: `paid`, `refund` (observed). Only `paid` counts as revenue (owner). |
| `created_at`   | date `YYYY-MM-DD` | No time part. Range 2026-12-01 to 2026-12-02 (observed). Time zone: open.        |

## Join paths

There is no other table in this folder, so there is nothing to join. `customer` holds names, not IDs; if a
customer table is added, confirm which of its columns matches `customer` before joining on it.

## Metric definitions

| Metric  | Definition                                                                | Date column                                      | Includes / excludes                                                 |
| ------- | ------------------------------------------------------------------------- | ------------------------------------------------ | ------------------------------------------------------------------- |
| Revenue | `SUM(amount_cents) / 100.0` over `status = 'paid'`, test account excluded | `created_at` (the only date column; unconfirmed) | Only paid rows (owner); excludes `test_account` (owner); no refunds |

```sql
SELECT SUM(amount_cents) / 100.0 AS revenue
FROM orders
WHERE status = 'paid'
  AND customer <> 'test_account';
```

Revenue as the owner defines it is gross of refunds: in the sample, refund rows have `status = 'refund'`, so the
status filter drops them. No net-revenue metric is defined yet (see Open questions).

## Gotchas: things that make numbers wrong

1. **Cents, not currency units.** Divide `amount_cents` by `100.0`, not `100`, or integer division truncates.
2. **Exclude `test_account` from every business metric.** In the sample it is a 99,999-cent paid order; keeping
   it makes revenue 1,012.49 instead of 12.50, about 81 times too high.
3. **Refunds live in the same column, negative.** A `SUM(amount_cents)` without a status filter silently nets
   them in.
4. **Filter revenue on `status = 'paid'`, not on `amount_cents > 0`.** The sign test is not the owner's
   definition and would admit any other status with a positive amount.
5. **`customer` is a name.** Counting customers by distinct name assumes names are unique, which nobody has
   confirmed.

## Tie-out checks

No published figure exists yet to tie out against. These answers were computed with DuckDB from `orders.csv`
on 2026-12-19. They prove a query applies the rules above; they do not prove a business number.

| Question                           | Correct answer                | Wrong answers and their cause                                                               |
| ---------------------------------- | ----------------------------- | ------------------------------------------------------------------------------------------- |
| Revenue, all dates                 | 1,250 cents = 12.50 (order 1) | 1,012.49: test row kept. 7.50: no status filter (1,250 - 500). 1,007.49: no filters at all. |
| Paid orders, test account excluded | 1                             | 2: test row kept.                                                                           |
| Refund total                       | -500 cents = -5.00 (order 3)  | +5.00: sign dropped; refunds are stored negative.                                           |

## Open questions for the data owner

- Which currency is `amount_cents` in?
- Which time zone is `created_at` in, and is it the date revenue is reported by?
- Is there a net-revenue metric (paid minus refunds)? If so, which date does a refund count on?
- What other `status` values occur in the full data?
- Is `test_account` the only internal customer, or is there a naming pattern for others?
- One published figure (for example a month's revenue from finance) to tie out against.

When a number turns out wrong, add the cause as a new gotcha.
