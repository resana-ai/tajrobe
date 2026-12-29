# Developing Tajrobe

[Product overview](README.md) · [Installation](docs/guide/en/deployment.md) · [API and tool inventory](docs/guide/en/interfaces.md)

## What it does

- **Find a mentor** by topic, skill, language and price, in Persian or English, or answer three questions and get up to five matches with the reasons.
- **Book a session** from times the mentor really offers. A time is held for ten minutes, and a paid session is confirmed when Core reports the payment.
- **Meet** through the mentor's own meeting link. Joining from the session page records attendance.
- **Finish** with notes, next steps and a review. A dispute can be opened for 24 hours.
- **Ask a short question**, typed or recorded, answered within 72 hours or owed back.
- **Group sessions** for up to 20 people with a question queue.
- **Be a mentor**: profile, work email check, offerings, weekly hours, days off, calendar link and earnings.
- **Staff desk**: disputes, reports, and the bank transfers for refunds and payouts.

Agents use the same rules through [registered MCP tools](docs/agent-actions.md) at `/mcp/`. Booking and asking wait for a person's approval in Resana.

## How it fits together

| Path | What |
|---|---|
| `apps/api` | FastAPI, the MCP server, the event relay and consumer |
| `apps/worker` | expiry, settlement, transcripts, deletions, every minute |
| `apps/web` | Next.js, Persian first, English at `/en` |
| `deploy/resana/product.yaml` | what Core knows about Tajrobe; Core keeps an identical copy |

Sign-in, payments, files, messages, AI and audit go through Resana Core. There is no pretend mode: without Core, those parts say they are unavailable. See [Tajrobe with external Core](docs/external-core.md).

## Run it

Start Resana Core first. Then:

```sh
test -f .env || cp .env.example .env   # fill in CORE_CLIENT_SECRET, SESSION_SECRET and CALENDAR_FEED_SECRET
docker compose up --build

# Optional, from a second terminal after startup in a disposable database
docker compose run --rm api python -m tajrobe_api.scripts.seed   # optional sample mentors
```

The web app is on http://localhost:3360 and the API on http://localhost:9360.

## Check it

```sh
uv sync --all-packages
uv run ruff check . && uv run ruff format --check apps prompts
TEST_DATABASE_URL=postgresql+asyncpg://… uv run pytest   # an empty database whose name contains "test"
pnpm install && pnpm --filter ./apps/web typecheck && pnpm --filter ./apps/web test
```

## Brand

Tajrobe follows the canonical modular visual identity of the Resana product family. Every product in the ecosystem shares standard stroke weight, uniform rounded terminal caps, and the signature **`copper_blue`** gradient representing energy and progress from job seeker to opportunity.

### Symbolism & The Lightbulb Mark
The Tajrobe mark depicts a **luminous lightbulb** seated upon two modular base rings:
- **Upper Bulb Contour**: Rendered in the Resana `copper_blue` gradient (`#FF9A4D` $\rightarrow$ `#FF5C47` $\rightarrow$ `#8B5CF6` $\rightarrow$ `#38BDF8`), illuminating career pathways and wisdom transfer.
- **Upper Base Ring**: **Copper (`#FF9A4D`)**, representing the mentee / job seeker side.
- **Lower Base Ring**: **Sky Blue (`#38BDF8`)**, representing the mentor / employer side.

### Color Palette

| Swatch | Color Name | Hex Code | Semantic Role |
|:---:|---|---|---|
|  | **Copper** | `#FF9A4D` | Mentee / jobseeker side, warm accent, gradient start |
|  | **Red Copper** | `#FF5C47` | Mid-warm transition, emphasis, critical alerts |
|  | **Violet** | `#8B5CF6` | AI intelligence, core connection, Model Context Protocol (MCP) |
|  | **Sky Blue** | `#38BDF8` | Mentor / employer side, technology, gradient destination |
|  | **Ink** | `#0B1020` | Canvas base, dark mode background, high-contrast dark text |
|  | **Paper** | `#F6F4EF` | Clean surface background, light-mode canvas, warm typography |
