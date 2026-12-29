# Implementation Plan: Tajrobe Mentorship Marketplace — Production & Market Readiness

**Branch**: `001-tajrobe-mvp` | **Date**: 2026-10-15 | **Spec**: [spec.md](./spec.md) & [specs/spec.md](../../specs/spec.md)

**Input**: Technical evaluation findings, gaps analysis, and production standards from `specs/spec.md` and `docs/rules/*.md`.

---

## 1. Summary & Objectives

The Tajrobe MVP established a functioning foundation for an independent mentorship marketplace within the Resana Talent ecosystem. While the core domain logic (discovery, 10-minute slot holds, attendance witness, Google Meet + Skyroom redundancy, reviews, cancellation tiers, 72h SLA Q&A, and group office hours) is implemented and verified by 89 passing tests, a technical gap analysis revealed critical deficiencies that prevent it from being a commercial, turn-key **Market-Ready Product**.

This plan details the exact architectural refactoring and production-hardening steps required:
1. **End-to-End Connectivity**: Unify frontend and backend via a central typed API client, eliminate all hardcoded `http://localhost:8000` URLs in favor of `NEXT_PUBLIC_API_URL`, and remove static fallback mock arrays (`DEMO_MENTORS`, `sampleMentors`) from production UI routes.
2. **Database Versioning**: Add formal Alembic migration version scripts in `apps/api/migrations/versions/` for zero-downtime database deployment.
3. **Financial Escrow & Double-Entry Ledger**: Implement the `tajrobe_payouts` double-entry ledger (`charge`, `hold`, `release`, `commission`, `refund`, `payout`) and align the booking state machine to prevent paid bookings from confirming before payment receipt (`core.invoice.paid`).
4. **Resana Core Microservice Adapters**: Implement production-ready HTTP clients with fallback sandbox modes for `identity` (JWKS token validation), `billing` (checkout sessions, Sheba payee registration, batch payouts), `comms` (SMS, Bale, Telegram notifications), and `files` (S3 presigned upload).
5. **PII Masking Completeness**: Add card Luhn validation to the deterministic regex sanitizer.
6. **Model Context Protocol (MCP) Standards**: Complete toolset (`find_mentors`, `get_mentor_slots`, `book_session`, `ask_question`, `list_my_sessions`).
7. **Auxiliary AI Engine**: Establish the `prompts/` directory with golden evaluation sets and wire Persian voice question ASR via Core `/audio/transcriptions`.
8. **DevOps & Production Infrastructure**: Build the complete Helm chart in `deploy/helm/tajrobe/`, configure `.github/workflows/ci.yml`, and instrument OpenTelemetry and Prometheus metrics.

---

## 2. Technical Context

- **Backend & Worker**: Python 3.14 + FastAPI 0.142 + Pydantic 2.13 + SQLAlchemy 2.1 (Async) + Alembic 1.20 + Uvicorn 0.54 + MCP Python SDK. Managed via `uv`.
- **Frontend**: Next.js 16.3 + React 19.3 + TypeScript 7 + Tailwind CSS 4.3 + Lucide React + `@resana/ui` token architecture.
- **Persistence & Caching**: PostgreSQL 18 with async connection pooling (`asyncpg`), Valkey 8/9 for atomic slot leases (`SET NX EX 600`), and transactional outbox.
- **Microservice Integration**: Resana Core (`identity`, `billing`, `comms`, `ai`, `files`, `consent`, `audit`) via asynchronous HTTP client adapters with dual operational modes (`mock` for local development, `live` for cluster deployments).
- **Target Platform**: Kubernetes 1.37 (Helm 4, Argo CD GitOps, restricted Pod Security Standards, non-root UID 10001).
- **Observability**: OpenTelemetry OTLP tracing, Prometheus metrics endpoint (`/metrics`), structured JSON logging.

---

## 3. Constitution Check & Gate Evaluation

### Principles Compliance Review

- **I. Trust in Marketplace Custody & Escrow Delivery**:
  - *Remediation*: Upgrade from single-table `payout_records` to formal double-entry ledger (`ledger_entries`) tracking debits/credits across `charge`, `hold`, `release`, `commission`, `refund`, and `payout`.
  - *Remediation*: Strictly enforce booking state machine: paid bookings remain in `held` -> `awaiting_payment` until `core.invoice.paid` is processed.
- **II. Authentic Human Credibility & Commercial Neutrality**:
  - Maintained: Pure Bayesian average rating calculation, zero paid promotional placement, 10% new mentor allocation.
- **III. Dual-Timezone, Jalali Temporal Alignment & Domestic Resilience**:
  - Maintained: Dual-timezone conversions, Iranian working calendar, 1405 SH official holiday blocking, offline `IRANYekan` & `Cube` fonts.
- **IV. Full-Stack Completeness, Operational Independence & Working Connectivity**:
  - *Remediation*: Eradicate mock fallback arrays in UI components. Connect all frontend forms to dynamic API client endpoints.
  - *Remediation*: Ensure backend transitions from mock auth to JWKS OIDC token verification when `AUTH_MOCK_ENABLED=false`.
- **V. Resana Ecosystem Interoperability & Unified Design Standard**:
  - Maintained: 3 themes (`day`, `night`, `dark-blue`), RTL/LTR bilingual dictionaries, canonical pill buttons, blurred cards.
- **VI. Privacy, Dual-Consent Recording & Anti-Disintermediation Safety**:
  - *Remediation*: Add Luhn algorithm check to 16-digit bank card regex pattern in `ModerationService`.
  - Maintained: 7-day auto-purge for resume attachments, affirmative dual-consent for recordings, 72h DSR export and erase.
- **VII. Comprehensive Multi-Tier Testing & Quality Gates**:
  - *Remediation*: Create GitHub Actions CI workflow running linting, tests, container build, and Trivy security scan.
  - Maintained: 76 pytest backend tests and 13 Vitest UI tests.

**GATE STATUS: PASSED (Pending Implementation of Remediations)**.

---

## 4. Architectural Decisions & Resolving Technical Gaps (Phase 0 Research)

### Decision 1: Unified Typed API Client & Environment Strategy
- **Context**: The frontend had a mix of hardcoded `http://localhost:8000` URLs and `apiUrl` fallbacks, plus static demo arrays (`DEMO_MENTORS`, `sampleMentors`) that masked API failures.
- **Decision**:
  - Create a unified client in `apps/web/src/lib/api-client.ts` that reads `process.env.NEXT_PUBLIC_API_URL` (defaulting to `http://localhost:8000/v1`).
  - All components import and use `apiClient` or a standardized typed fetch wrapper with centralized RFC 9457 error parsing.
  - Replace static fallback arrays with proper loading skeletons, empty state UI, and retry triggers.

### Decision 2: Alembic Migrations & Zero-Downtime Schema Evolution
- **Context**: `apps/api/migrations/versions` was empty, relying on `Base.metadata.create_all` which does not support zero-downtime production evolutions or Argo CD `PreSync` hooks.
- **Decision**:
  - Generate an initial Alembic migration `0001_initial_schema.py` capturing all models across `mentor_profiles`, `offerings`, `availability_rules`, `slot_holds`, `session_bookings`, `attendance_records`, `session_notes`, `reviews`, `question_threads`, `office_hours`, `disputes`, `outbox_events`, and `ledger_entries`.
  - Configure automated migration execution in entrypoint/startup.

### Decision 3: Double-Entry Escrow Ledger & State Machine Refinement
- **Context**: The spec requires a double-entry ledger (`tajrobe_payouts`) to prevent money mismatches. Currently, a single table `payout_records` exists, and paid bookings jump directly to `status="confirmed"`.
- **Decision**:
  - Introduce `LedgerEntry` model (`id`, `ref_type`, `ref_id`, `kind`, `amount_toman`, `party`, `billing_ref`, `idempotency_key`, `created_at`).
  - Booking status transitions:
    - Free: `held` -> `confirmed` (immediate).
    - Paid: `held` -> `awaiting_payment` (returns `checkout_url` from Core Billing or Mock Billing).
    - Webhook `/v1/webhooks/billing` or Kafka event `core.invoice.paid` transitions booking to `confirmed` and creates `charge` and `hold` ledger entries.

### Decision 4: Resana Core Platform Adapters (Identity, Billing, Comms, Files)
- **Context**: Core service integrations currently use mock flags in `config.py` without actual HTTP client implementations for cluster operation.
- **Decision**:
  - Implement `CoreClient` in `apps/api/src/tajrobe_api/services/core_client.py` using `httpx.AsyncClient`:
    - `IdentityClient`: Validates JWT bearer tokens against Zitadel JWKS when `auth_mock_enabled=False`.
    - `BillingClient`: Calls `/platform/v1/checkout-sessions`, `/platform/v1/payees`, and `/platform/v1/payouts`.
    - `CommsClient`: Dispatches SMS, Bale, and email notifications to mentees and mentors.
    - `FilesClient`: Generates presigned upload URLs and coordinates 7-day expiration.

### Decision 5: Complete Model Context Protocol (MCP) Tool Suite
- **Context**: Spec §6 specifies tools: `find_mentors`, `get_mentor_slots`, `book_session`, `ask_question`, and `list_my_sessions`.
- **Decision**:
  - Expose the exact canonical names and schemas in `apps/api/src/tajrobe_api/mcp/server.py`.
  - Ensure `book_session` and `ask_question` generate payment checkout links for paid offerings and demand explicit human approval.

### Decision 6: Auxiliary AI Hooks & Persian Voice Transcription
- **Context**: Spec §7 defines auxiliary AI features with prompt versioning.
- **Decision**:
  - Create `prompts/` directory containing prompt definitions (`match_explain`, `session_notes`, `action_items`, `report_triage`, `profile_assist`) with `golden.jsonl` evaluation fixtures.
  - In `QuestionService`, add an asynchronous transcription hook calling Core ASR `/audio/transcriptions` with graceful fallback (audio remains playable by mentor if transcription is pending or fails).

### Decision 7: Production Helm Chart, CI/CD & Observability
- **Context**: `deploy/helm/tajrobe` is empty, `.github/` is missing, and OpenTelemetry instrumentation is absent.
- **Decision**:
  - Populate `deploy/helm/tajrobe/` with complete Helm templates (Deployment, Service, Ingress, HPA, ConfigMaps, Secrets, ServiceAccount).
  - Add `.github/workflows/ci.yml` with lint, test, multi-stage OCI build, and Trivy vulnerability scan.
  - Integrate `opentelemetry-instrumentation-fastapi` and Prometheus metrics endpoint (`/metrics`) in FastAPI.

---

## 5. Implementation Phases & Component Topology

```mermaid
flowchart TD
    subgraph PhaseA["Phase 1: Database & Persistence Layer"]
        A1["Alembic Migration 0001_initial_schema.py"]
        A2["Double-Entry Ledger Model (LedgerEntry)"]
    end

    subgraph PhaseB["Phase 2: Platform Integration & Microservices"]
        B1["CoreClient (Identity JWKS, Billing, Comms, Files)"]
        B2["Payment Webhook /v1/webhooks/billing & State Transition"]
        B3["Luhn Algorithm Card Sanitizer in ModerationService"]
    end

    subgraph PhaseC["Phase 3: Frontend Unified API Client & Clean UI"]
        C1["Centralized api-client.ts with NEXT_PUBLIC_API_URL"]
        C2["Remove Demo Fallbacks (DEMO_MENTORS, sampleMentors)"]
        C3["Unified Dynamic Data Loading & Error States"]
    end

    subgraph PhaseD["Phase 4: MCP Tools & Auxiliary AI"]
        D1["Full MCP Tool Suite (find_mentors, get_mentor_slots, etc.)"]
        D2["prompts/ Directory & Golden Evaluation Fixtures"]
        D3["Persian ASR Voice Note Transcription Hook"]
    end

    subgraph PhaseE["Phase 5: Production DevOps & Helm"]
        E1["Helm Chart in deploy/helm/tajrobe/"]
        E2["GitHub Actions CI Workflow (.github/workflows/ci.yml)"]
        E3["OpenTelemetry & Prometheus Instrumentation"]
    end

    PhaseA --> PhaseB
    PhaseB --> PhaseC
    PhaseB --> PhaseD
    PhaseC --> PhaseE
    PhaseD --> PhaseE
```

---

## 6. Verification and Validation Plan

1. **Database & Migrations**:
   - Run `alembic upgrade head` on clean PostgreSQL instance to confirm error-free schema creation.
2. **Double-Entry Ledger & Payment Lifecycle**:
   - Integration test verifying `held` -> `awaiting_payment` -> `core.invoice.paid` webhook -> `confirmed` with ledger entries created.
3. **Frontend Connectivity**:
   - Build frontend (`pnpm build`) with zero lint or TypeScript errors.
   - Test UI with live backend running and with backend offline (verifying graceful error banners rather than static mock fallbacks).
4. **Full MCP Server Testing**:
   - Test all 5 MCP tools via automated integration suite.
5. **DevOps & Container Security**:
   - Lint Helm chart (`helm lint deploy/helm/tajrobe`).
   - Run Docker multi-stage builds and Trivy vulnerability scan.
