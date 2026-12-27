# ADR 0002: Dual-Timezone Jalali Temporal Engine

- **Status**: Accepted
- **Date**: 2026-10-15
- **Deciders**: Resana Platform Engineering, Tajrobe Core Team

---

## 1. Context

Mentorship consultations on Tajrobe span mentors residing internationally (e.g., Berlin, London, Toronto) and mentees located primarily across Iran (`Asia/Tehran`). Requirements include:
1. Complete elimination of ambiguity across Gregorian and Jalali (Solar Hijri) calendar dates.
2. Preventing off-by-one errors caused by daylight saving time (DST) shifts or regional calendar holidays.
3. Displaying session times simultaneously in the viewer's target timezone and the mentor's local timezone.
4. Ensuring that database storage remains strictly timezone-invariant.

## 2. Decision

We implement a **Dual-Timezone Temporal Engine** (`tajrobe_api.services.availability_engine` and `HolidayCalendar`):
1. **Database & In-Memory Representation**: All start and end timestamps (`starts_at`, `ends_at`, `deadline_at_utc`, `created_at`) are stored exclusively in UTC with timezone-aware `TIMESTAMPTZ` in PostgreSQL and UTC ISO 8601 strings in Valkey.
2. **Dynamic Projection**: The availability query (`GET /v1/mentors/{id}/availability`) accepts a viewer `tz` parameter and projects UTC recurring schedule rules into both:
   - Mentee local time (`Asia/Tehran` by default) with Jalali solar date representation (`Day Month Year, HH:MM`).
   - Mentor local time with their registered IANA timezone.
3. **Holiday Engine**: Official Iranian public holidays are modeled in a versioned `HolidayCalendar` table, allowing automatic slot suppression for national holidays while preserving normal working days for diaspora mentors.

## 3. Consequences

### Positive
- Overlapping booking checks and exclusion constraints (`tstzrange(starts_at, ends_at)`) operate deterministically in UTC without timezone confusion.
- Mentees in Iran view familiar Jalali dates while expatriate mentors view standard Gregorian dates in their local city time.
- Daylight saving changes are handled automatically through standard `zoneinfo` tzdata updates without modifying stored rows.

### Negative & Mitigations
- Additional formatting and projection overhead on availability responses: mitigated by Valkey 60-second availability caching (`mentor_avail:{id}:{tz}`).

## 4. Compliance

- Conforms to **Engineering Handbook §6.5 (Time, Timezones, and Jalali Calendar)**.
- Conforms to **Spec §4.3 (tajrobe-scheduling)**.
