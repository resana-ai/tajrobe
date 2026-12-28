# Tajrobe — Build, Run & AI Guide

[First session](../getting-started.md) · [Interactive guide](../explore.html) · [API and tools](../../apps/web/public/reference/index.html) · [External Core](../external-core.md)

## 0. What this product is

Tajrobe (تجربه) lets a learner find a mentor, choose a published offering, reserve a time and prepare for the meeting. The mentor manages availability, sessions and follow-up. Start with a free offering and two test accounts. Keep paid checkouts and external notifications disabled in an isolated exercise.

## 1. Prerequisites

The shortest path uses Docker Compose v2 and a running Resana Core. The [development stack](../../compose.yaml) supplies PostgreSQL and the product processes. Run Core separately. Register [Tajrobe's manifest](../../deploy/resana/product.yaml) in Core with the public callback `http://localhost:3360/api/auth/callback`.

For source work, use Python 3.14 with uv, Node.js 24 with pnpm 12, and PostgreSQL. These versions match the [CI workflow](../../.github/workflows/ci.yml). Use an empty, separate database for tests.

## 2. Repository layout

| Directory | Where to start |
|---|---|
| [apps/web](../../apps/web) | Bilingual Next.js UI, the sign-in callback and the frontend's API client |
| [apps/api](../../apps/api) | FastAPI routes, Alembic migrations, the [MCP server](../../apps/api/src/tajrobe_api/mcp/server.py) and [Core client](../../apps/api/src/tajrobe_api/services/core_client.py) |
| [apps/worker](../../apps/worker) | [Scheduled jobs](../../apps/worker/src/tajrobe_worker/main.py), including expiry, reminders and transcript processing |
| [prompts/tajrobe](../../prompts/tajrobe) | Evaluation templates, synthetic cases and scoring rules |
| [deploy](../../deploy) | Registration, image definitions and Helm deployment files |

## 3. Local development — full stack

### 3.1 Environment variables

From the repository root, create your development file once. Keep it out of version control.

```sh
test -f .env || cp .env.example .env
```

Configure the following entries in [the example](../../.env.example) before starting services.

| Setting | Development purpose |
|---|---|
| `CORE_ISSUER` | Public issuer matching Core's tokens, normally `http://localhost:8080` |
| `CORE_DOCKER_URL` | Core as reached from a container. Compose defaults to `http://host.docker.internal:8080`. |
| `CORE_CLIENT_ID`, `CORE_CLIENT_SECRET` | API client `tajrobe-api` and its matching private credential |
| `APP_URL`, `OIDC_CLIENT_ID` | Browser origin `http://localhost:3360` and public client `tajrobe-web` |
| `SESSION_SECRET` | A fresh random secret of at least 32 characters for the web login flow |
| `CALENDAR_FEED_SECRET` | A separate random value of at least 32 characters to enable personal calendar subscriptions |
| `TAJROBE_JITSI_BASE_URL` | Optional HTTPS origin for your Jitsi installation. Otherwise the mentor can provide a meeting link. |
| `KAFKA_BOOTSTRAP` | Broker available to the product and Core for the event-driven flows |
| `RESANA_COPILOT_URL` | URL for the Core assistant. The web service in Compose derives it from the public issuer. |

### 3.2 compose.yaml services

```sh
docker compose up --build
```

In a second terminal, run `docker compose ps --all`. PostgreSQL must become healthy. The one-shot `migrate` service should exit successfully. The web, API, relay and worker each have a different job. The relay delivers queued notices to Core and publishes events. The worker handles scheduled tasks.

The consumer runs only with the `events` profile. When the broker is configured, start with `docker compose --profile events up --build`. Incoming payment and privacy events require this consumer. A running web process alone cannot confirm a payment.

### 3.3 Database and migrations

Compose applies migrations before the product processes start. For a disposable demonstration, load example mentors after startup.

```sh
docker compose run --rm api python -m tajrobe_api.scripts.seed
```

For a source checkout, use the following sequence with `DATABASE_URL` already set to your private development database. Use a PostgreSQL URL with the `postgresql+asyncpg` driver.

```sh
uv sync --frozen --all-packages
pnpm install --frozen-lockfile
(cd apps/api && ../../.venv/bin/alembic upgrade head)
```

### 3.4 Running each app

For a source run, supply the environment variables to each process. Use host-reachable URLs for `CORE_API_URL`, `CORE_JWKS_URL`, `OIDC_ISSUER` and `API_INTERNAL_URL`. With a single Core on port 8080, the discovery keys are at `http://localhost:8080/.well-known/jwks.json` and the web server reaches Tajrobe at `http://localhost:9360`. Run each command in its own terminal from the repository root. Choose either this setup or Compose for the web and API ports.

```sh
.venv/bin/python -m uvicorn tajrobe_api.main:app --host 127.0.0.1 --port 9360
.venv/bin/python -m tajrobe_api.events.relay
.venv/bin/python -m tajrobe_worker.main
pnpm --filter web dev --port 3360
```

For a configured event broker also run `.venv/bin/python -m tajrobe_api.events.consumer`. Check [readiness](http://localhost:9360/readyz), [API docs](http://localhost:9360/docs) and [the mentor directory](http://localhost:3360/en/mentors). The MCP mount is `/mcp/`. To try a booking, follow [the session walkthrough](../getting-started.md#prepare-a-session-with-a-mentor).

### 3.5 Running tests

**The API test fixture can erase its database.** Set `TEST_DATABASE_URL` to an empty disposable PostgreSQL database whose name contains `test`. The [fixture](../../apps/api/tests/conftest.py) controls the Core HTTP boundary. A real sign-in needs a separate browser check with a test Core.

```sh
: "${TEST_DATABASE_URL:?Set a disposable Tajrobe test database first}"
uv run --frozen pytest apps/api/tests
pnpm --filter web typecheck
pnpm --filter web test
pnpm --filter web lint
pnpm --filter web build
```

## 4. Docker and images

[The Python image](../../deploy/docker/python.Dockerfile) runs the API or, with different commands, the relay, consumer and worker. [The Next image](../../deploy/docker/next.Dockerfile) serves the standalone web bundle. Compose maps internal ports 8000 and 3000 to host ports 9360 and 3360 respectively. For a development pause, `docker compose stop` preserves database volumes.

## 5. Kubernetes and Helm

The [Tajrobe chart](../../deploy/helm/tajrobe) depends on a sibling chart. Render it with your deployment overlay and check the migration, worker containers and published image digests before a release. Follow the [image pinning instructions](../../deploy/helm/tajrobe/README.md) and the [rollback procedure](../runbooks/backup-restore-rollback.md).

```sh
helm dependency build deploy/helm/tajrobe
helm lint --strict deploy/helm/tajrobe
helm template tajrobe deploy/helm/tajrobe
```

## 6. AI features

The [AI client](../../apps/api/src/tajrobe_api/ai/__init__.py) masks supported identifiers and uses Core's `/platform/v1/ai/openai/v1/chat/completions` endpoint. Core manages provider access. For transcription, the API submits a Core file reference to `/platform/v1/ai/audio/transcriptions`. Keep provider keys out of the product and its browser.

### Tasks

- [Mentor matching](../../apps/api/src/tajrobe_api/services/match_engine.py) ranks mentors from the supplied criteria. If an optional explanation fails, the person can still inspect the mentor's details.
- [Session preparation and notes](../../apps/api/src/tajrobe_api/services/session_service.py) can request structured drafts. The service can report `ai_unavailable`. Preserve the learner's question or notes for manual editing.
- [Agent actions](../agent-actions.md) describe each tool and its authority. Checking availability, proposing a booking and confirming a booking are distinct steps. Outward actions wait for the person's approval. Critical actions return the user to the relevant product page.

### Prompt benchmarks

`uv run --frozen python -m prompts.tajrobe.evaluation --help` lists the tasks. [The evaluator](../../prompts/tajrobe/evaluation.py) sends one masked model request per case through Core when invoked with a task. Such a run needs an authorized test client and AI budget. If Core cannot complete the run there is no score. The [offline prompt tests](../../apps/api/tests/unit/test_ai_prompts.py) check template rendering and scoring. Neither type of test confirms an appointment or measures an end-to-end meeting.

## 7. AI-first readiness checklist (per product)

- Confirm the assistant opens in the requested language for the selected workspace without submitting a task.
- Check a published mentor, then try a time that has just been taken. Verify the current booking before retrying.
- Review the draft, approval status and final receipt separately. Confirm that cancelling the approval causes no second booking.
- Exercise the manual note workflow with AI unavailable.

## 8. Tests and CI

[CI](../../.github/workflows/ci.yml) includes Python and web checks, offline prompt evaluation, web builds and image scans. Run `pnpm --filter web e2e` separately in an isolated environment with the browser dependencies and working Core test services. Use synthetic accounts and private mail capture.

## 9. Troubleshooting

| Symptom | Next check |
|---|---|
| Public pages work but sign-in loops | Compare the issuer, public callback and web port with the manifest. Check container access to discovery and the public signing keys. |
| The page loads but a service action reports 503 | Verify the API client and Core route. For an AI action, check workspace access and available budget. Keep unsaved text. |
| A paid booking stays pending | Inspect the consumer's broker connection and payment receipt. Follow [escrow reconciliation](../runbooks/escrow-reconciliation.md) before repeating a checkout. |
| A calendar subscription is missing | Check the independent feed secret and the account page. A downloaded event and a subscription have different lifetimes. |
| An appointment time is wrong | Check both account time zones and the original UTC slot. Compare the calendar export with the stored booking. |

