# Quickstart & Verification Guide: Tajrobe MVP

**Branch**: `001-tajrobe-mvp` | **Date**: 2026-10-11 | **Status**: Approved

This guide outlines prerequisites, environment configuration, service startup commands, and end-to-end validation flows for developers and reviewers running Tajrobe locally.

---

## 1. Prerequisites

Ensure the following runtimes and tools are installed:
- **Python**: 3.14+ managed via [`uv`](https://docs.astral.sh/uv/)
- **Node.js**: 24 LTS with [`pnpm`](https://pnpm.io/) 12+
- **Container Runtime**: Docker Desktop or Podman with Compose support

---

## 2. Infrastructure Setup (Local Development)

Start local PostgreSQL 18 and Valkey containers via `compose.yaml`:

```bash
docker compose up -d postgres valkey
```

### Environment Configuration

#### Backend (`apps/api/.env`)
```ini
ENVIRONMENT=development
DATABASE_URL=postgresql+asyncpg://tajrobe:tajrobe_secret@localhost:5432/tajrobe_db
VALKEY_URL=redis://localhost:6379/0
CORS_ORIGINS=["http://localhost:3000"]
AUTH_MOCK_ENABLED=true
CORE_BILLING_MOCK_ENABLED=true
```

#### Frontend (`apps/web/.env.local`)
```ini
NEXT_PUBLIC_API_URL=http://localhost:8000/v1
NEXT_PUBLIC_DEFAULT_LOCALE=fa
NEXT_PUBLIC_DEFAULT_THEME=day
```

---

## 3. Database Migration & Seed Data

Run Alembic migrations to establish the schema and seed sample mentor profiles:

```bash
# Navigate to backend and apply migrations
cd apps/api
uv run alembic upgrade head

# Seed initial verified mentors (Maryam in Berlin, Reza in Tehran)
uv run python -m tajrobe_api.scripts.seed
```

---

## 4. Running the Applications

### 4.1 FastAPI Backend (`apps/api`)
```bash
cd apps/api
uv run uvicorn tajrobe_api.main:app --host 0.0.0.0 --port 8000 --reload
```
*Docs available at `http://localhost:8000/docs` | MCP endpoint at `http://localhost:8000/mcp`*

### 4.2 Background Task Worker (`apps/worker`)
```bash
cd apps/worker
uv run python -m tajrobe_worker.main
```

### 4.3 Next.js 16 Web Frontend (`apps/web`)
```bash
cd apps/web
pnpm install
pnpm dev
```
*Web app accessible at `http://localhost:3000`*

---

## 5. End-to-End Validation Scenarios

### Scenario 1: Search, Filter & Guided Match
1. Open `http://localhost:3000` in your browser.
2. Verify the page renders in **Persian (RTL)** with **IRANYekan** font and the **Day** theme without flickering.
3. Test the theme switcher popover: toggle between `Day`, `Night`, and `Dark-Blue` and verify CSS variable updates.
4. In the search input, type `Go` or `Backend`. Confirm Maryam's card appears displaying her Berlin/Tehran dual-timezone availability, Bayesian rating, and "Work email verified" badge.
5. Click "کمکم کن انتخاب کنم" ("Help me choose"), complete the guided questionnaire, and confirm the system presents relevant mentor suggestions.

### Scenario 2: 10-Minute Hold & Escrow Booking
1. On Maryam's profile, select the "مصاحبه‌ی تمرینی" (System Design Mock Interview) offering.
2. Select an open slot for Thursday.
3. Observe the 10-minute hold countdown timer starting. Verify in another browser session that the selected slot now displays as unavailable.
4. Fill in the pre-session goal ("آمادگی برای مصاحبه سیستم دیزاین") and attach a test PDF resume.
5. Click "پرداخت امن" (Secure Escrow Checkout). In development mode, the mock Core Billing adapter immediately transitions payment to confirmed.
6. Verify redirect to the confirmed booking receipt page with booking code (e.g., `TJB-10294`).

### Scenario 3: Live Session Room & Attendance Witness
1. Navigate to the session room URL: `http://localhost:3000/sessions/TJB-10294`.
2. Click "ورود به جلسه" (Join Meeting).
3. Inspect network requests to confirm a `POST /v1/bookings/{id}/join` was recorded with an immutable attendance timestamp.
4. Verify both Google Meet and Skyroom meeting links are displayed.
5. Test the "مشکل اتصال" (Connection Problem) action and confirm the session offers a free slot reschedule.

### Scenario 4: Completion, Action Items & Payout Buffer
1. Mark the session as completed by both participants.
2. In the mentor dashboard, publish session notes and two action items ("مطالعه فصل مقیاس‌پذیری", "تمرین طراحی کش").
3. As the mentee, submit a 5-star rating with review text. Verify the review publishes to Maryam's public profile and recalculates her Bayesian average.
4. Verify the 24-hour dispute countdown begins.
5. In test scripts, trigger worker sweep `uv run python -m tajrobe_worker.jobs.release_escrow` and confirm payout creation to the mentor's Sheba account.

---

## 6. Automated Testing Verification

Execute the complete multi-tier test suite:

```bash
# Backend unit & integration tests (target ≥ 85% coverage)
cd apps/api
uv run pytest --cov=tajrobe_api tests/

# API contract tests with Schemathesis
uv run pytest tests/contract/

# Frontend component & unit tests
cd apps/web
pnpm test

# Playwright E2E and WCAG 2.2 AA accessibility audit
pnpm test:e2e
```
