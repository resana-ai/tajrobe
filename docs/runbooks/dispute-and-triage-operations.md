# Disputes and reports

A mentor or a mentee can open a dispute for 24 hours after a session ends. While it is open, nothing is paid out for that session. Staff decide it on the staff desk of the web app (`/console`), or with the API and a staff token (`tajrobe.ops:read`, `tajrobe.ops:write`).

## Look

1. `GET /v1/ops/disputes` lists what waits; `?done=true` lists what was decided. `GET /v1/ops/reports` does the same for reports about people.
2. Check who came. Joining from the session page records it:

   ```sql
   SELECT role, joined_at, left_at FROM attendance_records WHERE booking_id = '<booking id>' ORDER BY joined_at;
   ```

## Decide

```sh
curl -X POST "$TAJROBE_API/v1/ops/disputes/<dispute id>/decide" -H "Authorization: Bearer $STAFF_TOKEN" \
  -H "Content-Type: application/json" -d '{"refund_percent": 100, "notes": "The mentor did not come."}'
```

`refund_percent` is what goes back to the payer, from 0 to 100. The rest, after Tajrobe's commission, is owed to the mentor. Both people get a notice that the dispute was decided. A second decision on the same dispute answers 409.

For a report, `POST /v1/ops/reports/<id>/decide` takes `notes` and `suspend_mentor`.

## Pay

A decision moves no money. It creates a row in the refunds or payouts list. Make the bank transfer, then enter its reference on the staff desk, or `POST /v1/ops/refunds/<id>/sent` with `{"transfer_ref": "…"}` (`payouts` for a mentor).
