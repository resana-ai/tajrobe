# Feature Specification: Tajrobe Mentorship Marketplace MVP

**Feature Branch**: `001-tajrobe-mvp`

**Created**: 2026-10-11

**Status**: Draft

**Input**: User description: "high priority src is specs/spec.md and docs/rules/*.md - Complete full-stack implementation of Tajrobe microservice within Resana Talent ecosystem"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Mentee Discovery, Search & Profile View (Priority: P1)

A job seeker, student, or career changer visits Tajrobe to find an experienced professional who can guide them through resume reviews, mock interviews, career transitions, or salary negotiations. The user filters mentors by target role, technical skill, industry, language, pricing cap (or "free only"), and upcoming availability. They can inspect transparent mentor profiles displaying verified experience, real session-backed ratings, review history, dual-timezone time slots, and a "Why this mentor fits you" summary.

**Why this priority**: Discovery is the foundational entry point of the marketplace; without the ability to search, filter, and inspect verified mentor credentials, no bookings or sessions can occur.

**Independent Test**: Can be tested independently by loading the discovery catalog, applying facet filters (e.g., "Mock Interview", "Go", "Free or under 800,000 Toman"), and navigating to an individual mentor profile with live availability slots displayed in the viewer's local timezone.

**Acceptance Scenarios**:

1. **Given** a directory of verified mentors with active offerings, **When** a mentee searches for role "Backend Engineer" with skill "Go" and filters by "Available this week", **Then** the system returns matching mentor cards sorted by default relevancy (`fit × credibility × availability`) with zero paid promotional placement.
2. **Given** a mentor who has completed past sessions, **When** a mentee views the mentor profile page, **Then** the page displays the mentor's headline, verified company status (named, industry-only, or hidden), Bayesian-averaged star rating, verified session count, public mentee reviews, and selectable offerings.
3. **Given** a mentee unsure of which mentor to select, **When** they complete the "Help me choose" questionnaire (target role, skill gaps, budget, language), **Then** the system recommends up to 5 best-fit mentors with explicit contextual reasoning and persists the goal as the mentee's saved objective.

---

### User Story 2 - Slot Holding, Escrow Checkout & Pre-Session Preparation (Priority: P1)

A mentee selects a desired offering (e.g., 60-minute "System Design Mock Interview") and an open calendar slot. The system grants a 10-minute temporary reservation (`SlotHold`) preventing concurrent double-booking. The mentee completes a pre-session preparation form stating their interview goals and attaching up to 3 relevant documents (e.g., resume PDF). For paid offerings, funds are deposited into a secure custodial escrow where they are held until delivery; for free offerings, the booking is instantly confirmed.

**Why this priority**: Secure custodial booking eliminates payment risk (ending the practice of unsecured card-to-card transfers) and ensures mentors receive serious, prepared mentees.

**Independent Test**: Can be tested by selecting an open slot, observing the 10-minute hold countdown, completing the pre-session form, executing escrow payment (or free confirmation), and verifying that the slot becomes unavailable to other users while creating a confirmed booking.

**Acceptance Scenarios**:

1. **Given** an open mentor slot, **When** a mentee clicks to reserve the time, **Then** the system creates a 10-minute hold with a visible countdown timer, locking the slot against concurrent selection by other users.
2. **Given** an active slot hold for a paid session, **When** the mentee submits their pre-session notes and completes checkout, **Then** the payment is deposited into custodial escrow, the booking transitions to `confirmed`, and both mentee and mentor receive confirmation notices.
3. **Given** an active slot hold for a free session, **When** the mentee confirms the booking, **Then** the system immediately confirms the session without payment, enforcing a platform limit of at most 2 upcoming free sessions per mentee.
4. **Given** an active slot hold where payment is not completed within 10 minutes, **When** the hold timer expires, **Then** the reservation is automatically released back to the mentor's available calendar.

---

### User Story 3 - Session Attendance, Dual-Platform Meeting & Connection Resilience (Priority: P1)

At the scheduled time, both mentee and mentor navigate to the dedicated session page. The system logs their entry via an automated attendance witness. The page provides the primary meeting link (Google Meet) and a domestic video fallback (Skyroom). If either participant encounters severe network instability, they can activate the "Connection Problem" action to trigger a blameless, fee-free reschedule without financial penalty.

**Why this priority**: Unstable internet and access barriers in Iran require deterministic fallback mechanisms to ensure sessions take place smoothly or can be rescheduled without loss of funds.

**Independent Test**: Can be tested by navigating to a confirmed session at start time, joining the meeting room, verifying attendance timestamps recorded for both parties, and testing the "Connection Problem" flow to initiate a free reschedule.

**Acceptance Scenarios**:

1. **Given** a confirmed upcoming session at T−15 minutes, **When** participants open the session page, **Then** they see the primary meeting URL, domestic fallback meeting URL, attendee checklist, and live countdown to start.
2. **Given** a participant clicking "Join Session", **When** they access the room, **Then** the attendance witness records an immutable timestamp of their presence.
3. **Given** an active session experiencing network disruption, **When** either party clicks "Connection Problem", **Then** the session is marked for a blameless reschedule, granting one free slot relocation without cancellation penalties.
4. **Given** a session where recording is requested, **When** the recording prompt appears, **Then** recording is enabled ONLY if BOTH mentee and mentor provide explicit, affirmative pre-session consent; otherwise, recording remains strictly disabled.

---

### User Story 4 - Session Completion, Action Items, Reviews & Weekly Payout (Priority: P1)

Following the session, both parties confirm completion (or the system auto-completes 2 hours post-session if unchallenged). The mentor submits post-session notes and actionable follow-up items. The mentee marks off action items and submits a 1-to-5 star rating and review. After a 24-hour dispute window without objection, escrowed funds are released for weekly marketplace payout to the mentor's verified Iranian Sheba bank account.

**Why this priority**: Closes the marketplace loop: guarantees the mentee received the service before money leaves escrow, enables the mentor to get paid reliably to their bank account, and generates organic credibility for future users.

**Independent Test**: Can be tested by marking a session as completed, publishing mentor action items, submitting a mentee review, waiting out the 24-hour clearing window (or simulating clearance), and verifying that funds are credited to the mentor's payout balance.

**Acceptance Scenarios**:

1. **Given** a concluded session, **When** both mentee and mentor click "Session Completed" (or 2 hours elapse post-session with attendance witness verified), **Then** the booking status transitions to `completed` and opens a 24-hour dispute window.
2. **Given** a completed session, **When** the mentor drafts and publishes post-session notes and action items, **Then** the mentee receives the action item checklist in their dashboard with task completion tracking.
3. **Given** a completed session, **When** the mentee submits a rating and review within 7 days, **Then** the review is published to the mentor's profile, updating the mentor's Bayesian average rating and verified session tally.
4. **Given** 24 hours elapsed since completion without a reported dispute, **When** the weekly settlement process executes, **Then** escrowed funds (minus platform commission) are released and transferred to the mentor's verified Sheba account.

---

### User Story 5 - Mentor Application, Verification & Profile Management (Priority: P2)

An experienced professional applies to become a mentor by specifying their job title, years of experience, industry, technical skills, languages, bio, and company visibility preference. They verify their corporate affiliation via a work-email OTP or verified credential. They configure their offerings (session duration, pricing, pre-session questions) and vacation mode.

**Why this priority**: Supplies the marketplace with authentic, vetted mentors while respecting privacy regarding current employers.

**Independent Test**: Can be tested by walking through the mentor registration wizard, verifying a work email domain, configuring an offering (e.g., 45-min resume review), and confirming profile activation upon completion of the mandatory checklist.

**Acceptance Scenarios**:

1. **Given** a professional applying to mentor, **When** they submit their application, **Then** they can choose how their current employer is displayed: full company name, industry only, or completely hidden.
2. **Given** a mentor validating their corporate email, **When** they enter the one-time code sent to their work address, **Then** the system assigns a "Work email verified" badge without permanently storing the raw corporate email address.
3. **Given** a verified mentor, **When** they configure an offering, **Then** they can define title, duration (15, 30, 45, 60, or 90 minutes), price in Toman (or free), response expectations, and up to 5 custom pre-session intake questions.
4. **Given** a mentor going on leave, **When** they enable "Vacation Mode" with a return date, **Then** new booking requests are blocked until that date while existing confirmed sessions remain active.

---

### User Story 6 - Dual-Timezone Availability & Iranian Holiday Calendar (Priority: P2)

A mentor living in Iran or abroad configures their recurring weekly availability in their local timezone (e.g., Berlin Europe/Berlin or Tehran Asia/Tehran). The system calculates available time slots, accounts for buffer times between meetings, enforces daily booking caps, supports specific date overrides, and automatically integrates the official Iranian holiday calendar to avoid scheduling on national holidays by default.

**Why this priority**: Accommodates diaspora mentors across global timezones while serving domestic Iranian mentees with localized calendar conventions.

**Independent Test**: Can be tested by configuring weekly hours in a non-Tehran timezone (e.g., UTC+1), inspecting the resulting slots as a Tehran-based mentee (UTC+3:30) with Jalali dates, and verifying that national holidays and buffer times are properly enforced.

**Acceptance Scenarios**:

1. **Given** a mentor located in Berlin setting availability for Thursdays 16:00–19:00 local time, **When** a mentee in Tehran views the calendar, **Then** slots are displayed converted to Tehran time (18:30–21:30) alongside both Jalali and Gregorian dates.
2. **Given** an Iranian national holiday defined in the platform's `HolidayCalendar`, **When** the availability engine generates bookable slots, **Then** the holiday is blocked by default unless the mentor explicitly opts in to work on holidays.
3. **Given** a mentor who configured a 15-minute buffer between sessions and a maximum of 3 sessions per day, **When** sessions are booked, **Then** the system automatically closes adjacent buffer slots and disables further bookings once the daily cap is reached.
4. **Given** an active mentor, **When** they request their calendar feed, **Then** the system generates a secure, tokenized ICS calendar subscription feed that reflects confirmed sessions.

---

### User Story 7 - Deterministic Cancellation, Reschedule & No-Show Enforcement (Priority: P2)

When circumstances change, either party can initiate a cancellation or reschedule according to the policy snapshotted at booking time. The system deterministically computes refund amounts, mentor compensation, and credibility impacts based on strict notice windows.

**Why this priority**: Transparent, automated enforcement eliminates disputes over cancellations and establishes clear expectations for both parties.

**Independent Test**: Can be tested by simulating mentee cancellation >24h (100% refund), mentee cancellation <24h (50% refund), mentor cancellation (100% refund + goodwill credit), and no-show determinations.

**Acceptance Scenarios**:

1. **Given** a confirmed session, **When** the mentee cancels at least 24 hours prior to start time, **Then** the system grants a 100% refund of the session fee and releases the slot.
2. **Given** a confirmed session, **When** the mentee cancels less than 24 hours prior, **Then** the mentee receives a 50% refund, the mentor receives 50% (minus commission), and the slot is released.
3. **Given** a session where the mentee does not join within 15 minutes of start time, **When** the mentor and attendance witness verify the mentee's absence, **Then** the session is marked as `mentee_no_show`, no refund is granted, and the mentor receives full payout (minus commission).
4. **Given** a session where the mentor cancels or fails to attend within 15 minutes, **When** marked as `mentor_no_show`, **Then** the mentee receives a 100% refund plus a 10% goodwill platform credit, and the incident is recorded in the mentor's credibility score.
5. **Given** a reschedule request initiated >24h prior, **When** the mentor proposes 3 alternative slots, **Then** the mentee can accept one slot at no extra charge, or reject all three to receive a full refund.

---

### User Story 8 - Paid Short Text and Voice Questions (72h SLA) (Priority: P2)

A mentee who does not need a full 1:1 meeting can submit a targeted short question: either written text (up to 1,500 characters) or an audio voice note (up to 3 minutes), with optional document attachments. The mentor has a 72-hour Service Level Agreement (SLA) to respond with text or voice. If the mentor fails to respond or declines within 72 hours, the fee is automatically and fully refunded.

**Why this priority**: Lowers the barrier to entry for advice on quick decisions (e.g., offer evaluation, resume snippet feedback) and creates a lightweight monetization format for busy mentors.

**Independent Test**: Can be tested by submitting a text or voice question, recording the hold, providing an audio/text answer from the mentor dashboard, or letting the 72-hour timer expire to observe automated refund processing.

**Acceptance Scenarios**:

1. **Given** a mentor offering asynchronous Q&A, **When** a mentee submits a text question (up to 1,500 chars) or a 3-minute voice recording, **Then** the fee is placed in escrow and a 72-hour SLA countdown begins.
2. **Given** a pending question, **When** the mentor submits an answer via text or voice recording within 72 hours, **Then** the answer is delivered to the mentee, allowing one short follow-up clarification question.
3. **Given** a pending question, **When** 72 hours elapse without a mentor answer (or if the mentor clicks "Decline"), **Then** the question is closed and a 100% refund is automatically issued to the mentee.

---

### User Story 9 - Group Sessions / Office Hours (Priority: P3)

A mentor organizes a group mentoring session (Office Hours) on a specific topic (e.g., "Navigating the European Tech Job Market") with a defined capacity (up to 20 seats), held as either free or paid admission. Mentees reserve seats and submit their questions in advance. The mentor manages a live queue of attendee questions during the session.

**Why this priority**: Allows mentors to reach multiple students at once and gives mentees an affordable, community-oriented way to learn from senior professionals.

**Independent Test**: Can be tested by creating an Office Hour event with capacity 10, booking seats as multiple mentees, verifying seat count decrements until full, and verifying refund execution if the mentor cancels the event.

**Acceptance Scenarios**:

1. **Given** a mentor creating an Office Hour, **When** they specify date, topic, seat capacity (up to 20), and price per seat (free or paid), **Then** the event is published to the public discovery catalog.
2. **Given** an open Office Hour, **When** mentees reserve seats, **Then** the available seat count decrements; when capacity reaches zero, additional bookings are prevented.
3. **Given** a registered Office Hour attendee, **When** they submit a question prior to the event, **Then** the question is placed into the mentor's moderated session queue.
4. **Given** a scheduled Office Hour, **When** the mentor cancels the event, **Then** all registered attendees receive immediate 100% refunds.

---

### User Story 10 - Model Context Protocol (MCP) Agent Tools (Priority: P3)

External AI assistants and agentic workflows (such as Resana Jooya or Masir) interact with the Tajrobe platform programmatically via standardized Model Context Protocol (MCP) tools to discover mentors, inspect real-time availability, hold slots, and book sessions with explicit human confirmation.

**Why this priority**: Enables composable multi-agent career workflows across the Resana ecosystem without duplicating booking logic.

**Independent Test**: Can be tested by invoking the four MCP tools against the API server and verifying that slot holds and booking confirmations work with expected schema parameters.

**Acceptance Scenarios**:

1. **Given** an AI agent querying mentor options, **When** it calls `search_mentors` with role and skill parameters, **Then** it receives structured JSON matching mentor profiles with availability metadata.
2. **Given** a selected mentor, **When** an agent calls `get_mentor_availability`, **Then** it receives open slot intervals formatted in ISO-8601 UTC with viewer timezone conversion hints.
3. **Given** an agreed slot, **When** an agent calls `hold_slot`, **Then** the system creates a 15-minute slot hold and returns the `hold_id` and expiration timestamp.
4. **Given** an active hold, **When** an agent calls `book_session`, **Then** for free sessions it completes the booking immediately; for paid sessions it returns a secure checkout URL requiring direct human authorization.

---

### User Story 11 - Trust & Safety, Anti-Disintermediation Masking & DSR (Priority: P3)

The platform protects users from fraud, harassment, and off-platform exploitation by automatically screening pre-session communications, masking contact and payment details (phone numbers, card numbers, Sheba strings), providing report/block tools, and executing full data export and deletion within 72 hours upon request.

**Why this priority**: Protects both users and platform integrity from off-platform fee avoidance, fraud, and privacy violations.

**Independent Test**: Can be tested by attempting to input phone numbers or payment links into pre-session forms, verifying regex masking, submitting a user report, and executing an account export/deletion request.

**Acceptance Scenarios**:

1. **Given** a mentee submitting a pre-session question, **When** the text contains an Iranian phone number, email address, or Sheba bank number, **Then** the system automatically masks the sensitive digits to prevent off-platform transaction diversion.
2. **Given** a user encountering abusive conduct, **When** they click "Report & Block", **Then** the user is shielded from future interactions and an incident ticket is dispatched to the Trust & Safety team.
3. **Given** a mentee requesting an account deletion (DSR), **When** confirmed, **Then** all personal data, resumes, and identification records are permanently purged across all databases within 72 hours.
4. **Given** pre-session resume attachments, **When** 7 days elapse following session completion, **Then** all uploaded files are automatically and permanently deleted from storage.

---

### User Story 12 - Universal Design, Multi-Theme & RTL/LTR Accessibility (Priority: P3)

Users access Tajrobe across mobile and desktop devices with complete design consistency, choosing between Day, Night, and Dark-Blue themes, and switching between Persian (RTL with `IRANYekan` font) and English (LTR with `Cube` font) without interface flicker or layout distortion.

**Why this priority**: Ensures aesthetic polish, brand fidelity with the Resana ecosystem, and seamless accessibility for users in Iran and worldwide.

**Independent Test**: Can be tested by switching themes in the navbar, changing language between FA and EN, checking font inheritance and layout direction, and verifying the standardized 4-column footer.

**Acceptance Scenarios**:

1. **Given** any page in Tajrobe, **When** the user clicks the theme switcher in the navigation bar, **Then** the interface transitions smoothly between `day`, `night`, and `dark-blue` modes, persisting the choice in `localStorage`.
2. **Given** the initial page load, **When** the HTML renders, **Then** an inline anti-FOUC script applies the saved theme and language before hydration, preventing visual flashes.
3. **Given** the language switcher, **When** toggled between فارسی and English, **Then** the document direction switches between `rtl` and `ltr`, fonts switch between `IRANYekan` and `Cube`, and all UI strings update from localized JSON dictionaries without hardcoded fallback strings.
4. **Given** any viewport size, **When** viewing the footer, **Then** the standardized 4-column layout renders properly on desktop and stacks responsively on mobile, displaying the Resana brand mark and copyright notice.

---

### Edge Cases

- **Concurrent Slot Selection**: When two mentees attempt to select the same open slot simultaneously, the first request acquires the atomic reservation lock; the second request receives an immediate, user-friendly notice that the slot was just reserved.
- **Payment Gateway Interruption**: If a mentee is redirected to the payment gateway and returns after the 10-minute hold has expired, the payment verification confirms the expiration, cancels the bank charge (or issues an immediate refund credit), and invites the user to select an available time.
- **Daylight Saving Time Discrepancies**: When calculating slots between Tehran (which discontinued DST) and international mentor locations (e.g., Berlin or London which observe DST), the scheduling engine uses canonical IANA timezone identifiers (`Europe/Berlin`, `Asia/Tehran`) to compute exact UTC offsets for the specific session date.
- **Partial Attendance / Mid-Session Disconnect**: If a participant drops off during a session due to domestic internet disruption and cannot reconnect, clicking "Connection Problem" triggers a blameless reschedule rather than a no-show forfeiture.
- **Mentor Sheba Account Missing**: A mentor attempting to publish a paid offering without a verified Iranian Sheba account registered in billing is prevented from publishing until the bank account is validated with account-holder name matching.
- **72-Hour DSR with Active Escrow**: If a user requests complete account erasure while holding an upcoming booking or pending escrow payout, the deletion workflow pauses destructive purge until sessions are completed/refunded and all financial balances are cleared.
- **Disputed Session Delivery**: When a mentee reports a dispute within the 24-hour post-session window claiming non-delivery, automated fund release to the mentor is frozen while the Trust & Safety team reviews attendance witness logs and meeting evidence.

---

## Requirements *(mandatory)*

### Functional Requirements

#### Discovery & Search
- **FR-001**: System MUST provide faceted search across mentors filtering by role, skill, industry, language, pricing cap, "free only", and availability window.
- **FR-002**: Search ranking MUST be strictly organic and calculated based on `fit × credibility × availability` without paid promotional placements.
- **FR-003**: System MUST support "Help me choose" guided matching, accepting user career goals and recommending up to 5 best-fit mentors with explicit justification.
- **FR-004**: Search results MUST display mentor cards showing display name, headline, verified company status, Bayesian average rating, completed session count, starting price in Toman, and nearest open slot in viewer timezone.
- **FR-005**: System MUST allocate at least 10% of first-page search slots to newly onboarded mentors (fewer than 5 completed sessions) labeled with a "New" badge.

#### Mentor Profiles & Availability
- **FR-006**: Mentors MUST be able to configure their employer display mode: full company name, industry only, or hidden.
- **FR-007**: System MUST verify mentor corporate affiliation via work-email one-time passcode (OTP) without permanently storing the raw corporate email address.
- **FR-008**: Mentors MUST be able to configure offerings with durations of 15, 30, 45, 60, or 90 minutes, pricing in Toman (or free), and up to 5 pre-session intake questions.
- **FR-009**: System MUST allow mentors to define weekly recurring availability in their local IANA timezone, with automatic conversion to the mentee's local timezone.
- **FR-010**: Availability engine MUST automatically incorporate Iranian official holidays via a built-in `HolidayCalendar`, marking them as off-days by default.
- **FR-011**: System MUST enforce configurable buffer times between sessions, minimum advance notice, daily session caps, and booking horizons.
- **FR-012**: Mentors MUST be able to toggle "Vacation Mode" with an expected return date, pausing new reservations while preserving existing bookings.
- **FR-013**: System MUST provide a secure, tokenized ICS calendar subscription feed for mentors to sync confirmed sessions with external calendar apps.

#### Booking, Holds & Escrow Payment
- **FR-014**: System MUST grant a 10-minute temporary reservation hold (`SlotHold`) upon slot selection, preventing concurrent bookings.
- **FR-015**: System MUST release expired slot holds automatically back to the bookable inventory.
- **FR-016**: For paid sessions, payments MUST be held in custodial escrow until session delivery is confirmed; funds MUST NOT be disbursed beforehand.
- **FR-017**: For free sessions, confirmation MUST execute immediately, enforcing a limit of at most 2 upcoming free sessions per mentee.
- **FR-018**: Mentees MUST be able to submit pre-session goals and attach up to 3 files (PDF, maximum 10 MB total).
- **FR-019**: Pre-session file attachments MUST be accessible exclusively by the booked mentor and MUST be automatically purged 7 days after session completion.
- **FR-020**: Every booking MUST create an immutable snapshot of the active cancellation and reschedule policy at the moment of reservation.

#### Session Execution & Attendance
- **FR-021**: System MUST provide a dedicated session page displaying primary meeting link (Google Meet) and domestic fallback link (Skyroom).
- **FR-022**: System MUST record attendance timestamps (`AttendanceRecord`) for both mentee and mentor when entering the session.
- **FR-023**: System MUST provide a "Connection Problem" action allowing either party to initiate one blameless, fee-free reschedule due to network instability.
- **FR-024**: Recording and automated transcription MUST be disabled by default and MUST require affirmative, verifiable pre-session consent from BOTH participants.

#### Completion, Reviews & Marketplace Payouts
- **FR-025**: Concluded sessions MUST transition to `completed` upon mutual confirmation by both parties or automatically 2 hours post-session if unchallenged.
- **FR-026**: Mentors MUST be able to record session notes and create actionable follow-up tasks visible in the mentee's dashboard.
- **FR-027**: Mentees MUST be able to submit a 1-to-5 star rating and written review within 7 days of session completion.
- **FR-028**: Ratings MUST be calculated using a Bayesian average weighting to prevent skew from single low-volume reviews.
- **FR-029**: System MUST enforce a 24-hour clearing window following session completion before releasing funds for payout.
- **FR-030**: Payouts to mentors MUST execute weekly to verified Iranian Sheba accounts matching the mentor's legal identity.

#### Cancellation, Reschedule & Disputes
- **FR-031**: Mentee cancellation ≥ 24 hours prior to start MUST grant a 100% refund.
- **FR-032**: Mentee cancellation < 24 hours prior MUST grant a 50% refund to the mentee and 50% payout to the mentor (minus commission).
- **FR-033**: Mentee no-show (absent for 15 minutes) MUST forfeit refund and award full payout to the mentor (minus commission).
- **FR-034**: Mentor cancellation or no-show MUST grant a 100% refund plus a 10% goodwill platform credit to the mentee and incur a mentor credibility penalty.
- **FR-035**: Users MUST be able to open a formal dispute within the 24-hour clearing window, freezing fund disbursement pending Trust & Safety review.

#### Short Questions & Office Hours
- **FR-036**: System MUST support asynchronous short questions (text up to 1,500 characters or voice up to 3 minutes) with a 72-hour mentor SLA.
- **FR-037**: Unanswered or declined short questions MUST be automatically refunded in full upon expiration of the 72-hour window.
- **FR-038**: Mentors MUST be able to schedule group Office Hours with seat capacity up to 20 attendees (free or paid) and a pre-submitted question queue.

#### Model Context Protocol (MCP) Tools
- **FR-039**: System MUST expose an MCP server providing tools: `search_mentors`, `get_mentor_availability`, `hold_slot`, and `book_session`.
- **FR-040**: The `book_session` MCP tool MUST require explicit human confirmation for any paid transaction.

#### Safety, Privacy & Design Standards
- **FR-041**: Pre-session communication and question inputs MUST enforce real-time regex masking of phone numbers, emails, Sheba strings, and payment links.
- **FR-042**: System MUST execute complete data export and account erasure (DSR) within 72 hours of user request.
- **FR-043**: Web interface MUST implement three selectable themes (`day`, `night`, `dark-blue`) with pre-hydration anti-FOUC script.
- **FR-044**: Web interface MUST support bilingual RTL (Persian) and LTR (English) layouts using local fonts (`IRANYekan`, `Cube`) and JSON dictionaries.
- **FR-045**: Web interface MUST feature the canonical Resana 4-column footer with copyright notice and brand assets.

---

### Key Entities *(include if feature involves data)*

- **MentorProfile**: Represents a registered, vetted mentor. Attributes include display name, bio, job title, years of experience, industry, company visibility mode, verified badges, rating score, completed session count, timezone, vacation status, and Sheba payee ID.
- **Offering**: Represents a mentorship service format. Attributes include mentor ID, offering type (1:1 session, office hours, short question), title, description, duration in minutes, price in Toman (or zero for free), language, and pre-session intake questions.
- **AvailabilityRule & Exception**: Defines weekly time ranges for a mentor in their local timezone. Attributes include day of week, start time, end time, buffer minutes, daily session cap, and date-specific holiday/exception overrides.
- **SlotHold**: Represents a temporary 10-minute hold reservation. Attributes include offering ID, mentor ID, mentee ID, slot start timestamp, slot end timestamp, expiration timestamp, and hold status (active, expired, converted).
- **SessionBooking**: Represents a scheduled or completed mentorship session. Attributes include booking code, mentee ID, mentor ID, offering ID, scheduled start/end UTC timestamps, snapshotted price, snapshotted cancellation policy, meeting URL, fallback meeting URL, status (confirmed, in_progress, completed, cancelled, disputed), and payment reference.
- **AttendanceRecord**: Logs participation timestamps. Attributes include session ID, user ID, role (mentee/mentor), join timestamp, and leave timestamp.
- **SessionNote & ActionItem**: Post-session deliverable. Attributes include session ID, mentor notes summary, list of action items with completion checkboxes, and mentee progress timestamps.
- **Review**: User evaluation of completed session. Attributes include session ID, mentee ID, mentor ID, star rating (1–5), written review text, mentor response text, and publication status.
- **QuestionThread**: Asynchronous short Q&A. Attributes include mentee ID, mentor ID, question text, voice note audio URI, status (pending, answered, declined, refunded), 72-hour deadline timestamp, and answer text/audio URI.
- **OfficeHour**: Group mentoring event. Attributes include mentor ID, topic, start/end timestamps, seat capacity, booked seat count, price per seat, and submitted questions queue.
- **DisputeRecord**: Investigation case for unresolved session issues. Attributes include session ID, complainant ID, reason, evidence notes, status (open, resolved_refund, resolved_payout), and resolution timestamp.
- **PayoutRecord**: Financial settlement record. Attributes include mentor ID, total gross amount, platform commission, net payout amount, Sheba identifier, batch payout ID, and settlement status.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can search, filter, and view matching mentor profiles with live converted availability in under 3 seconds.
- **SC-002**: Slot reservations are guaranteed conflict-free: 0% concurrent double-booking occurrences under heavy traffic.
- **SC-003**: 100% of paid bookings hold funds in escrow until session delivery is verified; zero pre-session disbursements occur.
- **SC-004**: Users complete the entire booking and preparation flow in under 4 minutes.
- **SC-005**: 100% of expired slot holds (exceeding 10 minutes) and unanswered questions (exceeding 72 hours) are automatically released or refunded without administrative intervention.
- **SC-006**: Session attendance is recorded with second-level precision, accurately identifying 100% of no-show scenarios within 15 minutes of scheduled start.
- **SC-007**: 100% of pre-session resume uploads are automatically purged within 7 days of session completion.
- **SC-008**: Web interface achieves 100% compliance across all 3 themes (`day`, `night`, `dark-blue`), RTL/LTR layout transitions, and zero visual flashing on initial load.
- **SC-009**: All UI text is loaded from JSON dictionaries with 0 hardcoded strings across Persian and English locales.
- **SC-010**: All four MCP tools return valid responses within 1 second for standard query payloads.

---

## Assumptions

- **Target Audience & Environment**: Users reside primarily in Iran or are Iranian professionals living abroad; network conditions may be intermittent, requiring domestic video fallback and offline font packaging.
- **Payment & Currency**: All monetary transactions within the domestic Iranian market are denominated in Toman (IRR / 10), executed via Core billing and settled to verified Iranian Sheba accounts.
- **Identity & Authentication**: User identity is managed by Resana Core OIDC ("Sign in with Resana"), supplying verified user identifiers and phone/email claims.
- **Meeting Infrastructure**: In the MVP, video calls utilize third-party meeting links (Google Meet as primary, Skyroom as domestic fallback) with automated attendance logging on the Tajrobe session page.
- **Communication Channels**: Reminders (T−24h, T−1h) and status notifications are delivered via Core `comms` over SMS and Bale messengers.
- **Age Requirement**: All participants (mentees and mentors) are at least 18 years of age.
- **Scope Boundaries**: Long-term monthly subscription bundles, internal self-hosted WebRTC video rooms, foreign-currency payments, and AI voice analysis are deferred to post-MVP roadmap phases.
