# Tajrobe with external Core

Use `compose.external.yaml` by itself in Coolify or Docker Compose 2.24+. It runs the migrations, API, event relay, event consumer, worker and web app on the existing private network `resana-production`. It includes no database, broker, provider keys or sample mentors.

1. Load `deploy/resana/product.yaml` into Core and give Core the same `TAJROBE_WEB_URL`, and `TAJROBE_API_URL=http://tajrobe-api:8000` for its MCP gateway. Provision the `tajrobe-api` client secret.
2. Provide PostgreSQL with a migration role and a runtime role that has only table and sequence rights. Use `postgresql+asyncpg://` addresses.
3. Route the web origin to `tajrobe-web:3000`. Route `/v1/mentors/*` and `/v1/calendar.ics` on `TAJROBE_PUBLIC_API_URL` to `tajrobe-api:8000`: calendar apps read their private links there. Do not write query strings to the proxy log, because these links hold their secret in it. Keep the rest internal.
4. Check `/readyz`, sign in, and book one free session before opening traffic.

## Find a session by code

In Career Copilot, select **Find a mentor session by code** (یافتن جلسهٔ منتوری با کد رزرو).
Enter the booking code from your confirmation. This workflow uses a single
`tajrobe.search_records` read with `booking_only=true`, `limit=1` and the entered
code as `q`. It does not contact a model or reserve a time. Only the participant
with the `tajrobe.bookings:read` scope can see a result. The usual mentor and
mentee visibility rules still apply.

The result includes `exact_session_id` only when the complete code matches
a visible session on the current page. The code is case-insensitive. A partial
match, inaccessible booking or unrelated title produces no receipt. The
conversation shows the mentor or learner name and an **Open session** link.
The person signs in to Tajrobe to view the record. A booking code never grants access.

After upgrading the MCP server, synchronize the product manifest with Core and
check the tool classification before enabling the workflow. An earlier tool
definition can require a fresh review. Review the changed inputs before accepting it.

## Copilot approval details

Deploy the Tajrobe API before enabling the updated Core gateway. For `book_session`, `cancel_session` and `ask_question`, Core reads the current terms from the internal `POST /v1/agent/review` endpoint on the registered API origin. Keep this route private. Core sends the delegated bearer token, matching workspace, action and target ID. Only a booking request includes a proposed time with an offset. The endpoint does not receive the question, session goal or cancellation reason.

| Request | Required scopes | Verified details |
|---|---|---|
| Book | `tajrobe.bookings:write`, `tajrobe.mentors:read` | Active mentor and offering, available time in Tehran, duration and price |
| Cancel | `tajrobe.bookings:write`, `tajrobe.bookings:read` | Participant in the current workspace, session code, booked time and price, estimated refund if applicable |
| Ask | `tajrobe.questions:write`, `tajrobe.mentors:read` | Active mentor, short-question offering and price |

The account holder can approve or reject the exact request. To change a detail, reject it and ask Copilot for a new proposal. A preview never reserves a time or charges a card. Before spending an approval, Core checks the terms again. If the price, time or other reviewed fields changed, or the endpoint is unavailable, no action is sent. Open a fresh proposal to continue. A paid session still needs payment on the checkout page.

## Required settings

`CORE_INTERNAL_URL`, `CORE_PUBLIC_URL`, `KAFKA_BOOTSTRAP`, `TAJROBE_DATABASE_URL`, `TAJROBE_MIGRATION_DATABASE_URL`, `TAJROBE_WEB_URL`, `TAJROBE_PUBLIC_API_URL`, `TAJROBE_CORE_CLIENT_SECRET`, `TAJROBE_CALENDAR_FEED_SECRET`, `TAJROBE_WEB_SESSION_SECRET`.

With `ENVIRONMENT=production`, which both images set, the API, the relay, the consumer, the worker, the migrations and the web app refuse to start with a development secret, a missing secret or a public address without https. The message names the setting and never prints its value.

Secrets are independent random values of at least 32 bytes. Validate with `docker compose -f compose.external.yaml config --quiet`.

## Updates and rollback

[Backup, restore and rollback](runbooks/backup-restore-rollback.md) has the steps.

## What depends on Core

| Core | Used for | When it is down |
|---|---|---|
| Sign-in | every private page and call | 503, nobody is let in by default |
| Checkout and `core.invoice.paid` | paid sessions, questions and seats | a paid item cannot be opened; an open one waits |
| Files | attachments and recordings | uploads answer 503 |
| Messages, notifications | work email codes, inbox notices | codes answer 503; notices wait in the outbox |
| AI | match explanations, note drafts, transcripts | the feature is hidden or says it is unavailable |
| Entitlements | questions a month | the free plan's limit applies |

## From session notes to a personal goal

Set `MASIR_WEB_URL` to the HTTPS origin of the Masir web app. The matching chart value is `env.masirWebUrl`. Leave it empty in a standalone installation. Tajrobe hides this option if the URL includes credentials, an application path, a query or a fragment.

After a completed session the learner can copy one next step, choose a role in Masir and paste the text into the optional reason field under **More options**. The learner reviews the goal before saving. The link sends neither a referrer nor session details. The clipboard is shared with other applications on the user's device, so only copy text intended for the goal. A blocked clipboard leaves the step available for manual copying.

## Money

A checkout is charged to the workspace the person selected. Core has no refund or payout call, so Tajrobe records what is owed and Resana staff make the bank transfer, then enter its reference on the staff desk. Nothing is shown as sent before that.
