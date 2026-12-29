# Tasks: Tajrobe Mentorship Marketplace — Production Hardening & Market Readiness

**Input**: Design documents from `specs/001-tajrobe-mvp/` (`plan.md`, `spec.md`, `data-model.md`, `research.md`, `contracts/`, `quickstart.md`), technical evaluation findings, and engineering standards from `docs/rules/*.md`.

**Organization**: Tasks are organized into sequential, dependency-ordered phases covering foundations, core microservice integration, frontend dynamic wiring, financial ledger hardening, AI/ASR hooks, MCP alignment, and production DevOps/Kubernetes readiness.

## Format: `- [ ] [TaskID] [P?] [Story?] Description with file path`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User story / focus area identifier (`[SETUP]`, `[CORE]`, `[UI]`, `[ESCROW]`, `[MCP]`, `[AI]`, `[OPS]`)
- Exact file paths included in every task description

---

## Phase 1: Setup & Monorepo Tooling Hardening

**Purpose**: Fix workspace configuration, package scripts, and dependencies for production builds.

- [x] T001 [SETUP] Add unified `npm test` and `pnpm` workspace script aliases in root `package.json` to ensure seamless CI and local testing execution across `apps/web` and monorepo packages.
- [x] T002 [P] [SETUP] Update `apps/api/pyproject.toml` and `apps/worker/pyproject.toml` to add dependencies: `httpx>=0.28`, `opentelemetry-api>=1.30`, `opentelemetry-sdk>=1.30`, `opentelemetry-instrumentation-fastapi>=0.51b0`, `prometheus-client>=0.21`, and `cryptography>=44.0`.
- [x] T003 [P] [SETUP] Verify and pin frontend package dependencies in `apps/web/package.json` ensuring clean non-interactive production builds (`pnpm build`).

---

## Phase 2: Foundational Persistence & Schema Migrations

**Purpose**: Establish zero-downtime database migrations with Alembic and introduce the double-entry escrow ledger.

**⚠️ CRITICAL**: Must be completed before financial or booking state machine updates.

- [x] T004 [CORE] Create `LedgerEntry` SQLAlchemy model in `apps/api/src/tajrobe_api/models/ledger.py` supporting fields: `id`, `ref_type` (`booking`/`seat`/`question`), `ref_id`, `kind` (`charge`/`hold`/`release`/`commission`/`refund`/`payout`/`adjustment`), `amount_toman`, `party` (`mentee`/`mentor`/`platform`), `billing_ref`, `idempotency_key`, and `created_at`.
- [x] T005 [P] [CORE] Export `LedgerEntry` in `apps/api/src/tajrobe_api/models/__init__.py` so it is registered on `Base.metadata`.
- [x] T006 [CORE] Initialize Alembic versions directory at `apps/api/migrations/versions/` and generate initial baseline migration script `0001_initial_schema.py` covering all tables (`mentor_profiles`, `offerings`, `availability_rules`, `availability_exceptions`, `slot_holds`, `session_bookings`, `attendance_records`, `session_notes`, `reviews`, `question_threads`, `office_hours`, `disputes`, `outbox_events`, `payout_records`, `ledger_entries`).
- [x] T007 [CORE] Update `lifespan` in `apps/api/src/tajrobe_api/main.py` and `apps/api/src/tajrobe_api/database.py` to run Alembic migration verification cleanly in staging and production environments.

---

## Phase 3: Frontend Unified API Client & Dynamic Data Wiring

**Purpose**: Eradicate hardcoded `localhost:8000` URLs and remove static demo fallback arrays from UI routes.

- [x] T008 [UI] Create centralized, typed API client wrapper in `apps/web/src/lib/api-client.ts` that dynamically resolves `process.env.NEXT_PUBLIC_API_URL` (defaulting to `http://localhost:8000/v1`), injects auth tokens, and normalizes RFC 9457 Problem Details errors.
- [x] T009 [P] [UI] Refactor home page in `apps/web/src/app/page.tsx` to dynamically fetch featured mentors from the API via `apiClient` with skeleton loading states, removing static `sampleMentors` array.
- [x] T010 [P] [UI] Refactor mentor catalog in `apps/web/src/app/mentors/page.tsx` to use `apiClient`, removing hardcoded `http://localhost:8000` and static `DEMO_MENTORS` fallback in favor of empty/error UI states.
- [x] T011 [P] [UI] Refactor mentor profile page in `apps/web/src/app/mentors/[id]/page.tsx` to replace direct `fetch("http://localhost:8000/v1/...")` calls with `apiClient`.
- [x] T012 [P] [UI] Refactor booking checkout pages in `apps/web/src/app/booking/[holdId]/page.tsx` and `apps/web/src/app/booking/reschedule/[bookingId]/page.tsx` to use `apiClient`.
- [x] T013 [P] [UI] Refactor mentor dashboard pages in `apps/web/src/app/mentor/profile/page.tsx`, `apps/web/src/app/mentor/availability/page.tsx`, and `apps/web/src/app/mentor/office-hours/[id]/page.tsx` to use `apiClient`.
- [x] T014 [P] [UI] Refactor question and session pages in `apps/web/src/app/questions/[id]/page.tsx`, `apps/web/src/app/sessions/[id]/page.tsx`, and `apps/web/src/app/sessions/[id]/summary/page.tsx` to use `apiClient`.

---

## Phase 4: Financial Escrow & State Machine Hardening

**Purpose**: Implement double-entry ledger bookkeeping and prevent paid bookings from confirming before payment receipt.

- [x] T015 [ESCROW] Implement `LedgerService` in `apps/api/src/tajrobe_api/services/ledger_service.py` to record immutable, idempotent double-entry transactions (`charge`, `hold`, `release`, `commission`, `refund`).
- [x] T016 [ESCROW] Update `BookingService` in `apps/api/src/tajrobe_api/services/booking_service.py` so that paid bookings transition from `held` -> `awaiting_payment` with `escrow_held=True`, and confirm only upon receipt of payment confirmation.
- [x] T017 [ESCROW] Implement webhook router in `apps/api/src/tajrobe_api/routers/webhooks.py` handling `core.invoice.paid` and `POST /v1/webhooks/billing` to transition bookings to `confirmed`, release holds, and write `charge` + `hold` ledger entries.
- [x] T018 [ESCROW] Mount webhooks router in `apps/api/src/tajrobe_api/main.py`.
- [x] T019 [ESCROW] Update `CompletionService` in `apps/api/src/tajrobe_api/services/completion_service.py` to record `release` and `commission` entries in `LedgerService` when the 24-hour dispute window expires.
- [x] T020 [P] [ESCROW] Add unit and integration tests for `LedgerService` and paid booking state transitions in `apps/api/tests/integration/test_double_entry_ledger.py`.

---

## Phase 5: Resana Core Platform Integration Layer

**Purpose**: Implement asynchronous client adapters for Identity, Billing, Comms, and Files with seamless live/sandbox toggles.

- [x] T021 [CORE] Implement `CoreClient` in `apps/api/src/tajrobe_api/services/core_client.py` using `httpx.AsyncClient` supporting Core OIDC token verification, Core Billing API, Core Comms messaging, and Core Files presigned URLs.
- [x] T022 [CORE] Update `apps/api/src/tajrobe_api/security/auth.py` to validate JWT signatures against Zitadel / Resana Core OIDC JWKS endpoint when `auth_mock_enabled=False`.
- [x] T023 [CORE] Update `apps/api/src/tajrobe_api/services/onboarding_service.py` to send real OTP verification emails via `CoreClient.comms` when `comms_mock_enabled=False`.
- [x] T024 [P] [CORE] Enhance `apps/api/src/tajrobe_api/services/moderation_service.py` to include Luhn checksum validation for 16-digit debit/credit card number masking.
- [x] T025 [P] [CORE] Add unit tests for Luhn card validation and CoreClient mock/live toggles in `apps/api/tests/unit/test_luhn_and_core_client.py`.

---

## Phase 6: Model Context Protocol (MCP) Canonical Tool Expansion

**Purpose**: Align MCP server with `specs/spec.md` §6 canonical tool nomenclature and provide all 5 tools for AI agents.

- [x] T026 [MCP] Update `apps/api/src/tajrobe_api/mcp/server.py` to expose canonical tool names: `find_mentors`, `get_mentor_slots`, `hold_slot`, `book_session`, `ask_question`, and `list_my_sessions`.
- [x] T027 [MCP] Implement `ask_question` tool in `apps/api/src/tajrobe_api/mcp/server.py` allowing AI agents to post text questions with `critical` user confirmation.
- [x] T028 [MCP] Implement `list_my_sessions` tool in `apps/api/src/tajrobe_api/mcp/server.py` returning active sessions and pending action items.
- [x] T029 [P] [MCP] Update integration tests in `apps/api/tests/integration/test_mcp_server.py` to validate all 5 canonical MCP tools and schemas.

---

## Phase 7: Auxiliary AI & Persian ASR Transcription Hooks

**Purpose**: Fulfill `specs/spec.md` §7 requirements for prompt evaluation structure and voice question ASR.

- [x] T030 [AI] Create `prompts/` directory with versioned markdown prompt templates:
  - `prompts/tajrobe/match_explain/prompt.md`
  - `prompts/tajrobe/session_notes/prompt.md`
  - `prompts/tajrobe/action_items/prompt.md`
  - `prompts/tajrobe/report_triage/prompt.md`
  - `prompts/tajrobe/profile_assist/prompt.md`
- [x] T031 [P] [AI] Add `golden.jsonl` and `eval.py` evaluation fixtures in `prompts/tajrobe/match_explain/` and `prompts/tajrobe/session_notes/` adhering to engineering handbook §9.8.
- [x] T032 [AI] Implement Persian voice transcription hook in `apps/api/src/tajrobe_api/services/question_service.py` to asynchronously request transcriptions from Core `/audio/transcriptions` while keeping audio accessible if AI is offline.

---

## Phase 8: Production DevOps, Helm & CI/CD Pipelines

**Purpose**: Build Kubernetes packaging, automated CI workflows, and OpenTelemetry instrumentation.

- [x] T033 [OPS] Create complete Helm chart in `deploy/helm/tajrobe/`:
  - `deploy/helm/tajrobe/Chart.yaml` (v1.0.0, appVersion v1.0.0)
  - `deploy/helm/tajrobe/values.yaml` (resources, replicas, probes, autoscaling, ingress, secrets)
  - `deploy/helm/tajrobe/templates/deployment-api.yaml`
  - `deploy/helm/tajrobe/templates/deployment-web.yaml`
  - `deploy/helm/tajrobe/templates/deployment-worker.yaml`
  - `deploy/helm/tajrobe/templates/service.yaml`
  - `deploy/helm/tajrobe/templates/ingress.yaml`
  - `deploy/helm/tajrobe/templates/hpa.yaml`
  - `deploy/helm/tajrobe/templates/serviceaccount.yaml`
  - `deploy/helm/tajrobe/templates/configmap.yaml`
- [x] T034 [OPS] Create GitHub Actions CI workflow in `.github/workflows/ci.yml` running linting (Ruff, ESLint), testing (pytest, Vitest), multi-stage Docker builds, and Trivy security scanning.
- [x] T035 [OPS] Add OpenTelemetry tracing middleware and Prometheus `/metrics` exporter in `apps/api/src/tajrobe_api/main.py`.

---

## Phase 9: Architecture Documentation, ADRs & Operational Runbooks

**Purpose**: Establish architectural records and operational runbooks mandated by the engineering handbook.

- [x] T036 [P] [OPS] Create Architecture Decision Records in `docs/adr/`:
  - `docs/adr/0001-python-fastapi-backend.md`
  - `docs/adr/0002-dual-timezone-jalali-temporal-engine.md`
  - `docs/adr/0003-custodial-escrow-double-entry-ledger.md`
- [x] T037 [P] [OPS] Create operational runbooks in `docs/runbooks/`:
  - `docs/runbooks/escrow-reconciliation.md`
  - `docs/runbooks/holiday-calendar-annual-update.md`
  - `docs/runbooks/dispute-and-triage-operations.md`

---

## Phase 10: Verification, Full-Stack Validation & Quality Gate

**Purpose**: Execute complete multi-tier test suites, linting, and end-to-end verification.

- [x] T038 Execute backend test suite with coverage (`uv run pytest --cov=tajrobe_api tests/`) in `apps/api/` ensuring all tests pass.
- [x] T039 Execute frontend test suite (`npm --prefix apps/web test`) in `apps/web/` ensuring 100% pass rate.
- [x] T040 Run Helm lint verification (`helm lint deploy/helm/tajrobe`) ensuring zero errors.
- [x] T041 Validate complete end-to-end user scenario (search -> hold -> payment webhook -> room join -> completion -> ledger settlement).

---

## Dependencies & Execution Order

```mermaid
flowchart TD
    P1["Phase 1: Setup & Tooling"] --> P2["Phase 2: Persistence & Migrations"]
    P2 --> P3["Phase 3: Frontend Dynamic Client"]
    P2 --> P4["Phase 4: Financial Escrow & Ledger"]
    P2 --> P5["Phase 5: Resana Core Adapters"]
    P4 --> P6["Phase 6: MCP Canonical Tools"]
    P5 --> P7["Phase 7: AI & Persian ASR"]
    P3 & P4 & P5 & P6 & P7 --> P8["Phase 8: DevOps, Helm & CI"]
    P8 --> P9["Phase 9: ADRs & Runbooks"]
    P9 --> P10["Phase 10: Verification & Quality Gate"]
```

---

## Parallel Implementation Strategy

1. **Phase 1 & Phase 2**: Can proceed sequentially to establish the database and package foundations.
2. **Phase 3, 4, 5, 6, 7**:
   - Backend Developer / Agent 1: Works on Phase 4 (Double-entry Ledger) and Phase 5 (Core Client Adapters).
   - Backend Developer / Agent 2: Works on Phase 6 (MCP canonical tools) and Phase 7 (Prompts & Persian ASR hook).
   - Frontend Developer / Agent: Works on Phase 3 (Unified API client & removing static mock arrays).
3. **Phase 8, 9, 10**: DevOps and documentation can be created once backend and frontend contracts are aligned.
