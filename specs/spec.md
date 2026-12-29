# Tajrobe (تجربه) — Sessions with Someone Who Has Walked the Path

> "Talk to someone who has walked the path."

| | |
|---|---|
| Side | Job Seeker |
| Users | **Mentee:** job seeker, student or junior, career switcher, professional facing an interview or offer negotiation, someone preparing for remote/overseas work · **Mentor:** experienced professional in Iran or an Iranian abroad (engineer, PM, designer, recruiter, CFO, …) |
| Domain | `tajrobe.resana.ai` — placeholder |
| Repository | `resana-ai/tajrobe` |
| Namespace | `tajrobe` |
| Wave | 5 |
| Revenue model | Commission per session, office-hours seats, paid questions — charged only when the service is delivered · Optional "Tajrobe Pro" subscription for mentors · Organization credit pack (post-MVP) · Free service with zero fee · All of it through `billing` |

> **Engineering contract.** Every engineering aspect of this repository — stack and versions, repository structure, backend, frontend, design system, tests, Docker, Kubernetes & Helm, GitOps with Argo CD, OpenTofu/Terraform, Ansible, CI/CD and publishing to GHCR, observability, security and supply chain, data/migration/backup/recovery, documentation, and the Definition of Done — is governed by [`resana-ai/engineering-handbook.md`](https://github.com/resana-ai/engineering-handbook). This product document specifies **what Tajrobe does**; the handbook specifies **how it is built**. Where the two ever diverge, the handbook wins, and the divergence must be recorded as an ADR in `docs/adr/`.
>
> **Language precedence.** The handbook states: *"This document takes precedence over the 'Language' column in the service tables of the product documents: the backend of all services is Python 3.14 + FastAPI."* The Service Table in §4 below already reflects that: all backend services and workers are **Python 3.14 + FastAPI 0.142 + Pydantic 2.13 + SQLAlchemy 2.1 async**, installed with **uv**, and served by **Uvicorn**. Any earlier "Go" assignment in this document has been corrected.

---

## Table of Contents

1. [Why It Works Standalone](#1-why-it-works-standalone)
2. [Users and Main Scenarios](#2-users-and-main-scenarios)
3. [Features](#3-features)
4. [Independent Product Architecture](#4-independent-product-architecture)
5. [Data Model](#5-data-model)
6. [API and MCP](#6-api-and-mcp)
7. [AI in the Product](#7-ai-in-the-product)
8. [External Integrations](#8-external-integrations)
9. [Integration with Resana Core and Other Products](#9-integration-with-resana-core-and-other-products)
10. [Privacy, Security, and Responsible AI](#10-privacy-security-and-responsible-ai)
11. [MVP and Roadmap](#11-mvp-and-roadmap)
12. [Success Metrics and Revenue](#12-success-metrics-and-revenue)
13. [Risks and Open Questions](#13-risks-and-open-questions)
14. [Repository Structure and Engineering Alignment](#14-repository-structure-and-engineering-alignment)
15. [Definition of Done](#15-definition-of-done)

---

## 1. Why It Works Standalone

**The real problem.** At career-defining moments — the first résumé, the first technical interview, a career switch, an offer negotiation — advice from one experienced person helps more than any tool. But in Iran, reaching such a person depends on your personal network: LinkedIn messages go unanswered, Telegram groups give generic and contradictory advice, and the claims of social-media "consultants" cannot be verified. Payment is usually card-to-card and before the session, with no guarantee the session even happens; last-minute cancellation or a no-show has no rule. On the other side, experienced professionals — inside Iran and Iranians abroad — want to help or monetize their experience, but they lack a booking tool, a way to receive money, reminders, and credibility. Their time is wasted on coordination and chasing payments.

**What Tajrobe does.** It is a mentoring marketplace: find a mentor by role, company, skill, language, and price; book a 1:1 session (résumé review, **human mock interview**, career-path advice, salary-negotiation prep), a group session (office hours), or a short text/voice question. The mentee's money is **held until the end of the session**; the cancellation, reschedule, and no-show rules are clear up front; and after the session, notes, action items, and a review remain. The mentor has a profile, offerings and prices, availability, payouts to Sheba (through `billing`), and credibility that is built **only from real sessions**. Masir builds the career roadmap with AI; Sohbat rehearses interviews with AI; Tajrobe puts a **real person** next to you.

**A user story — Tajrobe alone, with a Resana account.**

1. **Ali**, 24, junior backend developer in Tabriz, has a technical interview in two weeks and has never done a system-design interview.
2. He signs in with "Sign in with Resana" at `tajrobe.resana.ai` and filters: "mock interview", skill Go, language Persian, up to 8,000,000 IRR, available this week. The first result is **Maryam**: Senior Backend Engineer in Berlin with 9 years of experience, 47 completed sessions, rating 4.9, and a "Work email verified" badge. Each mentor card carries a one-line "Why she fits you".
3. He picks a 60-minute "system-design mock interview" for 6,500,000 IRR on Thursday at 19:00 Tehran time (Maryam sees 17:30 Berlin). The slot is held for 10 minutes to pay; the payment page states that money is held until the end of the session and what the cancellation rule is.
4. In the pre-session form he writes his goal and attaches his résumé; only Maryam sees it, and her access ends 7 days after the session.
5. Reminders at T−24h and T−1h arrive by SMS and Bale. Maryam's Google Meet room link is on the session page, and Skyroom is a fallback. The session is not recorded because Ali did not consent — recording requires both parties' consent.
6. After the session, Maryam writes feedback and four action items from her notes (with an AI draft she edits and publishes). Ali ticks them off in his list and sets reminders.
7. Both press "session completed", and Ali records 5 stars and a short review. 24 hours later, without a dispute, funds are released and, in the weekly payout, after the commission, they go to Maryam's Sheba.
8. Three weeks later Ali gets an offer and asks another mentor a **two-minute voice question**: "Is an offer of 38 million for this role in Tabriz reasonable? How do I negotiate?" (1,800,000 IRR). The answer arrives within 48 hours; if it doesn't arrive within 72 hours, the money is refunded automatically.

**It also works standalone for a mentor.** Maryam, without any other product, has a profile, three offerings (one free), Thursday availability, a Jalali and Gregorian calendar side by side, automatic reminders, and a weekly payout — no more "when are you free?" messages and no more card-to-card chasing.

**International analogues and our difference**

| Analogue | What it does | Tajrobe's difference |
|---|---|---|
| ADPList | Mentoring marketplace, mostly free and volunteer | Free and paid sessions side by side, funds held until the end of the session, Persian and Jalali calendar |
| MentorCruise | Long-term mentoring via monthly subscription | MVP is single sessions and short questions; multi-session bundles come later |
| interviewing.io | Anonymous mock interviews with senior engineers | Mock interviews for all roles, not only engineering; Persian and English |
| Topmate | 1:1 calls and paid text questions with experts | Same pattern with Persian voice questions, payouts to Sheba, and anti-off-platform-payment rules |
| In Iran: Telegram groups, LinkedIn/Instagram DMs, independent consultants | Fragmented, no payment or quality guarantee | Structured search, credibility from real sessions, safe payment, cancellation and no-show rules |

**What is different for Iran**

- **Trust in payment:** instead of card-to-card before the session, funds are held until the end of the session, and refunds follow a rule (the lawful custody-and-split path — see §13).
- **Iranian mentors abroad:** Persian-speaking with international experience; dual-timezone display; payouts only to an Iranian Sheba — a mentor without an Iranian account gives free sessions.
- **Unstable internet:** two meeting platforms (Google Meet and Skyroom), a "connection problem" button and a free reschedule; a lightweight internal room after MVP.
- **Calendar and money:** Jalali dates, official holidays, Friday off and Thursday half-day in defaults; prices in Toman; SMS and Bale reminders; English mock interviews for remote and overseas work side by side with Persian sessions.

---

## 2. Users and Main Scenarios

| Persona | Situation | What they want | Channel |
|---|---|---|---|
| Ali — Junior | Backend, Tabriz | A mock interview with a real person | Mobile web + Bale |
| Samira — Career switch | Math teacher who wants to become a data analyst | Path advice and résumé review | Web |
| Kian — Offer negotiation | Senior DevOps, Tehran | Negotiation prep with someone who knows this market | Web |
| Maryam — Paid mentor | Senior Backend in Berlin | Help and income without coordination/payment hassle | Mentor panel |
| Reza — Free mentor | Product manager in Tehran | A monthly office hours for the community | Mentor panel |

**Scenario 1 — Finding a mentor and booking a paid session**
1. Search with facets, or "Help me choose" (goal, role, skills, budget) → a `tajrobe-match` suggestion with a reason.
2. Pick the suggestion and a slot (in the viewer's timezone and Jalali date) → a 10-minute `SlotHold` → paid: `POST /platform/v1/checkout-sessions` → payment → `core.invoice.paid` → `confirmed`; free: immediate confirmation → `tajrobe.session.booked`.
3. Pre-session form (goal, questions, attachments with consent); reminders 24h and 1h before for both sides.

**Scenario 2 — Session and after**
1. "Join session" → platform link + entry time for each side (attendance witness); recording only if both parties consented before the start.
2. End → both press "completed" or auto-confirm 2 hours after the end if no report has arrived → `tajrobe.session.completed`.
3. Notes and action items (optional AI draft from the mentor's notes) → mentee review within 7 days → `tajrobe.review.published`; fund release 24 hours after the end if there is no dispute → weekly payout to Sheba.

**Scenario 3 — Cancel, reschedule, no-show** (default, versioned policy; snapshot on the booking)

| Event | Mentee | Mentor |
|---|---|---|
| Mentee cancels ≥ 24h before | Full refund | — |
| Mentee cancels < 24h before | 50% refund | 50% of the amount, after commission |
| Mentee no-show (15 min, with attendance witness) | No refund | Full amount, after commission |
| Mentor cancels or no-shows | Full refund + 10% goodwill credit | Recorded in the credibility metric; 3 in 90 days → temporary suspension |
| Declared "connection problem" | One free reschedule | One free reschedule |
| Reschedule request | Free up to 24h before, once | Mentor proposes 3 slots; if the mentee rejects all 3 → full refund |

**Scenario 4 — Short text or voice question**
1. Mentee picks the "question" offering: text up to 1,500 characters or voice up to 3 minutes (transcribed via `ai` for the mentor) with optional attachment → paid or free.
2. Mentor answers within 72 hours with text or voice, or declines; one short follow-up is allowed. No answer or decline → automatic full refund.

**Scenario 5 — Group session (office hours)**
1. Mentor sets topic, time, capacity (up to 20), and per-seat price (free or paid); mentees book seats and submit their questions in advance.
2. Mentor sees the question queue; in the MVP a group session is not recorded; mentor cancellation → refund for everyone.

**Scenario 6 — Becoming a mentor**
1. Application: current role, experience, skills (from `skills`), languages, and how to display the company (named, industry only, or hidden).
2. Verification: work-email OTP (only the fact of "verified" is kept, never the email itself), optional Tik credential, and for paid offerings a Trust-team review → offerings and prices, availability, buffer between sessions, minimum notice, and a daily cap; Sheba registered in `billing` with account-holder name match → profile active.

---

## 3. Features

### MVP
- **Mentee:** faceted search and reasoned suggestions; mentor profile with badges and reviews; 1:1 booking (résumé review, mock interview, career-path advice, salary-negotiation prep); payment with funds held; cancel and reschedule per policy; reminders; session page; notes and action items; review; short text and voice questions; "My sessions"; report and block.
- **Mentor:** application and profile; offerings (free or paid); availability with exceptions and official holidays; ICS feed; fixed room link or per-session link; answer questions; earnings dashboard and weekly payout to Sheba; credibility metrics and review reply.
- **Platform:** free and paid office hours; Trust & Safety console (mentor approval, reports, disputes, refunds); automatic masking of contact and payment info in messages; MCP with four README tools; plans and commission from `billing`.
- **Account:** timezone, calendar and notifications; favorites; saved goal for suggestions; goodwill credit; export and data deletion.
- **Money and trust:** mentor reschedule proposal with 3 slots, dispute before fund release, mentor monthly earnings statement, escalating warning and suspension.

### Post-MVP
- Lightweight internal room (WebRTC over an open-source SFU, self-hosted in the `tajrobe` namespace) with recording and transcript only with both parties' consent and AI notes from the transcript.
- Multi-session bundles and monthly mentoring, gift credit, organization credit pack for universities and bootcamps; anonymous mock interview; foreign-currency payment for mentees outside Iran via the international gateway of `billing`.
- Optional integrations: Vaght, Vitrin, Masir, Sohbat, Shafaf, Jooya, and Tik.
- Google Calendar busy times of the mentor and automatic Meet-link creation from `integrations` (with the mentor's consent); office-hours waitlist; saved search with alerts for a new mentor or slot.

### Out of scope
- Selling job referrals or hiring guarantees; doing an interview or homework on the user's behalf; sharing companies' confidential interview questions.
- Specialized legal, tax, immigration, or psychotherapy advice — a mentor tells their own experience, not a licensed professional opinion.
- Off-platform payment or settlement; recording without consent; face, tone, or emotion analysis; AI scoring of a mentee or mentor.
- Users under 18 (in the MVP).

### Feature details

#### Mentor discovery and search

| Feature | Behavior and rules | Phase |
|---|---|---|
| Search and facets | Role, company (only mentors who display the name), skill, language, offering type, price cap, "free only", availability within N days, and verification level; facet counts; Persian and Finglish normalization ("گولنگ" → Go) | MVP |
| Sort | Default "best fit" = fit × credibility × availability; options: rating, price, nearest slot; no paid placement | MVP |
| Result card | Display name, headline, company display per mentor's choice, badges, Bayesian rating and session count, lowest price or "free", nearest slot in the viewer's timezone | MVP |
| "Help me choose" | Goal form (target role, skills, need type, language, budget) → up to 5 mentors with a reason; the goal is saved as `MenteeGoal` for next time | MVP |
| Empty state | Suggests dropping the most restrictive filter ("Remove the price cap: 12 more mentors") and upcoming free office hours | MVP |
| Favorites | Bookmark a mentor; alert when a bookmarked mentor opens a new office hour | MVP |
| Public pages | Mentor profile and category pages (role, skill) with SSR and structured data; mentor can hide the profile from search engines | MVP |
| New mentors | 10% of first-page slots for mentors with fewer than 5 sessions, labeled "New" | MVP |
| Saved search | Alert when a mentor or slot matches the filters | Post-MVP |

#### Mentor profile and offerings

| Feature | Behavior and rules | Phase |
|---|---|---|
| Application | Current role, experience, skills from `skills`, languages, country and timezone, company display (`named`/`industry_only`/`hidden`), accepting the code of conduct; 18+ only | MVP |
| Verification | Work-email OTP (only the result is kept); optional Tik; Trust-team review of paid offerings within 3 business days | MVP |
| Writing assist | Suggest title and bio from the mentor's own input with `ai`; fact-lock and linter for prohibited claims (hiring or income guarantee, referral sales, confidential interview questions) | MVP |
| Offerings | Type, title, duration (15, 30, 45, 60, 90 minutes), price or free, language, up to 5 pre-session questions, question-response SLA (24, 48, or 72 hours); pause or archive; price changes only affect new bookings | MVP |
| Vacation mode | Pause new bookings until a date; existing bookings remain | MVP |
| Profile completion | Checklist of remaining tasks (bio, at least one offering, availability, Sheba for paid offerings) before activation | MVP |
| Profile slug | `slug` changes at most once every 90 days; old address redirects for 90 days | MVP |

#### Availability and calendar

| Feature | Behavior and rules | Phase |
|---|---|---|
| Weekly rule | Ranges in the mentor's timezone for each day of the week, mapped to offerings; week starts Saturday; 15-minute step | MVP |
| Exceptions and holidays | Off day or extra time; Iranian official holidays with a single toggle (yearly `HolidayCalendar` in Tajrobe) | MVP |
| Constraints | Buffer between sessions, minimum notice, daily cap, and booking horizon (see Settings) | MVP |
| Viewer display | Each slot in the viewer's and mentor's time, with Jalali and Gregorian dates; mentor's country DST from tzdb | MVP |
| ICS feed | Signed read-only feed with token rotation | MVP |
| Calendar busy times | With the mentor's consent, busy times are subtracted via `integrations` (Google Calendar, free/busy only, no event titles); 10-minute cache | Post-MVP |
| Vaght sync | Advanced calendar from Vaght (optional) | Post-MVP |

#### Booking and payment

| Feature | Behavior and rules | Phase |
|---|---|---|
| Hold | 10 minutes after slot selection (15 minutes from the confirmation moment for booking from MCP); one active hold per mentee; countdown on the page | MVP |
| Pre-session form | Goal and answers to the mentor's questions; résumé or file attachments (PDF, up to 3 files and 10 MB) with explicit consent for that mentor, up to 7 days after the session; editable up to 2 hours before the start | MVP |
| Payment | Checkout in `billing` with the snapshotted price; applied Tajrobe goodwill credit before payment; failed payment → new link within the hold window | MVP |
| Free | Immediate confirmation; at most 2 upcoming free sessions per mentee and 1 with each mentor, so booking does not hold a slot elsewhere unintentionally | MVP |
| Receipt | Invoice and receipt from `billing`; amount shown in Toman | MVP |
| Booking from an agent | `book_session` always with user approval; paid → only the payment link (`critical`) | MVP |
| Rebook | "Again with the same mentor" with the same offering | MVP |
| FX payment · Multi-session bundle · Gift credit | Via the international gateway of `billing` for mentees outside Iran · Monthly mentoring | Post-MVP |

#### Cancel, reschedule, no-show, and dispute

| Feature | Behavior and rules | Phase |
|---|---|---|
| Policy | The Scenario 3 table, versioned and snapshotted on the booking; shown before payment | MVP |
| Mentee reschedule | Once free up to 24h before; the new slot is held before the old one is released | MVP |
| Mentor reschedule proposal | 3 slots; mentee response within 48h or 2h before the original time; rejection of all 3 or no response → full refund | MVP |
| No-show | "I am here and the other side did not show" after 15 minutes with an attendance witness; simultaneous reports from both sides → `ops` queue | MVP |
| Connection problem | Each side once per booking; free reschedule | MVP |
| Dispute | Up to 24h after the end; pauses fund release; decision within 72h (`release`, `partial_refund`, `full_refund`) | MVP |
| Refund destination | Resana wallet (instant) or original payment method; default from settings | MVP |
| Goodwill credit | 10% of the amount on mentor cancel or no-show; internal Tajrobe credit, 6-month expiry, only for the next booking | MVP |

#### Session

| Feature | Behavior and rules | Phase |
|---|---|---|
| Session page | Time in both timezones, join link, pre-session form, attachments (mentor only), messages, no-show and connection-problem buttons, ICS | MVP |
| Link | Mentor's fixed room link or per-session link with an allowed domain (`meet.google.com`, Skyroom domain); if no link 2 hours before, alert the mentor | MVP |
| Auto Meet creation | From the mentor's own Google Calendar via `integrations`, with their consent | Post-MVP |
| Recording | Only with both parties' consent before the start; uploaded by the mentor; 30 days; deletion on either side's request | MVP |
| Notes and action items | Mentor's raw note → optional AI draft → edit and publish; up to 8 action items with due dates; mentee ticks them off and sets reminders | MVP |
| Slow network | Suggest audio-only join on the platform; session page under 150 KB; join info also in the reminder SMS | MVP |
| Lightweight internal room | Self-hosted WebRTC; recording and transcript only with both parties' consent | Post-MVP |

#### Short questions and office hours

| Feature | Behavior and rules | Phase |
|---|---|---|
| Ask question | Text up to 1,500 characters or voice up to 3 minutes, optional attachment; at most 3 open questions per mentee; voice transcribed for the mentor via `/audio/transcriptions` | MVP |
| Answer | Text up to 3,000 characters or voice up to 5 minutes; one short follow-up (500 characters) within 7 days | MVP |
| SLA and cancellation | Reminder to the mentor 12 hours before the deadline; no answer or decline → automatic full refund; mentee cancels before the mentor opens the question | MVP |
| Create office hours | Topic, time, duration, and capacity (20; Pro 50), seat price; mentor cancellation → refund everyone | MVP |
| Seat and question queue | Booking with hold and payment, cancellation per the same policy; seat-holder questions with voting; mentor marks "answered" | MVP |
| Waitlist | Offer a freed seat with a 2-hour acceptance window | Post-MVP |

#### Review, credibility, and safety

| Feature | Behavior and rules | Phase |
|---|---|---|
| Review submission | Only for a delivered service, one per booking, seat, or question; within 7 days; editable for 48h; one public mentor reply | MVP |
| Metrics and badges | Completed sessions, Bayesian rating, median response time, 90-day cancel rate (if above a threshold); badges "Work email verified", "Tik verified", "50 sessions" | MVP |
| Review deletion | Only for rule violations by an `ops` decision, not on mentor request | MVP |
| Booking message | Only after booking and only about that session; deterministic masking of contact and payment info; up to 50 messages; closes 7 days after the session | MVP |
| Report and block | From profile, message, session, and review; immediate block; severe abuse → temporary suspension pending a 24-hour human review | MVP |
| Warning and suspension | Warning → 7-day suspension → removal; warning expires after 180 days; 3 mentor cancels or no-shows in 90 days → pause new bookings and `ops` review | MVP |

#### Mentor earnings and payouts

| Feature | Behavior and rules | Phase |
|---|---|---|
| Payout account | Sheba registered in `billing` with account-holder name match (step-up); Tajrobe keeps only the Payee ID and last 4 digits | MVP |
| Dashboard | Upcoming, held, released, and paid; per-booking line with commission | MVP |
| Weekly payout | Saturdays for released balances above 500,000 IRR, batched from `billing`; failure (e.g. name mismatch) → notification with a reason and retry after fixing | MVP |
| Earnings statement | Monthly PDF with Jalali date | MVP |
| Tajrobe Pro | 12% commission, more capacity and offerings, advanced stats | MVP |

#### Trust & Safety console

| Feature | Behavior and rules | Phase |
|---|---|---|
| Applications and paid offerings | Review with a checklist and a reasoned decision | MVP |
| Reports queue | Ordered by `report_triage` and deterministic keywords; no automatic action | MVP |
| Disputes and manual refunds | Decision with attendance witness and messages; manual refunds above 5,000,000 IRR require a second-person approval | MVP |
| Payouts | Hold or release a mentor's payout; daily reconciliation report | MVP |
| Policies and holidays | A new cancel-policy version applies only to new bookings; entering next year's official holidays | MVP |

#### Accessibility, mobile, and my data

| Feature | Behavior and rules | Phase |
|---|---|---|
| Persian and RTL | `@resana/ui`; Persian digits displayed, both accepted in input; Y/K and ZWNJ normalization in search | MVP |
| Accessibility | WCAG 2.1 AA; keyboard- and screen-reader-accessible time picker; states carried by text, not only color | MVP |
| Slow network | Lazy, small images; no autoplay video; in-country CDN; PWA caching "My sessions" for seeing time and link without a stable connection | MVP |
| My data | JSON export with notes and answers (24-hour link); Tajrobe data deletion with step-up; published reviews stay anonymous and financial records pseudonymized | MVP |

#### Settings

| Setting | Default | Options and rule |
|---|---|---|
| Language · Timezone | Persian · from browser (default `Asia/Tehran`) | `fa`/`en` · any IANA timezone |
| Date display | Jalali with small Gregorian | Jalali only or Gregorian only |
| Channels | In-app always; SMS and email for booking and reminders; push if PWA is installed | Bale and Telegram after connecting in `comms`; turning off any channel except in-app |
| Reminders · Quiet hours | 24h and 1h before · 22:00–08:00 local | +10-minute push · 1-hour reminder exempt from quiet hours |
| Refund destination | Resana wallet | Original payment method |
| Résumé attachment · Recording consent | Asked every time | Never defaulted to "yes" |
| Mentor: buffer · minimum notice · daily cap · booking horizon | 15 min · 12h · 4 sessions · 30 days | 0–60 min · 2–72h · 1–10 · 7–90 days |
| Mentor: Iranian official holidays | On for Tehran timezone, off for the rest | Togglable |
| Mentor: meeting platform · question-response SLA | Google Meet · 72h | Skyroom or any link with an allowed domain · 24h or 48h |
| Mentor: company display · search-engine visibility | `industry_only` · on | `named` or `hidden` · off |
| Mentor: vacation mode | Off | Until a date |

#### Notifications

All from `comms` with fa/en templates and in the recipient's timezone (Jalali and local time); booking and question text never goes in SMS or push; the payment link is only for the payer.

| Trigger | Recipient | Channel | Content |
|---|---|---|---|
| Booking confirmed | Mentee · Mentor | In-app, email, SMS | Session type, time, session-page link and ICS |
| Hold expiring · Payment failed | Mentee | In-app | Pay button or a new link within the hold window |
| Reminder 24h/1h · 10 min (optional) | Both · Mentee | SMS, Bale or Telegram, push, email · Push | Time and "Join session" |
| 2 hours left and no link registered | Mentor | In-app, SMS | "Enter the room link" |
| Mentee cancel · Mentor cancel or no-show | Mentor · Mentee | In-app, email, SMS | Mentor's share per policy · Full refund and goodwill credit |
| Reschedule proposal · Reschedule done | Mentee · Both | In-app, SMS | 3 slots and response window · New time and new ICS |
| No-show or connection-problem report · Auto "completed" | Other side and `ops` · Both | In-app | Status, next step, and 24-hour dispute window |
| Review request · Review published | Mentee · Mentor | In-app, email · In-app | 2 hours after the end and a reminder on day 5 · Rating and reply button |
| Note published · Action-item due | Mentee | In-app, email · Selected channel | Note link · Item text |
| New question · 12 hours to deadline | Mentor | In-app, email, SMS | Type and response deadline |
| Answer arrived · Question expired and refunded | Mentee | In-app, push, email | Answer link · Amount and refund destination |
| Office hours: seat, reminder, cancellation · New office hours from a bookmarked mentor | Seat holder · Mentee | In-app, SMS, push | Time and link · Topic and time |
| Payout sent, failed, or name mismatch | Mentor | In-app, email | Amount, period, and reason |
| Mentor application decision · Warning or suspension | Applicant · User | Email, in-app | Outcome with reason and appeal path |
| Data export ready | User | Email | 24-hour link |

#### Pages and routes

**`tajrobe-web` — Mentee**

| Route | Purpose |
|---|---|
| `/` | Home: search, categories, upcoming office hours |
| `/mentors` · `/mentors/role/[role]` · `/mentors/skill/[skill]` | Faceted search · category pages (SEO) |
| `/m/[slug]` | Public mentor profile with offerings and reviews |
| `/match` | "Help me choose" |
| `/book/[offering_id]` | Slot selection, pre-session form, payment |
| `/sessions` · `/sessions/[id]` · `/sessions/[id]/notes` | My sessions · session page · notes and action items |
| `/questions` · `/questions/[id]` | Questions and answers |
| `/office-hours` · `/office-hours/[id]` | List and group-session page with question queue |
| `/action-items` · `/favorites` | Action items · favorites |
| `/settings` · `/settings/notifications` · `/settings/privacy` | Settings, notifications, credit, export and deletion |

**Mentor panel and ops console**

| Route | Purpose |
|---|---|
| `/mentor/apply` · `/mentor` | Application · today's dashboard |
| `/mentor/profile` · `/mentor/offerings` · `/mentor/availability` | Profile, offerings, slots, calendar, and vacation mode |
| `/mentor/sessions` · `/mentor/questions` · `/mentor/office-hours` | Sessions, questions, and group sessions |
| `/mentor/earnings` · `/mentor/payouts` · `/mentor/reviews` · `/mentor/settings` | Earnings, payouts and statements, reviews, settings |
| `/ops/applications` · `/ops/reports` · `/ops/disputes` | Applications, reports, disputes |
| `/ops/payouts` · `/ops/policies` · `/ops/holidays` | Payouts and reconciliation, cancel policy, holidays |

**Messengers:** Tajrobe has no bot of its own; reminders and notifications go through Bale and Telegram channels of `comms`, and their buttons ("Join session", "Reschedule", "Answer question") are deep links to the web app.

#### Quotas and limits

| Limit | Mentee | Free mentor | Mentor "Tajrobe Pro" |
|---|---|---|---|
| Active holds | 1 | — | — |
| Upcoming free sessions | 2 (1 per mentor) | — | — |
| Upcoming paid sessions · Open questions · Upcoming seats | 5 · 3 · 3 | — | — |
| Attachments per booking | 3 files, 10 MB | — | — |
| Messages per booking | 50 | 50 | 50 |
| Active offerings | — | 5 | 15 |
| Office hours per month · Capacity | — | 4 · 20 | 12 · 50 |
| Session · Question · Seat price | — | 100k–5M · 100k–400k · 0–150k IRR | Same |
| Commission | — | 18% | 12% |
| Minimum payout | — | 500,000 IRR | 500,000 IRR |
| Favorites | 200 | — | — |

---

## 4. Independent Product Architecture

```mermaid
flowchart LR
  MTE["Mentee<br/>web · mobile PWA"]
  MTR["Mentor<br/>mentor panel"]
  OPS["Trust and safety ops"]
  MEET["Meeting platforms<br/>Google Meet · Skyroom"]
  subgraph TJ["namespace: tajrobe"]
    WEB["tajrobe-web<br/>Next.js 16 · search · booking · sessions · mentor panel"]
    API["tajrobe-api<br/>Python 3.14 · FastAPI · REST /v1 · MCP host"]
    SCH["tajrobe-scheduling<br/>module in tajrobe-api<br/>availability · holds · reminders"]
    PAY["tajrobe-payouts<br/>module in tajrobe-api<br/>ledger · hold · release · refund · payout"]
    MATCH["tajrobe-match<br/>module in tajrobe-api<br/>mentor suggestions"]
    SES["tajrobe-sessions<br/>Python 3.14 worker<br/>links · attendance · notes · recordings"]
    PG[("PostgreSQL 18<br/>tajrobe_api · tajrobe_payouts schemas")]; OS[("OpenSearch<br/>mentor index")]; VK[("Valkey<br/>slot holds · timers")]
    S3[("S3<br/>recordings · voice · attachments")]; KF{{"Kafka · outbox"}}
  end
  subgraph CORE["Resana Core: resana-backend"]
    ID["identity · OIDC"]; BI["billing<br/>checkout · refund · payout to Sheba"]; CM["comms<br/>SMS · Bale · Telegram · email"]
    AI["ai · ASR · LLM"]; SK["skills"]; MA["matching"]; FI["files"]; CO["consent"]; AU["audit"]
    IN["integrations<br/>free/busy · Meet links"]; GW["products · MCP gateway"]
  end
  OPT["Optional: Vaght · Vitrin · Masir · Sohbat · Shafaf · Jooya · Tik"]
  MTE & MTR & OPS --> WEB
  MTE & MTR -.->|"join link"| MEET
  WEB --> API
  API --- SCH & PAY
  API --> PG & OS
  SCH --> VK & CM
  PAY -->|"checkout · refund · payout"| BI
  API -->|"in-process: suggest"| MATCH
  SCH -.->|"busy times, after MVP"| IN
  MATCH --> SK & MA
  API --> ID & FI & CO & AU & KF
  KF -->|"tajrobe.session.booked"| SES
  SES -->|"internal gRPC: session state"| API
  SES --> S3 & AI & CM
  SES -.->|"Meet link, after MVP"| IN
  GW --> API
  GW -.-> OPT
  KF -.->|"tajrobe.* events"| OPT
```

| Service | Type | Language | Start | Responsibility | Data |
|---|---|---|---|---|---|
| `tajrobe-web` | web | TS | deploy | Mentor search, mentor profile, booking, sessions, Q&A, mentor panel | — |
| `tajrobe-api` | api | Python 3.14 · FastAPI | deploy | Mentors and specializations, offerings (session type, duration, price), bookings, sessions, questions, reviews, abuse reports; MCP host | PostgreSQL 18, OpenSearch |
| `tajrobe-scheduling` | worker | Python 3.14 | module ← `tajrobe-api` | Mentor availability, booking with timezone and Jalali calendar, reminders, cancel and reschedule | Valkey |
| `tajrobe-sessions` | worker | Python 3.14 | deploy | Session lifecycle: link (Google Meet, Skyroom, or the lightweight internal room), attendance, notes and action items (with `ai`, optional); recording only with both parties' consent | S3 |
| `tajrobe-match` | worker | Python 3.14 | module ← `tajrobe-api` | Mentor suggestion based on the mentee's goal and the mentor's experience (`skills`, `matching`) | — |
| `tajrobe-payouts` | worker | Python 3.14 | module ← `tajrobe-api` | Price, commission, funds held until the session ends, refunds, payouts to the mentor's Sheba via `billing` | PostgreSQL 18 |

**Internal contract.** PostgreSQL 18 with two schemas: `tajrobe_api` (mentors, offerings, availability, bookings, sessions, questions, reviews, reports) and `tajrobe_payouts` (ledger, payouts, financial disputes). OpenSearch is a read model for search only. Valkey holds slot holds and timers. S3 is owned only by `tajrobe-sessions`, which changes session state via internal gRPC to `tajrobe-api` and owns no Postgres rows. Every financial change goes only through `tajrobe-payouts` and is idempotent.

### `tajrobe-web`

- Next.js 16 with `@resana/ui`, RTL and mobile-first; the public mentor profile and listings are SEO-oriented; local time for viewer and mentor shown together, Jalali and Gregorian dates. Routes: `/` · `/mentors` · `/m/[slug]` · `/book/[offering_id]` · `/sessions` · `/sessions/[id]` · `/questions` · `/office-hours/[id]` · `/mentor/*` (profile, offerings, slots, questions, earnings) · `/ops/*` (trust & safety, internal role with MFA). Full route list in §3 "Pages and routes".
- Time picker: availability from `GET /v1/mentors/{id}/availability` in the viewer's timezone, 60-second client cache and refresh before hold; hold countdown and redirect to `billing` checkout.
- PWA caching "My sessions" and the session page for seeing time and link on an unstable network; Web Push from `comms`; in-browser voice-question recording (Opus, max 3 minutes) with resumable upload to `files`.

### `tajrobe-api`

- REST under `/v1` and MCP host; owns mentors and specializations, offerings, bookings, sessions, questions, reviews, and abuse reports; Outbox for events; stateless with HPA.
- Search: an OpenSearch index fed from the Outbox (role, company, skills normalized with `skills`, language, price, nearest free slot, Bayesian rating); Persian and Finglish normalization; default rank = fit × credibility × availability, **no paid placement**; 10% new-mentor exposure.
- Booking messages (only after booking and only about that session): deterministic masking of card numbers, Sheba, mobile, messenger IDs, and payment links, with a warning; repetition → automatic Trust-team report.
- **Event consumption:** `core.invoice.paid`, `core.consent.revoked`, `core.dsr.requested`, `core.user.deleted`, `core.entitlement.changed`, `core.taxonomy.released`, `core.connection.revoked`, and optionally `vaght.booking.*` and `tik.credential.revoked`; all idempotent with `processed_events(event_id)`.
- **Concurrency and idempotency:** `Idempotency-Key` on every create and financial path; `ETag`/`If-Match` on profile, offering, availability, settings, pre-session form, and notes; booking state transitions under a row lock and a state machine (see §5).
- **Credibility and index:** `MentorStats` updated on every `tajrobe.session.completed`, `tajrobe.review.published`, and `tajrobe.session.cancelled`, rebuilt nightly; OpenSearch index fed from the Outbox with a versioned alias and nightly reconciliation with Postgres.
- **Quotas:** mentee and mentor caps (§3) are checked before hold; the commission rate is snapshotted from the "Tajrobe Pro" entitlement at the moment of booking.

### `tajrobe-scheduling` (module inside `tajrobe-api`)

- Availability = weekly rule in the mentor's timezone + exceptions + (optional) Iranian official holidays − bookings − buffers, with minimum notice, daily cap, and booking horizon; all times in UTC with up-to-date tzdb.
- `SlotHold` with `SET NX PX` on Valkey (10 minutes) + a Postgres exclusion constraint on `(mentor_id, tstzrange(starts_at, ends_at))` for active bookings; overlapping bookings are impossible.
- Reminders 24h and 1h before via `comms` (SMS, Bale, Telegram, email) with the recipient's local quiet hours; cancel and reschedule per the versioned `CancellationPolicy` snapshotted on the booking; a signed ICS feed for the mentor's calendar; two-way calendar sync only through Vaght (optional).
- **Cache and freshness:** availability per mentor in Valkey (60 seconds), invalidated on every booking, cancellation, or rule change; a yearly `HolidayCalendar` table populated by `ops`.
- **Busy times (post-MVP):** for a mentor who has connected Google Calendar with consent, free/busy is read via `POST /platform/v1/connectors/google_calendar/freebusy` every 10 minutes and subtracted; event titles or attendees are never read; `core.connection.revoked` → immediate stop.
- **Timers:** reminders in a Valkey sorted set with a Postgres `reminder_jobs` backup and a one-minute sweeper, so a restart loses nothing; mentor reschedule proposal (`RescheduleProposal`, 3 slots, all three held in parallel until the mentee responds).

### `tajrobe-sessions`

- Consumes `tajrobe.session.booked`: creates the session page and link — in the MVP the mentor's fixed room link (Google Meet or Skyroom) or a per-session link they enter, validated against an allowed domain; auto-creation post-MVP.
- Attendance witness: each side's "join" click time, the "I am here and the other side did not show" button after 15 minutes, and session-page messages; auto "completed" 2 hours after the end if there is no report.
- Recording: only with `RecordingConsent` from both sides before the start (recorded in `consent`); the recording file (uploaded by the mentor from their platform, or the internal room post-MVP) is encrypted in S3, retained 30 days, deleted on either side's request; revoking consent → deletion. Notes and action items: `ai` draft only from the mentor's own note (or the recording transcript with both parties' consent); no draft reaches the mentee without the mentor editing and publishing it; voice question: transcribed via `/audio/transcriptions`; the audio file is retained 30 days after the answer.
- **Booking change:** reschedule and cancel arrive on the internal topic `tajrobe-int.session.changed`; session page, ICS, and (if auto-created) the mentor's calendar event are updated or removed.
- **Auto link (post-MVP):** for a mentor who has connected Google Calendar, the event with Meet is created in their own calendar via `POST /platform/v1/connectors/google_calendar/create_event`; failure → fall back to the mentor's fixed link and alert; T−2h check for link presence.
- **Recording and audio:** files via `POST /platform/v1/files` with encryption; ASR retries up to 6 hours (a question without transcript still reaches the mentor); scheduled deletion with `DELETE /platform/v1/files/{id}`.

### `tajrobe-match`

- Input: mentee's goal (target role, skills, need type, language, budget, timezone); output: K mentors with a reason ("6 years Go backend; 12 system-design mock interviews; free this week"); normalization via `skills`; experience-fit scoring via `POST /platform/v1/match/score`; hard filters (language, budget, availability within 14 days); diversity (at most 2 mentors from one company); exploration slot for new mentors; no sensitive features and no persistent data.
- Deployment: a Python package inside `tajrobe-api` (per the README, `module ← tajrobe-api`), no separate Deployment, no persistent data. Pipeline: candidates from OpenSearch with hard filters (max 50) → batch scoring with `POST /platform/v1/match/score` → diversity and exploration slot → reason from structured features (optional rewrite with `prompts/tajrobe/match_explain`); 10-minute cache keyed by goal hash; p95 < 800 ms.

### `tajrobe-payouts` (module inside `tajrobe-api`)

- A double-entry ledger for every booking, seat, and question: `charge` ← `hold` ← `release` (mentor share + commission) or `refund` (full or partial) ← `payout`; every entry has an idempotency key and a `billing` reference.
- Payment via `POST /platform/v1/checkout-sessions` (`metadata{booking_id}`) and confirmation via `core.invoice.paid` (idempotent by `invoice_id`); refund to the Resana wallet (instant) or the original payment method, at the mentee's choice.
- Weekly payout (Saturday) for released balances above 500,000 IRR to the mentor's `Payee` in `billing` — via the marketplace payout of `billing` (Payee with Sheba and account-holder name match, batch payout with `POST /platform/v1/payouts`); until it is ready in wave 5 and the payment path is legally approved (§13), paid offerings stay behind a feature flag and Tajrobe operates on free services. Daily ledger reconciliation with `billing`; any mismatch → hold that mentor's payout and alert. Commission invoice from `billing`, monthly earnings statement for the mentor.
- **Refund:** per the snapshotted policy, full or partial, to the Resana wallet (instant) or the original method via `POST /platform/v1/refunds`; the ledger `refund` entry is written before the call and reconciled after `billing` confirms; 10% goodwill credit in `MenteeCredit`, applied before the next checkout (cost borne by the platform).
- **Payout account:** `PUT /v1/mentor/payout-account` with step-up → `POST /platform/v1/payees` (Sheba with account-holder name match); until `name_match = matched`, no payout is created.
- **Payout status:** polled hourly from `GET /platform/v1/payouts/{id}` until `core.payout.*` events are defined in Core (§13); `failed` → return the balance to "released" and notify the mentor.

### Background and scheduled jobs

All schedules in `Asia/Tehran`; recurring jobs use a distributed lock; session timers live in Valkey with a Postgres backup.

| Job | Service | Trigger/Schedule | What it does |
|---|---|---|---|
| Hold expiry | `tajrobe-scheduling` | Valkey TTL + one-minute sweep | Expired hold → slot freed, checkout invalidated, `cancelled` |
| Payment confirmation | `tajrobe-api` · `tajrobe-payouts` | Consume `core.invoice.paid` | Booking, seat, or question → confirmed and `charge`/`hold` entries; if the hold expired and the slot was taken, automatic full refund |
| Reminders | `tajrobe-scheduling` | T−24h, T−1h, (optional) T−10min | Send via `comms` with the recipient's quiet hours |
| Link preparation | `tajrobe-sessions` | Consume `tajrobe.session.booked` + T−2h | Session page and link; no link → alert the mentor |
| Session close | `tajrobe-sessions` | End + 2 hours | No report → `completed` with `completion = auto`; no-show or dispute report → `ops` queue |
| Fund release | `tajrobe-payouts` | End + 24 hours | No dispute → `release` and `commission` entries |
| Weekly payout | `tajrobe-payouts` | Saturday 10:00 | Batch `POST /platform/v1/payouts` for mentors with a `matched` Payee and balance above the minimum |
| Payout status | `tajrobe-payouts` | Hourly | `GET /platform/v1/payouts/{id}` and update `Payout` |
| Ledger reconciliation | `tajrobe-payouts` | Daily 03:00 | Reconcile with `billing`; mismatch → hold that mentor's payout and alert |
| Question deadline | `tajrobe-api` | Every 15 minutes | Reminder 12h before the deadline; at the deadline `expired_refunded` and refund |
| Review request | `tajrobe-api` | End + 2 hours, day 5, day 7 | Request, reminder, close the review window |
| Metrics and index | `tajrobe-api` | Per event + nightly 04:00 | `MentorStats`, Bayesian rating, OpenSearch reconciliation with Postgres |
| Busy times | `tajrobe-scheduling` | Every 10 minutes (post-MVP) | Free/busy for connected mentors from `integrations` |
| Trust monitoring | `tajrobe-api` | Daily | 3 mentor cancels or no-shows in 90 days → pause new bookings and `ops` queue; expire 180-day warnings |
| Attachment access | `tajrobe-api` | Hourly | Revoke attachment grants 7 days after the session |
| File retention | `tajrobe-sessions` | Daily | Delete 30-day recordings, question audio 30 days after the answer, attachments 30 days after the session |
| Re-verification | `tajrobe-api` | Daily | Expire work-email verification after 12 months and request re-verification; check Tik credential status |
| Goodwill credit expiry | `tajrobe-payouts` | Daily | Expired `MenteeCredit` → void and notify 7 days before |
| DSR | `tajrobe-api` | Consume `core.dsr.requested` | Export or delete within 72 hours and report via `POST /platform/v1/dsr/{id}/result` |

---

## 5. Data Model

| Entity | Description | Key fields |
|---|---|---|
| `Mentor` | Mentor | `id`, `user_id`, `slug`, `headline`, `bio`, `current_role_id` (`skills`), `company_display` (`named`/`industry_only`/`hidden`), `company_name?`, `years_experience`, `skill_ids[]`, `languages[]`, `timezone`, `country`, `verification_level` (`basic`/`work_email`/`tik`), `status` (`applied`/`active`/`paused`/`suspended`), `payout_ready` |
| `MentorVerification` | A verified claim | `mentor_id`, `method` (`work_email_otp`/`tik_presentation`/`manual_review`), `claim`, `result`, `verified_at`, `expires_at`, `evidence_ref` |
| `Offering` | Mentor offering | `id`, `mentor_id`, `type` (`resume_review`/`mock_interview`/`career_advice`/`salary_negotiation`/`office_hours`/`question_text`/`question_voice`), `title`, `duration_min`, `price{amount,currency}`, `is_free`, `language`, `capacity?`, `intake_questions[]`, `answer_sla_hours?`, `policy_id`, `status` |
| `AvailabilityRule` · `AvailabilityException` | Availability | `mentor_id`, `weekday`, `start_local`, `end_local`, `timezone`, `offering_ids[]` · `date`, `kind` (`off`/`extra`), `start`, `end` |
| `MentorSettings` | Booking settings | `buffer_min`, `min_notice_hours`, `max_per_day`, `horizon_days`, `iran_holidays`, `meeting_platform` (`google_meet`/`skyroom`/`custom`), `room_url_enc` |
| `Booking` | 1:1 booking | `id`, `offering_id`, `mentor_id`, `mentee_id`, `starts_at`, `ends_at`, `mentee_tz`, `status` (`held`/`awaiting_payment`/`confirmed`/`completed`/`cancelled`/`no_show_mentee`/`no_show_mentor`/`disputed`/`closed`), `price_snapshot`, `policy_snapshot`, `checkout_id`, `intake_enc`, `shared_file_ids[]`, `source` (`web`/`mcp`/`jooya`/`masir`) |
| `Session` | Session | `booking_id`, `platform` (`google_meet`/`skyroom`/`custom`/`internal`), `meeting_url_enc`, `joined_at{mentor,mentee}`, `completed_at`, `completion` (`both_confirmed`/`auto`/`ops`), `recording_consent{mentor,mentee}`, `recording_key?` |
| `SessionNote` · `ActionItem` | Notes and action items | `session_id`, `body_enc`, `ai_draft_used`, `published_at` · `session_id`, `text`, `due_date?`, `status` (`open`/`done`), `reminder_at?` |
| `BookingMessage` | Booking message | `booking_id`, `sender_id`, `body_enc`, `masked_spans[]`, `created_at` |
| `Question` · `Answer` | Short question | `offering_id`, `mentor_id`, `asker_id`, `kind` (`text`/`voice`), `body_enc`, `audio_file_id?`, `transcript_enc?`, `status` (`awaiting_payment`/`open`/`answered`/`declined`/`expired_refunded`/`cancelled`), `due_at` · `question_id`, `kind`, `body_enc`, `audio_file_id?`, `answered_at`, `followup_used` |
| `OfficeHours` · `Seat` | Group session | `mentor_id`, `topic`, `starts_at`, `duration_min`, `capacity`, `seat_price`, `status` · `office_hours_id`, `mentee_id`, `question_preview`, `status` |
| `Review` | Verified review | `ref` (`booking`/`seat`/`question`), `ref_id`, `author_id`, `rating` (1–5), `text`, `tags[]`, `status` (`pending`/`published`/`hidden`), `mentor_reply`, `published_at` |
| `MentorStats` | Credibility metric (read model) | `mentor_id`, `sessions_completed`, `rating_bayes`, `answer_time_p50`, `cancel_rate_90d`, `no_show_rate_90d`, `repeat_mentee_rate` |
| `Report` · `Block` | Abuse report · block | `reporter_id`, `target` (`user`/`message`/`session`/`review`), `reason` (`off_platform_payment`/`harassment`/`no_show`/`misrepresentation`/`spam`/`other`), `evidence_refs[]`, `status`, `resolution` · `blocker_id`, `blocked_id`, `created_at` |
| `CancellationPolicy` | Versioned policy | `id`, `version`, `rules[]{hours_before,refund_pct,mentor_share_pct}`, `no_show_grace_min`, `tech_issue_reschedules` |
| `LedgerEntry` | Ledger (`tajrobe_payouts`) | `id`, `ref` (`booking`/`seat`/`question`), `ref_id`, `kind` (`charge`/`hold`/`release`/`commission`/`refund`/`payout`/`adjustment`), `amount`, `currency`, `party` (`mentee`/`mentor`/`platform`), `billing_ref`, `idempotency_key`, `created_at` |
| `PayoutAccount` · `Payout` | Mentor account and payout | `mentor_id`, `billing_payee_id`, `sheba_last4`, `name_match` (`matched`/`mismatch`/`pending`) · `mentor_id`, `period`, `amount`, `entry_ids[]`, `status` (`scheduled`/`sent`/`settled`/`failed`), `billing_payout_id` |
| `Dispute` | Dispute | `ref_id`, `opened_by`, `reason`, `evidence_refs[]`, `status`, `decision` (`release`/`partial_refund`/`full_refund`), `decided_by`, `sla_due_at` |
| `MenteeGoal` | Goal for suggestions | `user_id`, `target_role_id`, `skill_ids[]`, `need_type`, `language`, `budget_max`, `timezone` |
| `FavoriteMentor` | Favorite | `user_id`, `mentor_id`, `created_at` |
| `RescheduleProposal` | Mentor reschedule proposal | `booking_id`, `proposed_by`, `slots[]` (3), `status` (`open`/`accepted`/`declined`/`expired`), `expires_at` |
| `MenteeCredit` | Internal goodwill credit | `user_id`, `amount`, `reason` (`mentor_cancel`/`mentor_no_show`/`goodwill`), `source_ref`, `expires_at`, `used_ref?` |
| `Strike` | Warning and suspension | `user_id`, `role` (`mentor`/`mentee`), `report_id`, `level` (`warning`/`suspension_7d`/`removal`), `reason`, `expires_at` |
| `Recording` | Session recording file | `session_id`, `file_id`, `uploaded_by`, `expires_at`, `deleted_at?` |
| `OfficeHoursQuestion` | Group-session question queue | `office_hours_id`, `seat_id`, `text_enc`, `votes`, `status` (`queued`/`answered`/`skipped`) |
| `HolidayCalendar` | Iranian official holidays | `date`, `jalali_date`, `title`, `kind` (`official`/`sudden`), `source`, `year` |
| `CalendarConnection` | Mentor calendar connection (post-MVP) | `mentor_id`, `core_connection_id`, `provider` (`google`), `busy_sync`, `meet_autocreate`, `last_sync_at`, `status` |
| `UserSettings` | Mentee and mentor settings | `user_id`, `locale`, `timezone`, `calendar_display`, `channels{}`, `quiet_hours`, `reminder_offsets[]`, `refund_destination` (`wallet`/`original`) |
| `PolicyAcceptance` · `ExportJob` | Code-of-conduct acceptance · data export | `user_id`, `role`, `policy` (`code_of_conduct`/`mentor_terms`), `version`, `accepted_at` · `user_id`, `status` (`queued`/`ready`/`expired`), `file_id`, `expires_at` |

### State machine

**`Booking`** — 1:1 booking (an office-hours seat follows the same cycle without reschedule):

```mermaid
stateDiagram-v2
  [*] --> held: slot selected
  held --> confirmed: free offering
  held --> awaiting_payment: checkout created
  held --> cancelled: hold expired
  awaiting_payment --> confirmed: core.invoice.paid
  awaiting_payment --> cancelled: payment failed or hold expired
  confirmed --> confirmed: rescheduled
  confirmed --> cancelled: cancelled by mentee or mentor
  confirmed --> no_show_mentee: mentor reports with evidence
  confirmed --> no_show_mentor: mentee reports with evidence
  confirmed --> completed: both confirm or auto after 2h
  completed --> disputed: dispute within 24h
  no_show_mentee --> disputed: dispute within 24h
  no_show_mentor --> disputed: dispute within 24h
  disputed --> closed: ops decision
  completed --> closed: funds released after 24h
  no_show_mentee --> closed: funds released after 24h
  no_show_mentor --> closed: full refund and credit
  cancelled --> closed: refund settled
  closed --> [*]
```

**`Question`** — short question:

```mermaid
stateDiagram-v2
  [*] --> awaiting_payment: paid offering
  [*] --> open: free offering
  awaiting_payment --> open: core.invoice.paid
  awaiting_payment --> cancelled: not paid within 24h
  open --> cancelled: mentee cancels before mentor opens it
  open --> answered: mentor answers
  open --> declined: mentor declines, full refund
  open --> expired_refunded: deadline passed, full refund
  answered --> answered: one follow-up
  answered --> [*]
  declined --> [*]
  expired_refunded --> [*]
  cancelled --> [*]
```

**`Payout`** — mentor weekly payout:

```mermaid
stateDiagram-v2
  [*] --> scheduled: weekly batch built from released entries
  scheduled --> sent: batch accepted by billing
  sent --> settled: bank confirms
  sent --> failed: rejected, for example name mismatch
  failed --> scheduled: mentor fixes account, next batch
  settled --> [*]
```

### Data retention and deletion

| Entity | Retention | On DSR/account deletion |
|---|---|---|
| `Mentor`, `Offering`, `AvailabilityRule`, `MentorSettings` | While active | Profile deleted and removed from the index; upcoming bookings cancelled with a full refund |
| `Booking`, `Session` (metadata) | 5 years for support and audit (hypothesis — see §13) | Pseudonymize user IDs; pre-session form and attachments deleted |
| Pre-session form and attachments | Mentor access up to 7 days after the session; file 30 days | Immediate deletion |
| `BookingMessage` | 12 months after the booking closes | Deleted; reported messages until the report file is closed |
| `Recording` | 30 days | Immediate deletion at either side's request |
| `SessionNote`, `ActionItem` | Until mentee deletion | Deleted for the mentee; if the mentor deletes their account, notes remain for the mentee with author "former mentor" |
| `Question`, `Answer`, and audio | Text until user deletion; audio 30 days after the answer | Question deleted; the mentor's answer remains visible only to the asker unless they delete it |
| `Review` | Until deletion | Author deletion → the review stays anonymous in stats |
| `LedgerEntry`, `Payout`, `Dispute` | Per financial-record retention rules (duration — see §13) | Pseudonymized; amounts and `billing` references remain |
| `PayoutAccount` · `MentorVerification` | Until the last payout · result while the mentor is active (email never stored) | Deleted |
| `Report`, `Strike`, `Block` | Report 2 years; warning active 180 days and history 2 years; block until removed | Reporter anonymized; the mobile hash of the removed abuser retained up to 2 years to prevent return (see §13) |
| `MenteeGoal`, `FavoriteMentor`, `UserSettings`, `PolicyAcceptance` | Until deletion | Deleted (code-of-conduct acceptance kept 2 years as proof) |
| `MenteeCredit` · `ExportJob` | Until expiry (6 months) · file 7 days (link 24 hours) | Voided · deleted |

**Key indexes and constraints**
- `bookings`: exclusion constraint on `(mentor_id, tstzrange(starts_at, ends_at))` for `held`, `awaiting_payment`, `confirmed`; `(mentee_id, starts_at DESC)`; partial index `(status, starts_at)` for timers.
- `reviews`: unique `(ref, ref_id)`; `seats`: unique `(office_hours_id, mentee_id) WHERE status <> 'cancelled'`.
- `ledger_entries`: unique `(idempotency_key)` and index `(ref, ref_id)`; `payouts`: unique `(mentor_id, period)`.
- `mentors`: unique `(slug)` and `(user_id)`; `questions (mentor_id, status, due_at)`.
- `favorite_mentors` primary key `(user_id, mentor_id)`; `blocks` primary key `(blocker_id, blocked_id)`; `holiday_calendar` primary key `(date, kind)`.
- `processed_events (event_id)` primary key with 30-day retention; OpenSearch index with versioned alias `mentors`.

---

## 6. API and MCP

### Public API
Base `https://tajrobe.resana.ai/api` and paths `/v1/...`; OpenAPI 3.1. Shared contracts — authentication and `X-Resana-Org`, `limit`/`cursor` pagination, RFC 9457 errors, `ETag`/`If-Match`, `RateLimit-*` headers, IDs, time, and money — per the engineering handbook §6 and the shared contracts in `docs/README.md §7`. `Idempotency-Key` is required on every create and every financial path; Sheba registration and full-data deletion require a step-up in the `Resana-Step-Up` header; the organization path applies only to the post-MVP organization credit pack.

#### Authentication and scopes

| Scope | Allows | Who |
|---|---|---|
| — (no token) | Search, mentor profile and reviews, availability, offerings, office hours, categories, cancel policy | Anyone, with IP rate limits |
| `tajrobe.mentors:read` | Search, mentor suggestion, availability, favorites with saved goal | Mentee; agent: `find_mentors`, `get_mentor_slots` |
| `tajrobe.bookings:read` · `tajrobe.bookings:write` | Bookings, seats, and messages · book, cancel, reschedule, attach, message | Mentee; agent: `list_my_sessions` (`:read`), `book_session` (`:write`, always with approval) |
| `tajrobe.sessions:read` · `tajrobe.sessions:write` | Session page, notes, and action items · join, recording consent, confirm, report no-show, note | Mentee and mentor of that session |
| `tajrobe.questions:read` · `tajrobe.questions:write` | Short questions | Mentee; agent: `ask_question` (always with approval) |
| `tajrobe.reviews:write` · `tajrobe.safety:write` | Review and reply · report, block, dispute | Mentee and mentor |
| `tajrobe.mentor:read` · `tajrobe.mentor:write` | Mentor panel: profile, offering, availability, questions, office hours | Mentor (application: any user) |
| `tajrobe.payouts:read` · `tajrobe.payouts:write` | Earnings and payouts · payout account (with step-up) | Mentor, never an agent |
| `tajrobe.data:read` · `tajrobe.data:write` | Export, settings, credit · data deletion | The user only |
| `tajrobe.ops:read` · `tajrobe.ops:write` | Trust & Safety console | Internal roles with MFA |
| `tajrobe.org:read` · `tajrobe.org:write` | Organization credit pack (post-MVP, with `X-Resana-Org`) | Org admin; only aggregated stats |

#### Mentors and discovery

| Method | Path | Description | Access |
|---|---|---|---|
| GET | `/v1/mentors?q=&role=&company=&skill=&lang=&max_price=&type=&available_within=` | Faceted search (plus `free_only`, `verified`, `sort`) | public |
| GET | `/v1/mentors/{slug}` | Profile, offerings, badges, and reviews | public |
| GET | `/v1/mentors/{id}/availability?offering_id=&from=&to=&tz=` | Availability in the viewer's timezone | public |
| GET | `/v1/mentors/{slug}/reviews` | Published reviews (cursor) | public |
| GET | `/v1/offerings/{id}` | Offering details, pre-session questions, and policy summary | public |
| GET | `/v1/categories` · `/v1/policies/cancellation` | Roles and skills with mentors · current cancel-policy version | public |
| POST | `/v1/suggestions` | Mentor suggestions for `MenteeGoal` with a reason | user |
| GET · PUT | `/v1/me/goal` | Saved goal (`If-Match`) | user |
| GET | `/v1/me/favorites` | Favorites | user |
| POST | `/v1/favorites` | Bookmark a mentor | user |
| DELETE | `/v1/favorites/{mentor_id}` | Remove bookmark | user |

#### Bookings and payment

| Method | Path | Description | Access |
|---|---|---|---|
| POST | `/v1/uploads` | Signed upload URL from `files` for résumé, attachment, and audio | user · mentor |
| POST | `/v1/bookings` | Hold + `checkout_url` (paid) or immediate confirmation (free) | user |
| GET | `/v1/bookings/{id}` | Status, policy, and payment | user · mentor |
| POST | `/v1/bookings/{id}/checkout` | New payment link within the hold window | user |
| PUT | `/v1/bookings/{id}/intake` | Edit the pre-session form up to 2 hours before (`If-Match`) | user |
| POST | `/v1/bookings/{id}/attachments` | Attach with explicit consent (grant for that mentor, up to 7 days after the session) | user |
| DELETE | `/v1/bookings/{id}/attachments/{file_id}` | Remove attachment and revoke the grant | user |
| POST | `/v1/bookings/{id}/cancel` | Cancel per the snapshotted policy | user |
| POST | `/v1/bookings/{id}/reschedule` | Reschedule per policy: new slot or accept the mentor's proposal with `proposal_id` | user |
| POST | `/v1/bookings/{id}/reschedule-proposals/{proposal_id}/decline` | Decline the mentor's proposals → full refund | user |
| GET | `/v1/bookings/{id}/receipt` | Receipt and invoice from `billing` | user |
| GET · POST | `/v1/bookings/{id}/messages` | Booking messages with masking | user · mentor |

#### Sessions, notes, and action items

| Method | Path | Description | Access |
|---|---|---|---|
| GET | `/v1/sessions/{id}` | Session page | user · mentor |
| POST | `/v1/sessions/{id}/join` | Session link + entry record (attendance witness) | user · mentor |
| PUT | `/v1/sessions/{id}/recording-consent` | Each side's recording consent, before the start | user · mentor |
| GET | `/v1/sessions/{id}/ics` | Session ICS | user · mentor |
| POST | `/v1/sessions/{id}/confirm` · `/v1/sessions/{id}/report-no-show` · `/v1/sessions/{id}/connection-issue` | Confirm completion · report no-show · connection issue | user · mentor |
| POST | `/v1/sessions/{id}/recordings` | Register the recording file (only with both sides' recorded consent) | mentor |
| GET · DELETE | `/v1/sessions/{id}/recordings/{recording_id}` | 5-minute signed URL · delete at either side's request | user · mentor |
| GET · POST | `/v1/sessions/{id}/notes` | Published note · save the mentor's raw note | user · mentor |
| POST | `/v1/sessions/{id}/notes/draft` · `/v1/sessions/{id}/notes/publish` | AI draft from the raw note · publish to the mentee | mentor |
| GET · POST | `/v1/sessions/{id}/action-items` | Action items · add | user · mentor |
| PATCH · DELETE | `/v1/action-items/{id}` | Tick, due date, reminder (mentee) · delete (mentor) | user · mentor |

#### Short questions and office hours

| Method | Path | Description | Access |
|---|---|---|---|
| POST | `/v1/questions` | Short question (voice via `file_id` from `files`) | user |
| GET | `/v1/questions/{id}` | Question, answer, and status | user · mentor |
| POST | `/v1/questions/{id}/checkout` · `/v1/questions/{id}/follow-up` · `/v1/questions/{id}/cancel` | New payment link · one follow-up · cancel before the mentor opens it | user |
| GET | `/v1/office-hours?mentor_id=&from=&topic=` · `/v1/office-hours/{id}` | List · details and remaining capacity | public |
| POST | `/v1/office-hours/{id}/seats` | Book a seat | user |
| DELETE | `/v1/office-hours/{id}/seats/{seat_id}` | Cancel seat per policy | user |
| POST | `/v1/office-hours/{id}/join` | Link and entry record | user · mentor |
| GET · POST | `/v1/office-hours/{id}/questions` | Question queue · submit question (seat holder) | user · mentor |
| POST | `/v1/office-hours/{id}/questions/{question_id}/vote` | Vote on a question | user |

#### Review, safety, and my data

| Method | Path | Description | Access |
|---|---|---|---|
| POST | `/v1/reviews` | Review (only for a delivered service) | user |
| PATCH | `/v1/reviews/{id}` | Edit within 48 hours (`If-Match`) | user |
| POST | `/v1/reviews/{id}/reply` | Mentor's public reply | mentor |
| POST | `/v1/reports` | Abuse report | user · mentor |
| POST | `/v1/blocks` | Block | user · mentor |
| DELETE | `/v1/blocks/{user_id}` | Unblock | user · mentor |
| GET | `/v1/me/blocks` | Blocked users | user · mentor |
| POST | `/v1/disputes` | Dispute within 24 hours after the session, before fund release | user · mentor |
| GET | `/v1/disputes/{id}` | Status and decision | user · mentor |
| GET | `/v1/me/sessions` · `/v1/me/questions` · `/v1/me/action-items` | Mentee dashboard | user |
| GET | `/v1/me/export` | Data export (returns `202` and runs async if not ready) | user |
| DELETE | `/v1/me/data` | Delete Tajrobe data (with step-up) | user |
| GET · PATCH | `/v1/me/settings` | Settings · edit (`If-Match`) | user |
| GET | `/v1/me/credits` | Goodwill credit and expiry | user |
| POST | `/v1/me/redeem` | Redeem organization credit code (post-MVP) | user |
| GET | `/v1/org/credit-pack` | Pack balance and aggregated stats (post-MVP, with `X-Resana-Org`) | org-admin |
| POST | `/v1/org/invite-codes` | Invite codes for members (post-MVP, with `X-Resana-Org`) | org-admin |

#### Mentor panel

| Method | Path | Description | Access |
|---|---|---|---|
| GET · POST | `/v1/mentor/application` | Application status · apply to be a mentor | user |
| GET · PUT | `/v1/mentor/profile` | Mentor profile (`If-Match`) | mentor |
| POST | `/v1/mentor/profile/assist` | Suggest title and bio from the mentor's own input | mentor |
| POST | `/v1/mentor/pause` · `/v1/mentor/resume` | Vacation mode until a date · end it | mentor |
| GET · POST | `/v1/mentor/offerings` | Offerings and prices · create | mentor |
| PATCH | `/v1/mentor/offerings/{id}` | Edit, pause, or archive (new price only for new bookings) | mentor |
| GET · PUT | `/v1/mentor/availability` | Availability and weekly rule | mentor |
| POST · DELETE | `/v1/mentor/availability/exceptions` · `/v1/mentor/availability/exceptions/{id}` | Exception · delete | mentor |
| GET · PUT | `/v1/mentor/settings` | Booking settings | mentor |
| GET | `/v1/mentor/calendar.ics?token=` | Signed ICS feed | token |
| POST | `/v1/mentor/calendar.ics/rotate` | Rotate feed token | mentor |
| POST · DELETE | `/v1/mentor/calendar-connection` | Connect or disconnect Google Calendar via `integrations` (post-MVP) | mentor |
| POST | `/v1/mentor/verifications/work-email` · `/v1/mentor/verifications/work-email/confirm` | Send OTP to work email · confirm code | mentor |
| POST | `/v1/mentor/verifications/tik` | Tik credential presentation | mentor |
| GET | `/v1/mentor/bookings?status=&from=&to=` | Mentor bookings | mentor |
| POST | `/v1/mentor/bookings/{id}/cancel` | Mentor cancel → full refund and mentee goodwill credit | mentor |
| POST | `/v1/mentor/bookings/{id}/reschedule-proposals` | Propose 3 new slots | mentor |
| GET | `/v1/mentor/questions?status=` | Questions ordered by deadline | mentor |
| POST | `/v1/mentor/questions/{id}/answer` · `/v1/mentor/questions/{id}/decline` | Answer · decline | mentor |
| POST | `/v1/mentor/office-hours` | Create a group session | mentor |
| PATCH | `/v1/mentor/office-hours/{id}` | Edit topic, time, or capacity | mentor |
| POST | `/v1/mentor/office-hours/{id}/cancel` | Cancel → refund everyone | mentor |
| GET | `/v1/mentor/reviews` · `/v1/mentor/stats` | Reviews · credibility metrics | mentor |
| GET · PUT | `/v1/mentor/payout-account` | Register Sheba in `billing` (Tajrobe keeps only `billing_payee_id` and last 4 digits; with step-up) | mentor |
| GET | `/v1/mentor/earnings` · `/v1/mentor/payouts` | Earnings · payouts | mentor |
| GET | `/v1/mentor/statements/{period}` | Monthly earnings statement (PDF) | mentor |

#### Trust & Safety console

| Method | Path | Description | Access |
|---|---|---|---|
| GET | `/v1/ops/applications?status=` | Mentor application queue | ops |
| POST | `/v1/ops/mentors/{id}/decision` | Application decision (recorded in `audit`) | ops |
| POST | `/v1/ops/mentors/{id}/suspend` · `/v1/ops/mentors/{id}/reinstate` | Suspend · reinstate | ops |
| POST | `/v1/ops/offerings/{id}/decision` | Paid-offering review | ops |
| GET | `/v1/ops/reports?status=&priority=` | Report queue | ops |
| POST | `/v1/ops/reports/{id}/resolve` | Close a report with an action (recorded in `audit`) | ops |
| GET | `/v1/ops/disputes?status=` | Dispute queue | ops |
| POST | `/v1/ops/disputes/{id}/decision` | `release`, `partial_refund`, or `full_refund` (recorded in `audit`) | ops |
| POST | `/v1/ops/refunds` | Manual refund; above 5,000,000 IRR requires a second approval | ops |
| POST · DELETE | `/v1/ops/strikes` · `/v1/ops/strikes/{id}` | Record warning or suspension · remove | ops |
| GET | `/v1/ops/payouts?status=` · `/v1/ops/reconciliation?date=` | Payouts · daily reconciliation report | ops |
| POST | `/v1/ops/payouts/{mentor_id}/hold` · `/v1/ops/payouts/{mentor_id}/release` | Hold or release a mentor's payout | ops |
| POST | `/v1/ops/policies` | New cancel-policy version (new bookings only) | ops |
| PUT | `/v1/ops/holidays/{year}` | Enter the year's official holidays | ops |

#### Sample request and response

**Search** — `GET /v1/mentors?q=system+design&skill=go&lang=fa&max_price=8000000&type=mock_interview&available_within=P7D`:

```json
{
  "items": [{
    "mentor_id": "mt_01JB0Q6X2MV",
    "slug": "maryam-k",
    "display_name": "مریم ک.",
    "headline": "Senior Backend Engineer",
    "company_display": "industry_only",
    "industry": "فین‌تک",
    "timezone": "Europe/Berlin",
    "verification_level": "work_email",
    "rating_bayes": 4.86,
    "sessions_completed": 47,
    "offerings": [{"offering_id": "of_01JB0Q9C1TZ", "type": "mock_interview", "title": "System-design mock interview",
                   "duration_min": 60, "price": {"amount": 6500000, "currency": "IRR"}, "is_free": false}],
    "next_slot": {"starts_at": "2026-10-08T15:30:00Z", "viewer_local": "Thursday 16 Mehr 1405, 19:00 (Tehran)"},
    "reason": "9 years Go backend; 12 system-design mock interviews; free this week"
  }],
  "facets": {"type": {"mock_interview": 23, "resume_review": 41}, "lang": {"fa": 52, "en": 30}},
  "next_cursor": "eyJvIjoyMH0"
}
```

**Paid booking** — `POST /v1/bookings` with `Idempotency-Key`:

```json
{
  "offering_id": "of_01JB0Q9C1TZ",
  "starts_at": "2026-10-08T15:30:00Z",
  "mentee_tz": "Asia/Tehran",
  "intake": {"goal": "Prep for my first system-design interview", "answers": ["I've practiced designing a URL shortener."]},
  "attachments": [{"file_id": "file_01JC1Z4P8KQ", "consent": true}]
}
```

```json
{
  "id": "bk_01JC4N7D2WE",
  "status": "held",
  "hold_expires_at": "2026-10-02T11:10:00Z",
  "starts_at": "2026-10-08T15:30:00Z",
  "ends_at": "2026-10-08T16:30:00Z",
  "display": {"mentee": "Thursday 16 Mehr 1405, 19:00–20:00 (Tehran)", "mentor": "Thu 8 Oct 2026, 17:30–18:30 (Berlin)"},
  "price": {"amount": 6500000, "currency": "IRR"},
  "credit_applied": {"amount": 0, "currency": "IRR"},
  "policy": {"id": "pol_01J9Z3R6WQA", "version": 3, "summary": "Cancel ≥ 24h before: full refund; < 24h: 50%"},
  "checkout_url": "https://pay.resana.ai/c/ck_01JC4N8B5HT",
  "session_url": "https://tajrobe.resana.ai/sessions/bk_01JC4N7D2WE"
}
```

**Mentor earnings** — `GET /v1/mentor/earnings`:

```json
{
  "balances": {
    "upcoming": {"amount": 19500000, "currency": "IRR"},
    "held": {"amount": 5330000, "currency": "IRR"},
    "available": {"amount": 10660000, "currency": "IRR"},
    "paid_this_month": {"amount": 42640000, "currency": "IRR"}
  },
  "commission_rate": 0.18,
  "next_payout": {"scheduled_for": "2026-10-03T06:30:00Z", "estimated": {"amount": 10660000, "currency": "IRR"}},
  "payout_account": {"sheba_last4": "4521", "name_match": "matched"},
  "items": [{"ref": "booking", "ref_id": "bk_01JC0A3M7RS", "completed_at": "2026-09-27T16:30:00Z",
             "gross": {"amount": 6500000, "currency": "IRR"}, "commission": {"amount": 1170000, "currency": "IRR"},
             "net": {"amount": 5330000, "currency": "IRR"}, "status": "available"}],
  "next_cursor": null
}
```

**Error sample** (RFC 9457) — the slot was just taken:

```json
{
  "type": "https://tajrobe.resana.ai/problems/slot-unavailable",
  "title": "This slot is no longer available",
  "status": 409,
  "detail": "The Thursday 16 Mehr 19:00 slot was just booked.",
  "code": "slot_unavailable",
  "alternatives": [{"starts_at": "2026-10-08T17:00:00Z"}, {"starts_at": "2026-10-10T14:30:00Z"}],
  "trace_id": "0af7651916cd43dd8448eb211c80319c"
}
```

Per the handbook, `title` and `detail` are localized from fa/en translation files based on `Accept-Language`; `type` and `code` are never translated.

#### Error codes

Every `type` is prefixed with `https://tajrobe.resana.ai/problems/`; general errors (`401`, `403`, `404`, `412`, `429`) follow the handbook.

| type | HTTP | When |
|---|---|---|
| `slot-unavailable` | 409 | Slot booked, in another hold, or no longer in availability; carries `alternatives[]` |
| `hold-expired` | 410 | Payment or payment link after hold expiry |
| `upcoming-limit-reached` | 422 | The cap on upcoming free sessions, open questions, or upcoming seats is full |
| `policy-window-closed` | 422 | Reschedule < 24h before, dispute after 24h, or intake edit < 2h before |
| `reschedule-limit-reached` | 422 | The free reschedule or "connection issue" for this booking is used |
| `mentor-unavailable` | 409 | The mentor is on vacation, paused, or suspended |
| `offering-inactive` | 409 | The offering is paused or archived |
| `blocked` | 403 | One side has blocked the other |
| `self-booking` | 422 | The mentor books or reviews their own offering |
| `review-not-eligible` | 403 | Service not delivered, the 7-day window passed, or a review already exists |
| `recording-consent-missing` | 403 | Registering a recording without both sides' consent |
| `attachment-consent-required` | 403 | Attachment without explicit consent for that mentor |
| `payout-account-unverified` | 422 | Sheba does not match the account holder name or is still pending |
| `price-out-of-range` | 422 | Offering price outside the floor/ceiling |
| `age-restricted` | 403 | User under 18 |

#### Rate limits

| Category | Limit | Key |
|---|---|---|
| Search and public profile | 120/min; CDN cache for profiles | IP |
| Availability | 60/min | IP · user |
| Mentor suggestion (`/v1/suggestions`) | 20/hour | user |
| Booking create and hold | 10/hour; one active hold | user |
| Cancel and reschedule | 10/day | user |
| Booking message | 30/hour per booking | user |
| Short question · review and report | 10/day · 20/day | user |
| Upload | 30/hour | user |
| Mentor panel · ops console | 120/min · 60/min | mentor · staff |
| MCP tools | `find_mentors` and `get_mentor_slots` 60/min; `book_session` 10/day; `ask_question` 5/day | user + agent |

Per the handbook, rate limiting is enforced at Envoy Gateway; Tajrobe passes through the `RateLimit-*` response headers from Envoy.

### MCP tools

The product exposes an MCP server on the `/mcp` path of its API (Streamable HTTP); the Core MCP gateway publishes tools with the product prefix (e.g. `tajrobe.find_mentors`) and enforces the authority class. Local tool names below are what the product registers; external names are prefixed by the gateway.

| Tool | Purpose | Authority class |
|---|---|---|
| `find_mentors` | Search or suggest a mentor with `goal`, `type`, `skills[]`, `language`, `max_price`, `available_within`; output: mentors, offerings, prices, nearest slot, fit reason | `read` |
| `book_session` | Book for the current user (`offering_id`, `starts_at`, `intake`) with user approval (approval inbox in `agents` for agents). Free → `confirmed`; paid → hold and `checkout_url` for the user themselves — **payment is `critical` and is never performed by the agent** | `outward` |
| `ask_question` | Send a short text question to a mentor (`offering_id`, `text`); voice only from the UI; paid → `checkout_url` for the user | `outward` |
| `list_my_sessions` | The user's sessions, seats, and questions with status, time, session-page link, and open action items; filters `status` and `since` | `read` |
| `get_mentor_slots` | (New proposal — §13) Availability for an offering in a window of up to 14 days in the user's timezone, so an agent can choose a valid slot for `book_session` | `read` |

#### Tool inputs and outputs

All tools run with the user's on-behalf-of token and their grant and are recorded in the `agents` action log. No Tajrobe tool ever performs payment: for a paid service an agent only receives a payment link, and payment (`critical`) is the user's own task.

**`find_mentors`** (`read` · `tajrobe.mentors:read`)

| Input | Type | Required | Note |
|---|---|---|---|
| `goal` | string (≤ 500 chars) | — | Natural-language goal; if provided, suggests via `tajrobe-match` |
| `type` | enum | — | `resume_review`, `mock_interview`, `career_advice`, `salary_negotiation`, `office_hours`, `question_text`, `question_voice` |
| `skills` | string[] | — | Normalized to `skills` |
| `language` | `fa` · `en` | — | Session language |
| `max_price` | money | — | Price cap; `{"amount": 0}` means free only |
| `available_within` | ISO 8601 duration | — | e.g. `P7D` |
| `limit` | integer (≤ 10) | — | Default 5 |

Output: `items[]{mentor_id, slug, display_name, headline, verification_level, rating_bayes, sessions_completed, offerings[]{offering_id, type, duration_min, price, is_free}, next_slot, reason, profile_url}`. No sensitive feature is used in input or ranking.

**`get_mentor_slots`** (`read` · `tajrobe.mentors:read`) — new

| Input | Type | Required | Note |
|---|---|---|---|
| `offering_id` | string | ✓ | Mentor offering |
| `from` · `to` | date-time | — | Default now → +7 days; max 14 days |
| `tz` | IANA | — | Default user timezone |

Output: `slots[]{starts_at, ends_at, local_display}`, `mentor_tz`, `policy_summary`. Errors: `offering-inactive`, `mentor-unavailable`.

**`book_session`** (`outward` · `tajrobe.bookings:write`)

| Input | Type | Required | Note |
|---|---|---|---|
| `offering_id` | string | ✓ | Mentor offering |
| `starts_at` | date-time | ✓ | One of `get_mentor_slots` |
| `intake` | object | — | `goal` and answers to the mentor's questions, drafted by the agent |
| `attach_resume` | boolean | — | Default `false`; enabling it happens only on the approval card and by the user |

Immediate response is always `{"status": "pending_approval", "approval_id": "apr_01JC4Q2X7NB", "expires_at": "…"}` (approval window until the mentor's minimum notice). **Approval card** (web, Bale, Telegram): mentor with badges and rating, session type and duration, time in the user's timezone with Jalali date and the mentor's time, price or "Free", summary of the cancel and refund policy, pre-session form text (editable), résumé attachment toggle (default off), and the requesting agent's name. On approval, a hold is created (15 minutes from the approval moment): free → `{"status": "confirmed", "booking_id": "bk_…", "session_url": "…"}`; paid → `{"status": "requires_human", "draft_id": "bk_…", "checkout_url": "…", "hold_expires_at": "…"}` and the booking stays `awaiting_payment` until the user pays. If the slot is taken in the meantime → `slot-unavailable` with `alternatives[]`; decline → `{"status": "rejected"}`.

**`ask_question`** (`outward` · `tajrobe.questions:write`)

| Input | Type | Required | Note |
|---|---|---|---|
| `offering_id` | string | ✓ | Offering of type `question_text` |
| `text` | string (≤ 1,500 chars) | ✓ | Question text; voice only from the UI |

Immediate response `pending_approval`. **Approval card:** mentor, question text (editable), price, response deadline, and the automatic-refund rule. After approval: free → `{"status": "open", "question_id": "q_…", "due_at": "…"}`; paid → `{"status": "requires_human", "draft_id": "q_…", "checkout_url": "…"}` (the question stays `awaiting_payment` for 24 hours, then auto `cancelled`). Errors: `upcoming-limit-reached`, `offering-inactive`, `blocked`.

**`list_my_sessions`** (`read` · `tajrobe.bookings:read`)

| Input | Type | Required | Note |
|---|---|---|---|
| `status` | string[] | — | From `Booking` and `Question` statuses; default upcoming and open |
| `since` | date-time | — | From this time |
| `include` | string[] | — | `bookings`, `seats`, `questions`, `action_items` (default all) |
| `limit` | integer (≤ 20) | — | With `cursor` |

Output: `items[]{kind (booking/seat/question), id, mentor{display_name, slug}, offering_type, starts_at, status, session_url, open_action_items[]{id, text, due_date}}`, `next_cursor`. Message text, attachments, and full notes are not in the output.

---

## 7. AI in the Product

| Where | Capability from `ai` or Core | Control |
|---|---|---|
| Mentor suggestion (`tajrobe-match`) | `matching` (`/match/score`) + normalized skills from `skills` | Reason for each suggestion; no sensitive features; counterfactual test |
| Voice question transcript | `/audio/transcriptions` (Persian) | Only for the mentor's convenience; the original audio is also available; deleted 30 days after the answer |
| Notes and action items | Chat with a JSON Schema over the mentor's note | From the mentor's input only; never reaches the mentee without the mentor editing and publishing; "AI-assisted draft" label |
| Session transcript (post-MVP) | ASR on the recording | Only with both sides' consent; no tone, emotion, or face analysis |
| Contact and payment masking | **Deterministic, no model** (card pattern with Luhn, Sheba, mobile, messenger IDs; Persian and Latin digits) | Zero-leakage goal |
| Report triage | Chat for classifying the report and the reported message | Only the human queue order; no automatic suspension or deletion by model |
| Profile writing assist | Chat over the mentor's own input | Fact-lock; no fabricated experience, title, or company |

**Key prompts** (versioned in the `ai` registry): `tajrobe/match_explain@v1`, `tajrobe/session_notes@v1`, `tajrobe/action_items@v1`, `tajrobe/report_triage@v1`, `tajrobe/profile_assist@v1`.

**Eval before every release:**
- Notes: faithfulness ≥ 98% (no claim outside the mentor's note) on 200 labeled samples; action-item extraction F1 ≥ 0.9.
- Persian ASR: WER ≤ 15% on voice questions in the work domain.
- Masking: 100% recall on 500 test messages (card, Sheba, mobile with Persian and Latin digits and deceptive spacing), false positive ≤ 2%.
- Suggestion: offline NDCG@10 against real bookings; counterfactual on mentors — changing a mentor's name or photo in the index does not change their position.

Per the handbook §9.8, every prompt has a `prompts/` folder with `prompt.md`, `golden.jsonl`, and `eval.py`; the Eval suite runs in CI on every change to `prompts/` and nightly.

### Prompt list

All are versioned in the `ai` registry; earlier IDs (`tajrobe/match_explain@v1`, …) are the same, prefixed with `prompts/`.

| ID | Purpose | Input/Output | Eval and release threshold |
|---|---|---|---|
| `prompts/tajrobe/match_explain` | One-line reason for a mentor suggestion | Structured match features → one sentence | 100% faithfulness to features; human usefulness ≥ 4/5 |
| `prompts/tajrobe/session_notes` | Draft notes | Mentor's raw note (or transcript with both sides' consent) → structured note | Faithfulness ≥ 98% on 200 samples |
| `prompts/tajrobe/action_items` | Extract action items | Note → `items[]{text, due_date?}` | F1 ≥ 0.9 |
| `prompts/tajrobe/report_triage` | Report queue order | Report + reported message → `priority`, `category` | Recall of "severe abuse" ≥ 0.95; queue order only |
| `prompts/tajrobe/profile_assist` | Profile writing assist | Mentor's input → suggested title and bio | 0 fabricated experience, title, or company on 100 samples |
| `prompts/tajrobe/claims_lint` | Detect prohibited claims in profile, offering, and public reply | Text → `violations[]{span, rule}` | Recall ≥ 0.95 on 300 samples (hiring or income guarantee, referral sales, confidential interview questions); false positive ≤ 5% |
| `prompts/tajrobe/transcript_cleanup` | Punctuation and paragraphing of the voice-question text | ASR transcript → readable text | 0 content changes (token comparison) on 100 samples |

### When AI is unavailable

| Capability | Behavior |
|---|---|
| Mentor suggestion | Deterministic ranking (hard filters + BM25 + credibility × availability) and a template reason from structured fields |
| Notes and action items | The AI-draft button is hidden; the mentor writes manually |
| Voice question transcript | Audio reaches the mentor without a transcript; the transcript is added when `ai` returns (retry up to 6 hours) |
| Report triage · claims linter | Chronological order with deterministic abuse keywords at the top of the queue · only regex rules and human review for paid offerings |
| Contact/payment masking · Booking, payment, payout | No effect (deterministic and model-free) |

---

## 8. External Integrations

| Integration | Allowed path | Rules |
|---|---|---|
| Google Meet | MVP: mentor's fixed room link or a per-session link they enter · post-MVP: auto-create the link from Google Calendar with the mentor's own OAuth from the Token Vault (`integrations`) or via Vaght | Tajrobe does not control recording on the external platform; the "recording only with both parties' consent" rule appears in the terms and on the session page |
| Skyroom | The mentor's own room link; auto-creation only if an official API exists (open question) | Same recording rule |
| Lightweight internal room | Post-MVP, self-hosted in the `tajrobe` namespace | Data in-country; recording only with both parties' consent |
| Payment and payout | Only `billing` (domestic gateway; payout to Sheba) | Tajrobe never sees full card numbers or Sheba |
| SMS, Bale, Telegram, email | `comms` | Transactional messages only; recipient's local quiet hours |
| Calendar | Read-only ICS feed; two-way sync only with Vaght; post-MVP reading of the mentor's Google Calendar free/busy with their consent from `integrations` | No access to titles, attendees, or other event details; revoking the connection → immediate stop |
| LinkedIn | Only the URL the mentor enters | No scraping, no "verified" badge |

---

## 9. Integration with Resana Core and Other Products

### From Core

| Module | Purpose |
|---|---|
| `identity` | "Sign in with Resana" for mentee, mentor, and the internal console |
| `billing` | Checkout, wallet and refund, commission and invoice, "Tajrobe Pro" entitlement (`tajrobe:pro`), payout to the mentor's Sheba (marketplace payout: Payee with account-holder name match and batch payout via `POST /platform/v1/payouts`) |
| `comms` | Reminders, booking notifications, cancel, and question answer |
| `ai` | Voice-question transcript, notes and action-item draft, report triage, profile assist, PII masking |
| `skills` | Normalized roles and skills for the mentor and the mentee's goal |
| `matching` | Experience-fit score between the mentor and the mentee's goal |
| `files` | Résumé and attachments, question audio, virus scan |
| `consent` | Attachment-view grant to the mentor, recording consent, grants to other products, DSR |
| `integrations` | Google Meet auto-creation and reading the mentor's connected calendar busy times (with consent) |
| `audit` | Trust & Safety decisions, refunds, payouts, support access |

### Events

| Event | Publish/Consume | Note |
|---|---|---|
| `tajrobe.session.booked` | publish | Payload: `booking_id`, `mentor_id`, `mentee_id`, `offering_type`, `starts_at`, `duration_min`, `is_paid`, `source` — no amount or text. Consumers: `tajrobe-sessions`; Masir and Jooya (optional, with grant); `analytics` |
| `tajrobe.session.completed` | publish | Payload: `booking_id`, `mentor_id`, `mentee_id`, `offering_type`, `completed_at`, `completion`, `action_items_count`. Consumers: Masir (optional, with grant: milestone progress witness), Jooya (optional), `analytics` |
| `tajrobe.review.published` | publish | Payload: `review_id`, `mentor_id`, `ref`, `rating`, `published_at` — no review text. Consumers: `MentorStats` and index update, `analytics` |
| `core.invoice.paid` · `core.consent.revoked` | consume | Confirm paid booking, seat, or question · immediately cut mentor access to attachments and delete recording |
| `core.dsr.requested` · `core.user.deleted` · `core.entitlement.changed` · `core.taxonomy.released` | consume | Export or delete; Pro plan; remap skills |
| `vaght.booking.rescheduled` · `vaght.booking.cancelled` | consume (optional) | Sync bookings of mentors who connected Vaght |
| `tajrobe.session.cancelled` | publish | Booking or seat cancelled (`cancelled_by`, `refund_pct`); consumers: Masir and Jooya with grant, `analytics` |
| `tajrobe.session.no_show` | publish | No-show recorded (`party`); consumers: Jooya with grant, `analytics` |
| `tajrobe.question.answered` | publish | Short question answered; consumers: Masir and Jooya with grant, `analytics` |
| `core.connection.revoked` | consume | Stop reading free/busy and auto-creating Meet for that mentor |
| `tik.credential.revoked` | consume (optional) | Remove the mentor's "Tik verified" badge |

```json
{"specversion": "1.0", "type": "tajrobe.session.completed", "source": "tajrobe/tajrobe-api", "id": "01JC4R...", "subject": "booking/bk_512",
 "data": {"booking_id": "bk_512", "mentor_id": "mt_77", "mentee_id": "u_1203", "offering_type": "mock_interview",
          "completed_at": "2026-10-08T16:35:00Z", "completion": "both_confirmed", "action_items_count": 4}}
```

#### Event payloads

Only IDs, time, and status; no amount, intake text, message, question, or review. Published via the Outbox from `tajrobe-api`; partition key `booking_id` (or `question_id`, `review_id`) to keep per-booking order; delivery to another product only with the user's grant; customer webhooks only for the post-MVP organization pack and only for sessions covered by that organization's credit.

| Event | `data` | Partition key | Typical consumers |
|---|---|---|---|
| `tajrobe.session.booked` | `booking_id`, `mentor_id`, `mentee_id`, `offering_type`, `starts_at`, `duration_min`, `is_paid`, `source` (`web`/`mcp`/`jooya`/`masir`) | `booking_id` | `tajrobe-sessions`, Masir, Jooya, `analytics` |
| `tajrobe.session.completed` | `booking_id`, `mentor_id`, `mentee_id`, `offering_type`, `completed_at`, `completion` (`both_confirmed`/`auto`/`ops`), `action_items_count` | `booking_id` | Masir (progress witness), Jooya, `analytics` |
| `tajrobe.review.published` | `review_id`, `mentor_id`, `ref` (`booking`/`seat`/`question`), `rating`, `published_at` | `mentor_id` | `MentorStats` and index, `analytics` |
| `tajrobe.session.cancelled` | `booking_id`, `mentor_id`, `mentee_id`, `cancelled_by` (`mentee`/`mentor`/`system`/`ops`), `refund_pct`, `cancelled_at` | `booking_id` | `tajrobe-sessions` (link and calendar event cancelled), Masir, Jooya, `analytics` |
| `tajrobe.session.no_show` | `booking_id`, `mentor_id`, `mentee_id`, `party` (`mentee`/`mentor`), `decided_by` (`evidence`/`ops`), `at` | `booking_id` | Jooya, `analytics` |
| `tajrobe.question.answered` | `question_id`, `mentor_id`, `asker_id`, `kind` (`text`/`voice`), `answered_at` | `question_id` | Masir, Jooya, `analytics` |

For each public event there is a JSON Schema in `contracts/events/<name>.json`, and CI checks backward compatibility with the published version (handbook §6.7).

**Consumed events** — all idempotent with `processed_events(event_id)`; failure → exponential retry and error queue with alerting.

| Event | Effect in Tajrobe | Idempotency and order |
|---|---|---|
| `core.invoice.paid` | Booking, seat, or question → confirmed and ledger entries; expired hold with a taken slot → automatic full refund | By `invoice_id`; status only moves forward |
| `core.consent.revoked` | Immediately cut mentor access to attachments, delete the recording, and cut other products' grants | By `grant_id` |
| `core.dsr.requested` · `core.user.deleted` | Export or delete within 72 hours; cancel upcoming bookings with a full refund | By `dsr_id` · `user_id` |
| `core.entitlement.changed` | "Tajrobe Pro" commission for new bookings; capacities | Latest version wins |
| `core.taxonomy.released` | Remap skills and reindex | By taxonomy version |
| `core.connection.revoked` | Stop free/busy and Meet auto-creation; fall back to the fixed link | By `connection_id` |
| `vaght.booking.rescheduled` · `vaght.booking.cancelled` (optional) | Apply to the linked booking (`external_ref`); a mentor-side cancel = mentor cancel per policy | By `booking_id` and event ID |
| `tik.credential.revoked` (optional) | Remove the badge and drop `verification_level` to the previous level | By credential ID |

### Other products (all optional)

| Product | What it adds | If absent |
|---|---|---|
| Vaght | Mentor's advanced calendar: Tajrobe reads availability with `find_availability` and writes a confirmed booking with `create_booking`; consumes `vaght.booking.*` | Built-in availability + ICS feed |
| Vitrin | Mentee sends the Vitrin résumé to the mentor with consent (`export_resume` or a share link with expiry) | Résumé PDF upload |
| Masir | Mentor suggestion at each milestone (`find_mentors`); `tajrobe.session.completed` as a progress witness | Mentee searches themselves |
| Sohbat | Suggest AI practice (`start_practice`) before a human mock interview | Pre-session prep checklist |
| Shafaf | Market salary range (`get_salary_benchmark`) on the negotiation session page, if the mentee wants | Mentor speaks from their own experience |
| Jooya | Book a session with user approval (`book_session`, `list_my_sessions`); payment is always by the user | The user books themselves |
| Tik | "Tik verified" badge: the mentor shares an identity or employment credential (`share_credential`) and Tajrobe reviews the presentation | Work-email verification + manual review |

---

## 10. Privacy, Security, and Responsible AI

1. **Safe money:** payment only through `billing`; funds are held until "session end + 24 hours"; the cancel and no-show rules are shown before payment and snapshotted on the booking; payment is always the user's own task (`critical`).
2. **Anti-off-platform payment:** requesting or offering direct payment for a service found on Tajrobe is prohibited; deterministic masking in messages; violation: warning → 7-day suspension → removal.
3. **Safety:** report and block from any session, message, and profile page; blocking immediately cuts off the next booking and message; a severe-abuse report → temporary suspension pending a 24-hour human review; both sides' real identity (verified mobile in `identity`) is with Resana even if the mentor hides the company name; 18+ only; code of conduct for mentors.
4. **Recording:** only with explicit consent of both sides before the start (recorded in `consent`), revocable, retained 30 days, accessible only to the two sides; no AI analysis of face, tone, or emotion; group sessions are not recorded in the MVP.
5. **Attachments:** résumé and files only for the mentor of that booking and up to 7 days after the session (grant in `consent`); every access recorded in `audit`.
6. **Mentor and employer confidentiality:** ability to hide the employer name; the code of conduct prohibits disclosing employer-confidential information and confidential interview questions.
7. **Reviews:** only from a delivered service and one per booking; public mentor reply; removal only for rule violations, not on mentor request; Bayesian rating so the first few reviews do not have a disproportionate effect.
8. **Fairness:** no sensitive features in search and suggestion and no gender, age, or ethnicity filter; no paid placement (if "featured" ever comes, clearly labeled).
9. **Minimization:** full Sheba and card numbers only in `billing`; the work email is not stored after verification; question audio is deleted 30 days after the answer; DSR within 72 hours and reviews of a deleted user become anonymous. **Honesty:** a mentor tells their experience, not a licensed professional opinion; no hiring or income guarantee claims in profiles and pages (text linter).
10. **Calendar, agents, and notifications:** mentor calendar free/busy only with their consent and without titles or event details; agents book or send questions only with the user's approval and never pay; events and notifications carry no amount, message text, or question text; Sheba registration and full-data deletion require step-up.

---

## 11. MVP and Roadmap

| Stage | Time | Output |
|---|---|---|
| M0 — Launch and free booking | Weeks 1–5 | Mentor application and profile, offerings, availability (Jalali, timezone, holidays), search, free booking, reminders, session link, ICS — closed beta with 50 invited mentors |
| M1 — Session and trust | Weeks 6–9 | Session page, attendance witness, notes and action items, review, report and block, Trust console, message masking — **public launch of free services** |
| M2 — Money | Weeks 10–14 | Checkout, funds held, cancel and no-show policy, ledger, refund, dispute, weekly payout — **conditional on the `billing` marketplace payout (wave 5) being ready and legal approval of the payment path** |
| M3 — Complete | Months 4–6 | Text and voice questions, office hours, suggestion with `tajrobe-match`, "Tajrobe Pro", MCP, optional integrations |

**MVP acceptance checklist**
- [ ] 1,000 concurrent attempts on overlapping slots for one mentor → exactly one successful booking (Valkey hold + Postgres exclusion constraint).
- [ ] Time display for a mentee in Tehran and a mentor in Berlin, before and after the European DST change, is correct (tzdb test).
- [ ] No payment is recorded without a `confirmed` booking; p95 from `core.invoice.paid` to `confirmed` ≤ 30 seconds; failed payment → hold released ≤ 10 minutes.
- [ ] Funds are never released before "session end + 24 hours" and a dispute pauses release (ledger test).
- [ ] Every row of the cancel and no-show table has an acceptance test; daily ledger reconciliation with `billing` has 0 unexplained mismatches.
- [ ] Masking: 0 leaks on 500 test messages; recording without both sides' recorded consent is impossible through the API; revoking consent → file deletion ≤ 24 hours.
- [ ] A review can only be recorded for a delivered service and once per booking; `book_session` and `ask_question` from MCP never run without user approval and only return `checkout_url` for a paid service; no path hands payment to an agent.
- [ ] 24h and 1h reminders arrive within ±5 minutes for 99% of bookings.
- [ ] DSR export or delete completes within 72 hours.
- [ ] `book_session` from MCP always returns `pending_approval`; after approval, free → `confirmed` and paid → only `requires_human` with `checkout_url`; `get_mentor_slots` returns only holdable slots.
- [ ] Reschedule with a mentor-proposed 3-slot set, rejecting all 3 → full refund; 10% goodwill credit after a mentor cancel or no-show is recorded and applied at the next checkout (ledger test).
- [ ] A payout is created only for a Payee with `name_match = matched`; a failed payout returns the balance to "released" and sends a notification with a reason.
- [ ] Caps (one active hold, 2 upcoming free sessions, 3 open questions) and out-of-range prices are rejected with documented RFC 9457 errors; `RateLimit-*` headers on all categories (contract test).
- [ ] Iranian official holidays and the mentor's country DST are correctly applied to availability; all times are shown with Jalali dates and both sides' local times.
- [ ] With `ai` down, search, template suggestion, booking, session, and payment still work; a voice question reaches the mentor without a transcript.
- [ ] The new events (`tajrobe.session.cancelled`, `tajrobe.session.no_show`, `tajrobe.question.answered`) carry no amount or text (schema test).

---

## 12. Success Metrics and Revenue

**North Star:** "Sessions delivered with a rating of 4 or higher per week". Target (hypothesis): 1,500 per week by month 6 after launch.

| KPI | Target 6 months after launch |
|---|---|
| Search → booking | ≥ 6% |
| Booking → session delivered | ≥ 90% |
| Mentor / mentee no-show | ≤ 2% / ≤ 6% |
| Refund / dispute (of paid bookings) | ≤ 5% / ≤ 1.5% |
| Average rating · sessions with action items | ≥ 4.6 · ≥ 70% |
| Mentee rebook within 60 days · active mentors (at least 1 session/month) | ≥ 25% · ≥ 300 |
| Questions answered within SLA | ≥ 95% |
| Off-platform payment reports | ≤ 0.5% of bookings |
| Monthly gross merchandise value (GMV) · take rate | ≥ 2.5B IRR · ≥ 15% |

| SLO | Target |
|---|---|
| `tajrobe-api` and `tajrobe-web` availability | 99.9% |
| Search · availability computation | p95 < 400 ms · p95 < 300 ms |
| `core.invoice.paid` → `confirmed` booking | p95 < 30 s |
| Reminder within ±5 minutes | 99% |
| Weekly payout on time | 99% of mentors |
| Read API (profile, booking, session) · write (hold, booking, message) | p95 < 300 ms · p95 < 800 ms |
| Mentor suggestion (`/v1/suggestions`) | p95 < 800 ms |
| Public mentor and category pages | 99.95% availability (in-country CDN cache); LCP p75 ≤ 2.5 s on 3G |
| Read MCP tools | p95 < 1 s |
| Voice-question transcript ready for the mentor | p95 < 2 minutes |
| Dispute closure · severe-abuse report review | 95% within 72 hours · 95% within 24 hours |

| Plan / price | Amount (hypothesis, quarterly review) | Note |
|---|---|---|
| Mentee | Free | Search, free services, action items, reminders; cost is only the price of a paid service |
| Paid session (price set by the mentor) | 100k–5M IRR | Suggested ranges: 30-min résumé review 250k–600k · 60-min mock interview 500k–1.5M · 45-min career advice 350k–900k · negotiation prep 400k–1.2M IRR |
| Short question · office-hours seat | Text 100k–300k · voice 150k–400k · seat 0–150k IRR | Price set by the mentor |
| Commission | 18% (12% for "Tajrobe Pro") | Only on a delivered paid service; the gateway fee is inside the commission |
| Tajrobe Pro (mentor) | 199,000 IRR/month | Lower commission, advanced stats, multi-session bundles (post-MVP), Vaght sync if enabled |
| Organization pack (post-MVP) | From 20M IRR prepaid credit | Sessions for students or bootcamp members; the organization sees only aggregated stats |

**Entitlements in `billing`** (values match the "Quotas and limits" table in §3):

| Key | Free mentor | Tajrobe Pro |
|---|---|---|
| `tajrobe:pro` | — | ✓ |
| `tajrobe:commission_rate` | 18% | 12% |
| `tajrobe:active_offerings` | 5 | 15 |
| `tajrobe:office_hours_per_month` · `tajrobe:office_hours_capacity` | 4 · 20 | 12 · 50 |

Mentee caps (holds, free sessions, open questions, upcoming seats) are product rules, not entitlements, and are the same for everyone. **Economics of a 6,500,000 IRR session (hypothesis):** 18% commission = 1,170,000 IRR, out of which the gateway fee is paid; 5,330,000 IRR is released after "end + 24 hours" and goes to the mentor's Sheba in the next weekly payout; goodwill credit and refunds due to mentor cancellation are the platform's cost.

---

## 13. Risks and Open Questions

| Risk | Impact | Mitigation |
|---|---|---|
| Holding funds and paying a third party without a lawful path (payment-service and split regulations) | Payment halt | Design with a licensed gateway or PSP through `billing`; legal sign-off before M2 |
| The payout extension in `billing` is not ready (currently marketplace payout in wave 5) | Revenue delay | Launch on free services; paid offerings behind a feature flag |
| Agents create unintended bookings | Wasted mentor time | Always-on user approval for `book_session`, 10/day cap, upcoming-free-session cap |
| Mentor calendar mismatch (booking overlapping their day job) | Mentor cancel | Free/busy with consent from `integrations`, minimum notice, ICS feed, vacation mode |
| Off-platform payment leak | Lost commission and user safety | Masking, code of conduct, value of safe payment (refund, goodwill credit), suspension |
| Inconsistent mentor quality | Dissatisfaction and churn | Verification, paid-offering review, verified reviews, suspension on credibility metrics |
| Harassment or inappropriate behavior | User harm | Report and block, temporary suspension, verified identity, 18+ only |
| Internet outage or platform slowness | Failed session | Two platforms, "connection problem", free reschedule, internal room post-MVP |
| Cold start of a two-sided market | Low bookings | Invite the first 100 mentors, free office hours, specialist communities |
| Mentor abroad without an Iranian account | Less paid supply | Free service; evaluate FX payout post-MVP |

**Open questions:**
- What is the lawful model for holding funds until the end of the session, splitting, and weekly payout with a licensed gateway or PSP? How long does card refund take?
- What is the tax treatment of mentor income, the mentor service invoice, and Tajrobe's fee in the Moadian system, and the VAT on the commission?
- Does Skyroom or another Iranian platform have an official room-creation API? How does recording on an external platform stay consistent with both-party consent?
- Is the 24-hour cancel policy and 50% share appropriate? Price floor and ceiling? Does a paid service or a "company-X-style mock interview" need stronger verification (Tik), and how far is that compatible with the mentor's employer confidentiality?

**Proposed README changes (all now applied):**
1. ✅ Applied — **`billing`:** "holding funds until the service is delivered, release, refund to wallet or card, Payee with Sheba and account-holder name match, payout batch and its events" is not defined in `billing` — the same gap Vaght (paid session) and Separ (lawyer consultation) have; a shared Core extension is proposed (e.g. `Payee`, `Hold`, `Payout`, and `core.payout.*` events).
2. ✅ Applied — **`tajrobe-match`:** Python with `module ← tajrobe-api` is consistent with a FastAPI module; no sidecar in the same pod is required (the earlier Go assumption has been removed).
3