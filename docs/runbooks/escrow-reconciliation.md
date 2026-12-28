# Reconcile the money

Tajrobe moves no money. Core takes the payment and sends `core.invoice.paid`; Tajrobe writes down who is owed what, and staff make the bank transfers. All entries in `ledger_entries` are positive amounts in toman.

| When | Entries for the item |
|---|---|
| Core reports the payment | `charge` and `hold`, each the full price |
| The item is settled | `release` (the mentor's part) and `commission`, and `refund_due` for what goes back |
| A no-show with a credit | `goodwill_due`, on top of the price |

## Checks

Settled items whose parts do not add up to the price. The answer must be empty:

```sql
SELECT ref_type, ref_id,
       sum(amount_toman) FILTER (WHERE kind = 'hold') AS held,
       sum(amount_toman) FILTER (WHERE kind IN ('release', 'commission', 'refund_due')) AS settled
FROM ledger_entries GROUP BY ref_type, ref_id
HAVING sum(amount_toman) FILTER (WHERE kind IN ('release', 'commission', 'refund_due')) IS NOT NULL
   AND sum(amount_toman) FILTER (WHERE kind = 'hold')
       IS DISTINCT FROM sum(amount_toman) FILTER (WHERE kind IN ('release', 'commission', 'refund_due'));
```

Paid sessions that should have been settled more than an hour ago. The answer must be empty:

```sql
SELECT id, status, dispute_deadline_at FROM session_bookings
WHERE paid_at IS NOT NULL AND escrow_released_at IS NULL
  AND status IN ('completed', 'mentee_no_show', 'mentor_no_show')
  AND dispute_deadline_at < now() - interval '1 hour';
```

## When something is there

- **Sessions wait too long:** the worker settles them every minute. Read its log for `job failed: settlements`, fix the cause and restart `tajrobe-worker`. It catches up by itself.
- **`paid but unknown` or `paid with a different amount or workspace` in the consumer log:** Core has a payment that Tajrobe did not accept. Compare the payment id in Core and return the money there.
- **The parts do not add up:** do not change or delete an entry. Write down the item and its entries, stop its transfer on the staff desk, and have a developer find the cause.
