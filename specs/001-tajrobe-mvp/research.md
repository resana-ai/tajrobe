# Research & Architectural Decisions: Tajrobe MVP

**Branch**: `001-tajrobe-mvp` | **Date**: 2026-10-11 | **Status**: Approved

This document captures the architectural decisions, evaluations, and implementation patterns for the **Tajrobe Mentorship Marketplace MVP**, fulfilling Phase 0 of the implementation planning process.

---

## 1. Monorepo Structure & Package Topology

- **Decision**: Adopt a standardized multi-app monorepo structure containing `apps/api` (FastAPI REST & MCP server), `apps/worker` (asynchronous event consumer & scheduler), `apps/web` (Next.js 16 frontend), `packages/py-common` (shared domain primitives and database base classes), and `packages/ts-config` (shared TypeScript configuration).
- **Rationale**:
  - Directly matches the mandated architecture in the [`resana-ai/engineering-handbook.md`](../../docs/rules/engineering-handbook.md) (§5).
  - Isolates frontend runtime (Node.js 24) from backend services (Python 3.14).
  - Enables independent OCI container builds for web, api, and worker without circular dependencies.
- **Alternatives Considered**:
  - *Separate repositories*: Rejected because cross-service schema synchronization between API and worker would introduce version drift and slow down development during MVP.
  - *Single monolithic web+api project*: Rejected because Next.js API routes lack asynchronous SQLAlchemy pooling, Alembic migrations, and Python 3.14 performance mandated by the Engineering Handbook.

---

## 2. Backend Framework & Data Persistence Layer

- **Decision**: Python 3.14, FastAPI 0.142, Pydantic 2.13, SQLAlchemy 2.1 with `asyncpg` driver, and Alembic migrations targeting PostgreSQL 18 with CloudNativePG. Package management managed strictly with `uv`.
- **Rationale**:
  - Adheres to the non-negotiable Engineering Contract (§6 of the handbook).
  - Asynchronous I/O is critical for handling concurrent slot reservations, WebSocket/SSE attendance streams, and external platform webhooks.
  - Pydantic v2 ensures sub-millisecond serialization speeds for high-volume search queries and schema validation.
- **Alternatives Considered**:
  - *Django / Django REST Framework*: Rejected due to heavyweight ORM footprint and lack of native FastAPI OpenAPI typing.
  - *Synchronous psycopg*: Rejected because blocking calls degrade event loop throughput under concurrent booking spikes.

---

## 3. Atomic 10-Minute Slot Holding & Concurrency Control

- **Decision**: Two-tiered reservation strategy:
  1. *Temporary Hold (10 minutes)*: Valkey atomic key acquisition with TTL (`SET mentor:{id}:slot:{timestamp} mentee:{id} EX 600 NX`) combined with a persistent `slot_holds` table in PostgreSQL.
  2. *Booking Finalization*: Atomic database transaction with `SELECT FOR UPDATE` on the slot interval to guarantee zero double-bookings before persisting the `SessionBooking`.
- **Rationale**:
  - Ensures high-throughput concurrency safety. When hundreds of users view popular mentor slots, Redis/Valkey absorbs reservation contention without exhausting PostgreSQL transaction locks.
  - The 10-minute TTL guarantees automatic lock expiration if a user abandons checkout without requiring cron sweeps.
- **Alternatives Considered**:
  - *Pure database row-level locking without Valkey*: Rejected due to lock contention and connection starvation on database connection pools during high-traffic booking drops.
  - *Optimistic concurrency via version checks alone*: Rejected because rollbacks during checkout would result in poor user experience if two users complete payment simultaneously.

---

## 4. Dual-Timezone Normalization & Jalali Calendar Computation

- **Decision**: 
  - Store all timestamps in PostgreSQL as `TIMESTAMPTZ` normalized to UTC.
  - Mentors configure availability in their native IANA timezone (e.g., `Europe/Berlin`, `Asia/Tehran`).
  - Calculate dynamic UTC offsets based on the target session date using Python's `zoneinfo` module to correctly handle daylight saving transitions.
  - Render dates on the client side using Persian Jalali calendar conversions (`jdatetime` on backend, `@resana/ui` / `date-fns-jalali` on frontend).
  - Implement a dedicated `HolidayCalendar` service pre-seeded with Iranian national holidays for 1405 SH.
- **Rationale**:
  - Iran abolished daylight saving time in 2022, whereas Europe still observes DST. A mentor in Berlin will have a different UTC offset in winter (UTC+1) than in summer (UTC+2), whereas Tehran remains fixed at UTC+3:30. Storing in UTC and converting per-date eliminates scheduling offsets.
  - Persian job seekers think in Jalali dates (e.g., پنج‌شنبه ۲۴ آبان) and Saturday-to-Friday working weeks.
- **Alternatives Considered**:
  - *Storing wall-clock local times*: Rejected because timezone shifts and DST changes lead to corrupt historical records and inaccurate reminders.

---

## 5. Escrow Checkout, Dispute Buffers & Marketplace Payouts

- **Decision**: 
  - Integrate with Resana Core `billing` Platform API (`/platform/v1/checkout-sessions` and `/platform/v1/payouts`).
  - Mentee checkout initializes an escrow hold with `hold: true` and `payee_id: mentor_sheba_id`.
  - Upon session completion (attendance verified + mutual confirmation or 2-hour auto-close), an asynchronous timer initiates a 24-hour dispute window.
  - If no dispute is filed within 24 hours, the `tajrobe-worker` triggers `/platform/v1/payouts` to disburse funds (minus platform commission) to the mentor's Sheba account.
  - Provide a local mock adapter for development/testing so Tajrobe functions independently without the live Core Billing cluster.
- **Rationale**:
  - Satisfies Constitution Principle I (Trust in Marketplace Custody).
  - Prevents fraudulent off-platform transactions and guarantees mentee satisfaction before money leaves the platform.
- **Alternatives Considered**:
  - *Direct payment gateway integration without Core*: Rejected because Resana Core centralized billing handles legal compliance, e-namad, tax withholding, and Sheba bank settlement for all 17 products.

---

## 6. Attendance Witnessing & Meeting Platform Dual-Redundancy

- **Decision**:
  - The Tajrobe session interface acts as an Attendance Witness: when a participant clicks "Join Meeting", client-side instrumentation logs an immutable `AttendanceRecord` (session ID, user ID, role, timestamp) to the API.
  - The session room presents the primary meeting link (Google Meet) alongside a domestic platform fallback link (Skyroom).
  - A prominent "Connection Problem" button allows either party to trigger an automatic blameless reschedule if connectivity fails within the first 15 minutes.
  - Recording is disabled by default; only permitted if both participants provide explicit pre-session affirmative consent stored in `session_consents`.
- **Rationale**:
  - Unstable international bandwidth in Iran can block Google Meet. Skyroom provides domestic CDN routing within the National Information Network (NIN).
  - An immutable attendance witness prevents false no-show claims when disputes arise.
- **Alternatives Considered**:
  - *Host our own WebRTC SFU (LiveKit) for MVP*: Rejected as premature complexity for MVP; deferred to Post-MVP per the specification.

---

## 7. Anti-Disintermediation & PII Protection

- **Decision**: Implement a server-side and client-side sanitization pipeline that runs regex pattern matching against pre-session messages and questions to mask:
  - Iranian mobile numbers (`09\d{9}`, `\+989\d{9}`)
  - 16-digit debit/credit card numbers (`\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b`)
  - Iranian Sheba numbers (`IR\d{24}`)
  - Direct contact handles (Telegram `@username`, WhatsApp links)
- **Rationale**:
  - Protects mentees from off-platform advance-fee scams and ensures marketplace sustainability.
  - Satisfies Constitution Principle VI.
- **Alternatives Considered**:
  - *LLM-based message classification*: Evaluated and rejected as too slow and expensive for real-time form inputs. Regex is deterministic, executes in <1ms, and is fully testable.

---

## 8. Model Context Protocol (MCP) Server Architecture

- **Decision**: Implement a native MCP server in `apps/api` using the Model Context Protocol Python SDK, mounted at `/mcp` with SSE transport, exposing 4 standard tools:
  1. `search_mentors(role, skill, language, max_price)`
  2. `get_mentor_availability(mentor_id, days_ahead)`
  3. `hold_slot(mentor_id, slot_start, mentee_id)`
  4. `book_session(hold_id, notes, attachments)`
- **Rationale**:
  - Allows autonomous career agents like Resana Jooya and Masir to assist users in discovering mentors and reserving practice sessions directly from AI chat interfaces.
  - Marking `book_session` with human-in-the-loop confirmation (`critical` level) ensures financial safety.
- **Alternatives Considered**:
  - *Custom JSON-RPC API*: Rejected because MCP is the organization-wide standard for agent integration across Resana.

---

## 9. Frontend Architecture, Design Tokens & Offline Typography

- **Decision**: 
  - Next.js 16 App Router with React 19, TypeScript 7, and Tailwind CSS 4.
  - Theming: Three first-class modes (`day`, `night`, `dark-blue`) controlled via `data-theme` attribute on `<html>`. An inline anti-FOUC script executes in the root layout prior to React hydration.
  - Typography: Packaged offline font files in `public/fonts/` (`IRANYekan` for Persian/RTL and `Cube` for English/LTR). Zero external CDN or Google Fonts requests.
  - Internationalization: JSON dictionaries (`apps/web/src/dictionaries/fa.json` and `en.json`) with bilingual string lookups. Zero hardcoded UI text.
  - Layout: Standardized sticky navbar with theme/language popovers and the canonical Resana 4-column footer.
- **Rationale**:
  - Strictly adheres to [`docs/rules/theme-and-i18n.md`](../../docs/rules/theme-and-i18n.md) and [`docs/rules/design-system-complete.md`](../../docs/rules/design-system-complete.md).
- **Alternatives Considered**:
  - *Client-side CSS-in-JS (styled-components)*: Rejected due to runtime performance overhead and incompatibility with Next.js Server Components.

---

## 10. Multi-Tier Testing & Validation Strategy

- **Decision**:
  - *Unit Testing*: pytest with pytest-asyncio and Hypothesis for backend domain logic (target ≥ 85% coverage); Vitest + React Testing Library for frontend components (target ≥ 80% coverage).
  - *Integration Testing*: Testcontainers executing real PostgreSQL 18 and Valkey instances during CI runs.
  - *Contract Testing*: Schemathesis executing against OpenAPI schemas to detect 5xx crashes and spec regressions.
  - *End-to-End Testing*: Playwright test suites executing both Persian and English user flows (discovery, slot hold, booking, session join, and review submission) across desktop and mobile viewports.
  - *Accessibility Testing*: `@axe-core/playwright` audits integrated into Playwright runs ensuring WCAG 2.2 AA compliance.
- **Rationale**:
  - Enforces Constitution Principle VII and Definition of Done.
