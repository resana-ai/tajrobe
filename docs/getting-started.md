# Tajrobe · Choose a mentor

[README](../README.md) · [Interactive guide](explore.html) · [API and tools](../apps/web/public/reference/index.html) · [Agent permissions](agent-actions.md)

Find a mentor by skill, book an available time and keep the decisions and next steps from the conversation.

> **راهنمای فارسی**
> بر اساس مهارت مربی پیدا کنید، زمان آزاد را رزرو کنید و نتیجه و گام بعدی جلسه را نگه دارید. فایل [راهنمای تعاملی](explore.html) را از پوشهٔ پروژه در مرورگر باز کنید و «فارسی» را انتخاب کنید.

## Install for development

Start Resana Core on `http://localhost:8080`. Register [the product manifest](../deploy/resana/product.yaml) with the web callback `http://localhost:3360/api/auth/callback`. Keep the public issuer identical in the API and browser. From inside a container, use an internal address that actually reaches Core. The default Compose path uses the Docker host gateway.

Use Docker with Compose v2. From the root of this repository, make an environment file without replacing an existing one.

```sh
test -f .env || cp .env.example .env
```

Set `CORE_CLIENT_SECRET` to the credential for `tajrobe-api`. Use a new, random `SESSION_SECRET` of at least 32 characters. Keep both values private. The [environment example](../.env.example) names the rest.

Generate a separate random `CALENDAR_FEED_SECRET` of at least 32 characters for private calendar links. The web session has its own `SESSION_SECRET`. Use `CORE_DOCKER_URL` for the address reachable from Compose. For confirmations that depend on payments, connect the event consumer to the same authorized broker used for the workspace’s payment events. Without that connection, a paid reservation can stay pending.

For an isolated demonstration, the optional `docker compose run --rm api python -m tajrobe_api.scripts.seed` command loads example mentors. Use a free test offering. A mentor-provided meeting link and a configured Jitsi room are separate options. Configure `TAJROBE_JITSI_BASE_URL` only for an endpoint you operate.

```sh
docker compose up --build
```

In a second terminal run `docker compose ps`. Open [the English app](http://localhost:3360/en) or [the Persian app](http://localhost:3360/fa). The API listens on port `9360`. [API readiness](http://localhost:9360/readyz) should report success before sign-in. For a temporary stop use `docker compose stop` to keep your data.

## Prepare a session with a mentor

1. Use a test mentor account with a published offering and availability. Pick a topic, language and time zone in a separate learner session.
2. Review the mentor, time, fee and cancellation terms before requesting a booking. An open time can be held by another learner while you review it.
3. Check the resulting booking status. For paid sessions, wait for the payment receipt before treating a slot as confirmed. Avoid making a real charge during setup.
4. Prepare a focused question. After an authorized test meeting, save a note and follow-up action and check what is visible to each participant.

<details>
<summary>See the dark-mode interface</summary>

![Tajrobe mentor directory and session preparation in dark mode](images/resana-dark.png)

</details>

## System design

```mermaid
flowchart LR
    Learner["Learner"] --> Web["Web · 3360"]
    Mentor["Mentor"] --> Web
    Web --> API["Tajrobe API · 9360"]
    API --> DB[("Availability, holds and sessions")]
    API --> Core["Core identity and approvals"]
    Core --> Payments["Billing and payment events"]
    Payments --> Consumer["Event consumer"]
    Consumer --> DB
    DB --> Worker["Expiry and follow-up"]
    Worker --> Core
```

The mentor publishes availability. The API checks it again at booking time and records a hold. Confirmation depends on the booking type and, for a paid offering, the payment event. Scheduled work expires abandoned holds. Review the existing booking before starting another payment attempt.

## Connect to Core

Read [the registration](../deploy/resana/product.yaml) to check the browser callback, API audience, tools, scopes and events. The web origin, the service URL seen by Core and the Core URL seen by the service are separate settings. Verify every URL from the process that uses it. A server running inside a container resolves `localhost` to itself.

Check the booking status in both participant accounts. A private calendar feed needs its own signing secret. A meeting provider, payment processor and notification destination each need their own configuration and receipt.

## Follow a request

Open [the local walkthrough](explore.html) from the checkout. Choose **System design** to inspect the sign-in, API, storage and agent boundaries. In **Reference**, select a category, then press `/` to search. Follow a result to inspect its exact parameters and response. A listed operation can require an active installation, a particular role or separate provider configuration.

| Observation | First check |
| --- | --- |
| The app opens but sign-in returns to the wrong place | Compare the public issuer and exact callback with [the registration](../deploy/resana/product.yaml). Check the port and scheme. |
| A record is missing | Check the owning account, workspace, date range, status filters and visibility. Confirm the same user can open the original record. |
| The assistant cannot perform a task | Check the [action policy](agent-actions.md), enabled tools and granted scopes. Preserve the draft if a provider is unavailable. |
| A response was interrupted | Reopen the record to check its status. Compare the action and receipt before repeating anything that can create a second request. |

## Related guides

- [Core setup and callbacks](external-core.md)
- [Booking contract](../deploy/resana/product.yaml)
