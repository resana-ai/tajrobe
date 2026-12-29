# Data Model Specification: Tajrobe Mentorship Marketplace

**Branch**: `001-tajrobe-mvp` | **Date**: 2026-10-11 | **Status**: Approved

This document details the database schemas, entity definitions, constraints, relationships, and state transitions for the Tajrobe platform, fulfilling Phase 1 of the implementation plan.

---

## 1. Relational Entity-Relationship Diagram

```mermaid
erDiagram
    MentorProfile ||--o{ Offering : "configures"
    MentorProfile ||--o{ AvailabilityRule : "defines"
    MentorProfile ||--o{ AvailabilityException : "overrides"
    MentorProfile ||--o{ PayoutRecord : "receives"
    
    Offering ||--o{ SlotHold : "temporarily reserved by"
    Offering ||--o{ SessionBooking : "booked as"
    Offering ||--o{ QuestionThread : "questions submitted to"
    
    SessionBooking ||--o{ AttendanceRecord : "tracks attendance"
    SessionBooking ||--o| SessionNote : "concludes with"
    SessionBooking ||--o| Review : "rated by"
    SessionBooking ||--o| DisputeRecord : "disputed via"
    SessionBooking ||--o| PayoutRecord : "settled via"
    
    MentorProfile ||--o{ OfficeHour : "hosts"
```

---

## 2. Entity Schemas & Validation Rules

### 2.1 `mentor_profiles`
Represents an onboarded, vetted mentor.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK, default `gen_random_uuid()` | Unique mentor identifier |
| `user_id` | `VARCHAR(64)` | UNIQUE, NOT NULL, Indexed | Resana Core user ID (from OIDC) |
| `display_name` | `VARCHAR(100)` | NOT NULL | Public display name |
| `headline` | `VARCHAR(200)` | NOT NULL | Professional title (e.g., "Senior Backend @ Berlin") |
| `bio` | `TEXT` | NOT NULL | Mentor biography & domain background |
| `years_experience` | `SMALLINT` | NOT NULL, CHECK `years_experience >= 0` | Total professional experience |
| `industry` | `VARCHAR(100)` | NOT NULL | Industry category (e.g., "Fintech", "E-commerce") |
| `company_display_mode` | `VARCHAR(20)` | NOT NULL, DEFAULT `'named'` | `'named'`, `'industry_only'`, or `'hidden'` |
| `company_name` | `VARCHAR(100)` | NULLABLE | Current employer name (if named) |
| `verified_work_email` | `BOOLEAN` | NOT NULL, DEFAULT `FALSE` | Affiliation verification status |
| `rating_bayesian` | `NUMERIC(3,2)` | NOT NULL, DEFAULT `5.00` | Bayesian weighted score (1.00–5.00) |
| `total_sessions_completed`| `INTEGER` | NOT NULL, DEFAULT `0` | Verified completed sessions |
| `timezone` | `VARCHAR(50)` | NOT NULL, DEFAULT `'Asia/Tehran'` | IANA timezone (e.g., `'Europe/Berlin'`) |
| `vacation_mode` | `BOOLEAN` | NOT NULL, DEFAULT `FALSE` | Toggle pausing new bookings |
| `vacation_return_date` | `DATE` | NULLABLE | Expected return date |
| `sheba_payee_id` | `VARCHAR(64)` | NULLABLE | Core billing payee reference |
| `is_active` | `BOOLEAN` | NOT NULL, DEFAULT `FALSE` | Profile published status |
| `created_at` | `TIMESTAMPTZ` | NOT NULL, DEFAULT `NOW()` | Record creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL, DEFAULT `NOW()` | Record modification timestamp |

---

### 2.2 `offerings`
Mentorship formats and services offered by a mentor.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK, default `gen_random_uuid()` | Unique offering identifier |
| `mentor_id` | `UUID` | FK `mentor_profiles(id)` ON DELETE CASCADE | Parent mentor profile |
| `offering_type` | `VARCHAR(20)` | NOT NULL | `'session_1on1'`, `'office_hour'`, `'short_question'` |
| `title` | `VARCHAR(150)` | NOT NULL | Offering title |
| `description` | `TEXT` | NOT NULL | Detailed offering overview |
| `duration_minutes` | `SMALLINT` | NOT NULL, CHECK `duration_minutes IN (15, 30, 45, 60, 90)` | Session duration |
| `price_toman` | `INTEGER` | NOT NULL, CHECK `price_toman >= 0` | Price in Toman (0 = Free) |
| `language` | `VARCHAR(10)` | NOT NULL, DEFAULT `'fa'` | `'fa'`, `'en'`, or `'both'` |
| `intake_questions` | `JSONB` | NOT NULL, DEFAULT `'[]'::jsonb` | Up to 5 pre-session questions |
| `is_active` | `BOOLEAN` | NOT NULL, DEFAULT `TRUE` | Availability toggle |
| `created_at` | `TIMESTAMPTZ` | NOT NULL, DEFAULT `NOW()` | Timestamp |

---

### 2.3 `availability_rules` & `availability_exceptions`
Recurring weekly rules and specific date overrides.

```sql
CREATE TABLE availability_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    mentor_id UUID NOT NULL REFERENCES mentor_profiles(id) ON DELETE CASCADE,
    day_of_week SMALLINT NOT NULL CHECK (day_of_week BETWEEN 0 AND 6), -- 0=Sat, 6=Fri
    start_time_local TIME NOT NULL,
    end_time_local TIME NOT NULL,
    buffer_minutes SMALLINT NOT NULL DEFAULT 15,
    daily_max_sessions SMALLINT NOT NULL DEFAULT 4,
    CHECK (start_time_local < end_time_local)
);

CREATE TABLE availability_exceptions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    mentor_id UUID NOT NULL REFERENCES mentor_profiles(id) ON DELETE CASCADE,
    exception_date DATE NOT NULL,
    is_available BOOLEAN NOT NULL DEFAULT FALSE,
    start_time_local TIME NULL,
    end_time_local TIME NULL,
    reason VARCHAR(150) NULL
);
```

---

### 2.4 `slot_holds`
Temporary 10-minute hold reservation.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK, default `gen_random_uuid()` | Hold identifier |
| `offering_id` | `UUID` | FK `offerings(id)` | Offering reserved |
| `mentor_id` | `UUID` | FK `mentor_profiles(id)` | Mentor reserved |
| `mentee_id` | `VARCHAR(64)` | NOT NULL | Resana Core user ID of mentee |
| `start_time_utc` | `TIMESTAMPTZ` | NOT NULL | Slot start time in UTC |
| `end_time_utc` | `TIMESTAMPTZ` | NOT NULL | Slot end time in UTC |
| `expires_at_utc` | `TIMESTAMPTZ` | NOT NULL | Hold expiration (start + 10 mins) |
| `status` | `VARCHAR(20)` | NOT NULL, DEFAULT `'active'` | `'active'`, `'converted'`, `'expired'` |

---

### 2.5 `session_bookings`
The primary contractual entity for a confirmed or in-progress session.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK, default `gen_random_uuid()` | Booking identifier |
| `booking_code` | `VARCHAR(16)` | UNIQUE, NOT NULL | Human-friendly reference code (e.g., `TJB-84920`) |
| `offering_id` | `UUID` | FK `offerings(id)` | Offering reference |
| `mentor_id` | `UUID` | FK `mentor_profiles(id)` | Mentor reference |
| `mentee_id` | `VARCHAR(64)` | NOT NULL, Indexed | Resana Core mentee ID |
| `start_time_utc` | `TIMESTAMPTZ` | NOT NULL, Indexed | Scheduled start time |
| `end_time_utc` | `TIMESTAMPTZ` | NOT NULL | Scheduled end time |
| `price_toman_snapshotted` | `INTEGER` | NOT NULL | Exact price agreed at booking |
| `cancellation_policy` | `JSONB` | NOT NULL | Policy terms snapshot |
| `status` | `VARCHAR(25)` | NOT NULL, DEFAULT `'confirmed'` | Lifecycle state (see transitions below) |
| `meeting_url_primary` | `VARCHAR(500)` | NOT NULL | Google Meet URL |
| `meeting_url_fallback` | `VARCHAR(500)` | NOT NULL | Skyroom URL |
| `pre_session_goal` | `TEXT` | NOT NULL | Mentee goal statement |
| `pre_session_files` | `JSONB` | NOT NULL, DEFAULT `'[]'::jsonb` | Uploaded resume URLs (purged in 7 days) |
| `payment_session_id` | `VARCHAR(64)` | NULLABLE | Core billing checkout ID |
| `escrow_held` | `BOOLEAN` | NOT NULL, DEFAULT `TRUE` | Funds held in escrow flag |
| `escrow_released_at` | `TIMESTAMPTZ` | NULLABLE | Fund release timestamp |
| `dispute_deadline_at` | `TIMESTAMPTZ` | NULLABLE | 24 hours post-completion |
| `created_at` | `TIMESTAMPTZ` | NOT NULL, DEFAULT `NOW()` | Booking creation timestamp |

#### State Transitions: `session_bookings.status`

```mermaid
stateDiagram-v2
    [*] --> held : Slot Selected (10-min TTL)
    held --> confirmed : Free Offering Confirmed
    held --> awaiting_payment : Paid Offering (Checkout Initiated)
    held --> cancelled : Hold Expired
    awaiting_payment --> confirmed : core.invoice.paid Received
    awaiting_payment --> cancelled : Payment Failed / Timeout
    
    confirmed --> in_progress : Scheduled Start (T-15m)
    confirmed --> cancelled : Cancelled (≥24h or <24h)
    confirmed --> rescheduled : Connection Problem / Reschedule
    
    in_progress --> completed : Mutual Confirm or Auto-Close (2h)
    in_progress --> mentee_no_show : Absent 15m (Mentee)
    in_progress --> mentor_no_show : Absent 15m (Mentor)
    
    completed --> disputed : Dispute Filed (<24h)
    completed --> settled : Funds Released (≥24h)
    
    disputed --> settled : Trust Team Cleared
    disputed --> refunded : Trust Team Refunded
```

---

### 2.6 `attendance_records`
Logs arrival and participation timestamps for both parties.

```sql
CREATE TABLE attendance_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    booking_id UUID NOT NULL REFERENCES session_bookings(id) ON DELETE CASCADE,
    user_id VARCHAR(64) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('mentee', 'mentor')),
    joined_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    left_at TIMESTAMPTZ NULL
);
```

---

### 2.7 `session_notes` & `reviews`

```sql
CREATE TABLE session_notes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    booking_id UUID UNIQUE NOT NULL REFERENCES session_bookings(id) ON DELETE CASCADE,
    mentor_notes TEXT NOT NULL,
    action_items JSONB NOT NULL DEFAULT '[]'::jsonb, -- [{id, title, completed: false, due_date}]
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE reviews (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    booking_id UUID UNIQUE NOT NULL REFERENCES session_bookings(id) ON DELETE CASCADE,
    mentor_id UUID NOT NULL REFERENCES mentor_profiles(id),
    mentee_id VARCHAR(64) NOT NULL,
    rating SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review_text TEXT NOT NULL,
    mentor_reply TEXT NULL,
    is_published BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

### 2.8 `question_threads`
Asynchronous short Q&A threads with 72-hour SLAs.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK, default `gen_random_uuid()` | Question thread identifier |
| `offering_id` | `UUID` | FK `offerings(id)` | Q&A offering reference |
| `mentor_id` | `UUID` | FK `mentor_profiles(id)` | Mentor recipient |
| `mentee_id` | `VARCHAR(64)` | NOT NULL | Mentee inquirer |
| `question_text` | `VARCHAR(1500)`| NULLABLE | Text question (max 1500 chars) |
| `question_audio_url` | `VARCHAR(500)` | NULLABLE | Audio question URL (max 3 mins) |
| `price_toman` | `INTEGER` | NOT NULL | Price held in escrow |
| `status` | `VARCHAR(20)` | NOT NULL, DEFAULT `'pending'` | `'pending'`, `'answered'`, `'declined'`, `'refunded'` |
| `deadline_at_utc` | `TIMESTAMPTZ` | NOT NULL | 72 hours from submission |
| `answer_text` | `TEXT` | NULLABLE | Mentor answer text |
| `answer_audio_url` | `VARCHAR(500)` | NULLABLE | Mentor answer audio |
| `answered_at` | `TIMESTAMPTZ` | NULLABLE | Timestamp answered |
| `created_at` | `TIMESTAMPTZ` | NOT NULL, DEFAULT `NOW()` | Timestamp created |

---

### 2.9 `outbox_events` (Transactional Outbox Pattern)

```sql
CREATE TABLE outbox_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type VARCHAR(100) NOT NULL, -- e.g. tajrobe.session.booked
    aggregate_type VARCHAR(50) NOT NULL, -- e.g. session_booking
    aggregate_id VARCHAR(64) NOT NULL,
    payload JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    published_at TIMESTAMPTZ NULL,
    retry_count INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX idx_outbox_unpublished ON outbox_events(created_at) WHERE published_at IS NULL;
```

---

### 2.10 `ledger_entries` (Double-Entry Escrow Ledger)

Every financial transaction across bookings, office-hour seats, and short questions creates balanced double-entry ledger records.

```sql
CREATE TABLE ledger_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ref_type VARCHAR(30) NOT NULL CHECK (ref_type IN ('booking', 'seat', 'question')),
    ref_id UUID NOT NULL,
    kind VARCHAR(30) NOT NULL CHECK (kind IN ('charge', 'hold', 'release', 'commission', 'refund', 'payout', 'adjustment')),
    amount_toman INTEGER NOT NULL CHECK (amount_toman >= 0),
    party VARCHAR(20) NOT NULL CHECK (party IN ('mentee', 'mentor', 'platform')),
    billing_ref VARCHAR(100) NULL,
    idempotency_key VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_ledger_ref ON ledger_entries(ref_type, ref_id);
CREATE INDEX idx_ledger_idempotency ON ledger_entries(idempotency_key);
```

