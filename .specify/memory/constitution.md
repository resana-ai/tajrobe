<!--
Sync Impact Report:
- Version change: Initial adoption → 1.0.0
- List of modified principles:
  * N/A (Initial ratification)
- Added sections:
  * Core Principles (I. Trust in Marketplace Custody & Escrow Delivery, II. Authentic Human Credibility & Commercial Neutrality, III. Dual-Timezone, Jalali Temporal Alignment & Domestic Resilience, IV. Full-Stack Completeness, Operational Independence & Working Connectivity, V. Resana Ecosystem Interoperability & Unified Design Standard, VI. Privacy, Dual-Consent Recording & Anti-Disintermediation Safety, VII. Comprehensive Multi-Tier Testing, Quality Gates & Continuous Verification)
  * Architecture & Engineering Standards (1. Technology Stack & Component Topology, 2. Data Persistence, Isolation & Transactional Outbox, 3. Platform Integration, API Contracts & MCP, 4. Container & Infrastructure Security)
  * Development Workflow & Quality Gates (1. Source Control & Release Governance, 2. Zero-Downtime Database Evolutions, 3. Definition of Done)
  * Governance (1. Supremacy of the Constitution, 2. Amendment Procedure, 3. Semantic Versioning Policy, 4. Continuous Compliance Reviews)
- Removed sections:
  * None.
- Follow-up TODOs:
  * None.
-->

# Tajrobe (تجربه) Constitution

## Core Principles

### I. Trust in Marketplace Custody & Escrow Delivery (Non-Negotiable)
Tajrobe operates as a reliable, high-trust marketplace connecting mentees with verified mentors across Iran and the global diaspora. Trust is anchored in strict custodial fund protection:
- **Custodial Escrow Hold**: The mentee's payment MUST be held in escrow from the moment of booking until the session is completed and delivered. Funds MUST NEVER be disbursed prior to service execution.
- **Attendance Witness & Auto-Settlement**: Attendance MUST be recorded via an attendance witness logging join timestamps for both parties. Upon mutual confirmation of completion (or automatic settlement 2 hours post-session without an active dispute), funds enter a 24-hour clearing window before being released for weekly payout.
- **Deterministic Refund & Cancellation Policy**: Every booking MUST snapshot the active cancellation, reschedule, and no-show policy. Mentee cancellation ≥ 24 hours prior receives a 100% refund; cancellation < 24 hours receives a 50% refund; mentee no-show (15 minutes) forfeits refund; mentor cancellation or no-show yields an immediate 100% refund plus a 10% goodwill platform credit and incurs a mentor credibility penalty.
- **Lawful Payouts & Sheba Validation**: All monetary disbursements to mentors MUST execute through Core `billing` marketplace payouts (`/platform/v1/payouts`) to verified Iranian Sheba accounts matching the mentor's legal identity. Mentors without an Iranian Sheba account are strictly restricted to free offerings.

### II. Authentic Human Credibility & Commercial Neutrality (Non-Negotiable)
Tajrobe's value rests on uncompromised credibility and real human expertise without manipulative algorithmic bias or pay-to-play ranking:
- **Verified-Session Reputation Only**: Mentor badges, ratings, and social proof MUST be derived strictly from verified, completed sessions. Public feedback MUST NOT be manufactured, transferred, or purchased.
- **Bayesian Rating & Anti-Extortion Protections**: Mentor scores MUST use a Bayesian average weighting to prevent skew from single low-volume ratings. Negative ratings submitted alongside active mentor disputes MUST be quarantined during resolution.
- **Strict Commercial Neutrality**: Search ranking algorithms MUST calculate results based solely on relevancy, credibility metrics, and availability (`fit × credibility × availability`). The platform MUST NEVER offer sponsored ranks, paid search placement, or ad-based result tampering.
- **Zero-Tolerance Anti-Deception Linter**: Mentor applications and profile bios MUST pass automated content filters and Trust-team review. Any promise of guaranteed hiring, selling internal company referral links, or leaking confidential interview questions is strictly prohibited and results in immediate profile suspension.

### III. Dual-Timezone, Jalali Temporal Alignment & Domestic Resilience
Tajrobe is engineered to serve Iranian users and diaspora mentors across continents under unstable domestic network conditions:
- **Native Dual-Timezone & Calendar Display**: Every session slot, calendar view, and booking confirmation MUST display both the viewer's local time and the counterpart's local time simultaneously (e.g., Tehran and Berlin), alongside dual Jalali and Gregorian dates.
- **Iranian Calendar & Weekend Intelligence**: Default scheduling MUST respect the Iranian working week (starting Saturday, half-day Thursday, Friday off) and dynamically account for official Iranian holidays via the built-in `HolidayCalendar`.
- **Multi-Platform Meeting Fallback**: Every 1:1 session MUST support both a primary room link (e.g., Google Meet) and a domestic video platform fallback (e.g., Skyroom). The session interface MUST feature a prominent "Connection Problem" button granting a blameless, fee-free reschedule.
- **Autonomous Domestic Assets**: All fonts (`IRANYekan` for Persian/RTL, `Cube` for English/LTR), stylesheets, scripts, and logos MUST be bundled and served locally from `/public/fonts` and `/public/brand/tajrobe/`. Zero dependencies on external blocked CDNs or Google Fonts are permitted.

### IV. Full-Stack Completeness, Operational Independence & Working Connectivity (Non-Negotiable)
Tajrobe is a microservice within the Resana Talent ecosystem that MUST be delivered as a fully functioning, end-to-end operational software product:
- **Complete End-to-End Delivery**: All functional layers MUST be fully implemented and integrated:
  - Responsive, bilingual Web Frontend (`apps/web` on Next.js 16).
  - High-performance, fully wired REST & MCP Backend (`apps/api` on FastAPI 0.142 and Python 3.14).
  - Background Task Workers and Schedulers (`apps/worker` for Kafka events, reminder dispatch, slot expiration, and settlement workflows).
  - Relational Database Persistence (`PostgreSQL 18` with async SQLAlchemy 2.1 and Alembic migrations).
  - In-Memory Cache and Lock Store (`Valkey` for 10-minute slot holds, rate-limiting, and idempotency).
- **Working Connectivity Across All Tiers**: The frontend MUST actively consume live backend endpoints via typed API clients; mock or hardcoded data in production code paths is strictly forbidden. The backend MUST execute real transactional database queries and emit asynchronous domain events.
- **Autonomous Operability**: Tajrobe MUST remain independently deployable and locally runnable via `compose.yaml`. External dependencies (such as Core Identity, Core Billing, Core Comms) MUST feature mock/sandbox adapters in development and testing environments so that Tajrobe functions without requiring the entire Resana cluster.

### V. Resana Ecosystem Interoperability & Unified Design Standard
Tajrobe seamlessly integrates into the broader Resana architecture while maintaining a consistent visual and interaction identity:
- **Core Platform Service Contracts**: Authentication MUST integrate via Resana OIDC ("Sign in with Resana"). Payment and escrow checkout MUST invoke Core `billing` marketplace endpoints (`POST /platform/v1/checkout-sessions`). Multi-channel reminders (SMS and Bale) MUST route via Core `comms`. User data subject requests (DSR) MUST integrate with Core `consent`.
- **Mandatory Three-Theme Architecture**: The web frontend MUST implement exactly three themes selectable via the global navbar: `day` (light clean), `night` (dark navy), and `dark-blue` (high-contrast glowing accent). Themes MUST be driven by the `data-theme` attribute on `<html>` with an inline anti-FOUC pre-hydration script.
- **Strict Bilingual RTL/LTR Architecture**: Full internationalization for Persian (`fa`, RTL, `IRANYekan` font) and English (`en`, LTR, `Cube` font). All UI text MUST reside in JSON dictionaries (`dictionaries/fa.json` and `dictionaries/en.json`). Hardcoding localized strings in UI components is strictly prohibited.
- **Canonical Design Language**: Interfaces MUST adhere to the Resana design tokens, pill-shaped action buttons (`.btn-primary`, `.btn-secondary`), soft blurred cards (`.card`), Lucide React icons, and the standardized 4-column global footer with copyright notices.

### VI. Privacy, Dual-Consent Recording & Anti-Disintermediation Safety
Protection of user privacy, career aspirations, and platform security is strictly enforced:
- **Ephemeral Pre-Session Attachments**: Resumes and preparatory documents attached by mentees MUST be accessible exclusively by the booked mentor and MUST be automatically purged 7 days after session completion.
- **Strict Dual-Consent Audio/Video Recording**: Session recording is forbidden by default. Recording and automated AI transcription MUST require affirmative, verifiable pre-session consent from BOTH mentee and mentor.
- **Anti-Disintermediation PII Masking**: Pre-session messaging and question forms MUST enforce automated real-time regex masking of direct phone numbers, personal email addresses, card-to-card Sheba numbers, and external payment links to protect users from off-platform fraud.
- **DSR Right to Erasure**: Complete account purge (`DELETE /v1/me`) and data export (`GET /v1/me/export`) requests MUST be fully processed within 72 hours across primary databases, Valkey caches, and outbox archives.

### VII. Comprehensive Multi-Tier Testing, Quality Gates & Continuous Verification
Software stability and contract fidelity are guaranteed through automated testing at every layer:
- **Multi-Tier Testing Discipline**:
  - *Unit Tests*: Python domain logic with pytest ≥ 85% coverage; TypeScript frontend logic with Vitest ≥ 80% coverage.
  - *Integration Tests*: Database queries, transactions, and event relays tested against real PostgreSQL 18 and Valkey containers via Testcontainers.
  - *Contract Tests*: OpenAPI specifications validated using Schemathesis (zero 5xx responses or schema discrepancies) and breaking change detection via `oasdiff`.
  - *E2E & Visual Regression*: Playwright suites verifying critical journeys (mentor search, slot booking, mentor panel availability management, session completion, and question flow) in both Persian and English across desktop and mobile viewports.
  - *Accessibility*: Automated axe-core auditing ensuring WCAG 2.2 AA compliance across all public and authenticated screens.
- **Production Readiness Gate**: Zero critical or high vulnerabilities reported by Trivy; multi-stage non-root OCI container builds; green CI required before merging.

## Architecture & Engineering Standards

### 1. Technology Stack & Component Topology
All components in the `resana-ai/tajrobe` repository adhere to the Resana Engineering Standard:
- **`tajrobe-web` (`apps/web`)**: Next.js 16 (React 19, TypeScript 7, Tailwind CSS 4, Lucide React, standalone Docker output). Handles mentor discovery, booking flow, mentor dashboard, availability calendar, session room, and review interface. Communicates exclusively with `tajrobe-api`.
- **`tajrobe-api` (`apps/api`)**: Python 3.14 + FastAPI 0.142 + Pydantic 2.13 + SQLAlchemy 2.1 (async) + Uvicorn. Exposes REST API endpoints (`/v1/*`), Model Context Protocol server (`/mcp`), validates authentication and grants, handles transactional outbox publishing, and coordinates slot holds and bookings.
- **`tajrobe-worker` (`apps/worker`)**: Python 3.14 background worker managing asynchronous events, Kafka consumer groups, T−24h/T−1h reminder dispatching, automatic 10-minute slot hold expirations, and 2-hour auto-completion settlement triggers.
- **`packages/py-common`**: Shared Python domain models, event contracts, database base classes, and telemetry setup.
- **`packages/ts-config`**: Shared TypeScript, Tailwind, and ESLint configurations.

### 2. Data Persistence, Isolation & Transactional Outbox
- **Schema Isolation**: Tajrobe maintains dedicated PostgreSQL tables within an isolated database and schema. Direct database access from other services is strictly prohibited.
- **Transactional Outbox Pattern**: State mutations (e.g., `SlotHoldCreated`, `SessionBooked`, `SessionCompleted`, `ReviewSubmitted`) MUST be recorded in the same database transaction as domain entities via an `outbox` table and relayed asynchronously to Kafka.
- **CloudEvents Standard**: Outbound domain events (`tajrobe.session.booked`, `tajrobe.session.completed`, `tajrobe.review.published`) MUST adhere to the CloudEvents specification, containing only opaque IDs, timestamps, and status indicators without embedding raw PII.
- **Idempotency & Concurrency**: Effectful POST operations (such as slot booking and payments) MUST support `Idempotency-Key` headers stored in Valkey. Concurrent slot booking MUST use optimistic locking or atomic reservation queries to guarantee zero double-bookings.

### 3. Platform Integration, API Contracts & MCP
- **RFC 9457 Error Standards**: All API errors MUST return `application/problem+json` containing machine-readable error codes, unique trace IDs, and bilingual user-facing explanations.
- **Core Platform APIs**:
  - Identity: Validate user JWTs signed by Core Zitadel/OIDC.
  - Billing: Escrow checkout (`POST /platform/v1/checkout-sessions`), mentor registration (`POST /platform/v1/payees`), and payouts (`POST /platform/v1/payouts`).
  - Comms: Multi-channel notifications via `POST /platform/v1/comms/messages`.
  - Consent: Grant verification (`GET /platform/v1/grants/check`) and DSR propagation.
- **Model Context Protocol (MCP)**: Tajrobe MUST expose a standards-compliant MCP server featuring four core tools:
  - `search_mentors`: Search and filter mentors by role, skill, language, and budget.
  - `get_mentor_availability`: Retrieve available slots in the viewer's timezone.
  - `hold_slot`: Temporarily reserve a slot for 10-15 minutes.
  - `book_session`: Complete a booking (free immediately; paid via checkout link). Effectful actions require explicit human confirmation (`critical` level).

### 4. Container & Infrastructure Security
- **Hardened OCI Container Images**: Multi-stage builds (`deploy/docker/python.Dockerfile`, `deploy/docker/next.Dockerfile`), running as unprivileged non-root user (UID/GID 10001), read-only root filesystems, transient `/tmp` volume mounts, and complete SBOM generation with Syft.
- **Kubernetes 1.37 & Helm**: Deployment configured via Helm chart (`deploy/helm/tajrobe/`) inheriting from `resana-service`. Workloads execute under `restricted` Pod Security Standards, protected by NetworkPolicies with default-deny egress, resource requests/limits, and liveness/readiness/startup probes.
- **GitOps Deployment**: Environments (staging and production) are reconciled strictly through Argo CD tracking `resana-ai/gitops`.

## Development Workflow & Quality Gates

### 1. Source Control & Release Governance
- **Trunk-Based Delivery**: Feature branches merge into `main` exclusively through Pull Requests with squash merges and Conventional Commit formatting (`feat:`, `fix:`, `docs:`, `perf:`, `refactor:`).
- **Automated Versioning**: Semantic releases, release notes, and tags are driven deterministically by `release-please`. The Helm chart version and application versions MUST remain synchronized.
- **No Merge Without Green CI**: Merging to `main` requires passing all automated checks: linting (Ruff, ESLint), type checking (mypy, tsc), unit tests, integration tests, contract tests, and security scans (Trivy).

### 2. Zero-Downtime Database Evolutions
- **Expand-Migrate-Contract**: All database schema changes MUST follow the zero-downtime evolutionary lifecycle:
  1. *Expand*: Add new nullable columns or tables without breaking running application pods.
  2. *Migrate*: Deploy application code that reads from/writes to new structures and backfills legacy data.
  3. *Contract*: Deprecate and drop obsolete schema elements in a subsequent release.
- **PreSync Migrations**: Alembic migrations MUST execute within Argo CD `PreSync` hooks prior to rolling updates of service pods.

### 3. Definition of Done (DoD)
A feature, pull request, or release is considered complete ONLY when:
1. **Full Implementation**: Code is fully implemented across frontend, backend, workers, and database. No mock endpoints or stubbed responses remain in production paths.
2. **End-to-End Connectivity**: The frontend interacts seamlessly with backend REST and MCP APIs, persisting data to PostgreSQL and caching in Valkey.
3. **Design & Brand Fidelity**: Components utilize the Resana Design System, support all three themes (`day`, `night`, `dark-blue`), RTL/LTR layout transitions, and localized JSON dictionaries.
4. **Comprehensive Test Suite**: Multi-tier tests pass with required coverage (pytest ≥ 85%, Vitest ≥ 80%, Testcontainers integration, Schemathesis contract, Playwright E2E).
5. **Security & Vulnerabilities**: OCI images build successfully with zero `CRITICAL` or `HIGH` vulnerabilities flagged by Trivy, signed with cosign.
6. **Documentation & Assets**: Documentation (`README.md`, bilingual API docs, OpenAPI specs, architecture diagrams) is updated in lockstep.

## Governance

### 1. Supremacy of the Constitution
This constitution represents the supreme technical and architectural contract for Tajrobe. It supersedes informal agreements, runtime shortcuts, and ad-hoc feature adjustments.

### 2. Amendment Procedure
- **Formal Pull Request**: Any proposed alteration to this constitution MUST be submitted via a dedicated Pull Request titled `docs: amend constitution to vX.Y.Z`.
- **Sync Impact Report**: The PR MUST include a complete Sync Impact Report detailing modified principles, added or removed constraints, backward compatibility analysis, and migration plans.
- **Consensus Approval**: Constitutional amendments require explicit review and approval from repository maintainers and Resana Architecture leads.

### 3. Semantic Versioning Policy
Constitutional versions increment in accordance with semantic versioning:
- **MAJOR (X.0.0)**: Backward-incompatible alterations, redefinition, or removal of Core Principles or Governance rules.
- **MINOR (1.X.0)**: Addition of new principles, architectural standards, or substantial expansions of governance requirements.
- **PATCH (1.0.X)**: Wording refinements, typo corrections, reference updates, and non-semantic clarifications.

### 4. Continuous Compliance Reviews
- **Code Review Audits**: Every Pull Request review MUST explicitly evaluate compliance with the principles and engineering standards established herein.
- **Automated Governance Checks**: Automated linters, license scans, contract tests, and security scanners act as non-negotiable continuous compliance guardians.

**Version**: 1.0.0 | **Ratified**: 2026-10-11 | **Last Amended**: 2026-10-11
