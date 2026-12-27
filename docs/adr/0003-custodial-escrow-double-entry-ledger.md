# ADR 0003: Custodial Escrow Double-Entry Ledger Architecture

- **Status**: Accepted
- **Date**: 2026-10-15
- **Deciders**: Resana Platform Engineering, Tajrobe Core Team

---

## 1. Context

Tajrobe operates a paid marketplace where mentees pay for consultations upfront, but funds cannot be disbursed immediately to mentors:
1. Protection against mentor no-shows and poor connection quality requires funds to be held securely in platform escrow.
2. The platform retains an 18% (Standard) or 12% (Tajrobe Pro) commission on completed offerings.
3. Both parties have a 24-hour dispute window following session completion before funds can be released for payout.
4. Financial balance inconsistencies (e.g. money created or lost in settlement) are unacceptable.

## 2. Decision

We implement a **Double-Entry Custodial Ledger** (`tajrobe_payouts` schema, `LedgerEntry` model, and `LedgerService`):
1. **Zero-Sum Invariant**: Every financial operation must consist of balanced debit and credit entries such that:
   $$\sum \text{amount\_toman} = 0$$
2. **State Machine Flow**:
   - **Payment Confirmation**: Upon `core.invoice.paid` webhook, mentee is debited (`buyer_charge`, $-X$) and escrow is credited (`escrow_hold`, $+X$).
   - **Dispute Window**: Booking enters `completed` status with a 24-hour dispute timer.
   - **Escrow Settlement**: Upon expiry of dispute window, escrow is debited ($-X$), mentor account is credited ($+(1 - \text{commission}) \times X$), and platform fee is credited ($+\text{commission} \times X$).
   - **Refunds**: If cancelled or refunded per policy, escrow is debited ($-X$) and mentee is credited ($+X$).
3. **Idempotency**: All ledger insertions enforce unique `idempotency_key` constraints to prevent duplicate ledger transactions from replayed webhook events.

## 3. Consequences

### Positive
- Strict mathematical integrity: ledger audits can verify that total platform liabilities equal total custodial assets at any point in time.
- Resilient against network retries: webhook replays or worker restarts cannot double-credit mentors or double-charge mentees.
- Clean separation between transactional session state (`tajrobe_api`) and financial settlement (`tajrobe_payouts`).

### Negative & Mitigations
- Increased storage footprint (multiple rows per financial event): mitigated by database partitioning and read-model archiving.

## 4. Compliance

- Conforms to **Engineering Handbook §6.6 (Money and Transactions)**.
- Conforms to **Spec §4.4 (tajrobe-payouts)** and **Spec §5 (State Machines)**.
