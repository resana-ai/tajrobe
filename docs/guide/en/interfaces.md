# Tajrobe · Interfaces

[Introduction](index.md) · [Features](features.md) · [AI agents](agents.md) · **Interfaces** · [Deployment](deployment.md) · [فارسی](../fa/interfaces.md)

Bring a Masir skill gap to the session. Write the agreed practice task in your plan and decide which results you want to show in Vitrin.

<p align="center"><img src="../figures/connections.svg" alt="Service handoff and event delivery" width="496"></p>

Use the service base URL and audience-bound token for the target environment. Substitute identifiers from an authorized record. Inspect parameters, request fields and response types in the interactive reference before sending a request.

[Interactive reference](../../../apps/web/public/reference/index.html) · [Connections](../../explore.html?lang=en#connections) · [Filter tools](../../explore.html?lang=en#tools)

## Declared scopes

A dash means the public entry does not assert that flag. Verify effective permissions for the current session.

| Scope | Purpose | Assistant | Staff only |
| --- | --- | --- | --- |
| `tajrobe.mentors:read` | Find mentors and open times | Yes | — |
| `tajrobe.bookings:read` | See your sessions | Yes | — |
| `tajrobe.bookings:write` | Book, move and cancel sessions | Yes | — |
| `tajrobe.questions:read` | Read your questions and answers | Yes | — |
| `tajrobe.questions:write` | Ask a mentor a question | Yes | — |
| `tajrobe.sessions:read` | Read session notes | Yes | — |
| `tajrobe.sessions:write` | Update session notes and attendance | Yes | — |
| `tajrobe.reviews:write` | Review a mentor | Yes | — |
| `tajrobe.safety:write` | Report a problem | Yes | — |
| `tajrobe.mentor:read` | See your mentor profile | Yes | — |
| `tajrobe.mentor:write` | Manage your mentor profile and hours | Yes | — |
| `tajrobe.ops:read` | See trust and safety reports | — | Yes |
| `tajrobe.ops:write` | Decide on trust and safety reports | — | Yes |

## MCP tools

<p align="center"><img src="../figures/tools.svg" alt="Workflow, tools and verification" width="496"></p>

Each row names a tool and its declared class. Read the tool policy and approval steps before a change.

| Tool | Class | Activation indicated in the reference |
| --- | --- | --- |
| `tajrobe.complete_session` | `critical` | No |
| `tajrobe.decide_dispute` | `critical` | No |
| `tajrobe.decide_report` | `critical` | No |
| `tajrobe.delete_my_data` | `critical` | No |
| `tajrobe.export_my_data` | `critical` | No |
| `tajrobe.join_session` | `critical` | No |
| `tajrobe.record_transfer` | `critical` | No |
| `tajrobe.report_no_show` | `critical` | No |
| `tajrobe.accept_session_time` | `outward` | No |
| `tajrobe.answer_question` | `outward` | No |
| `tajrobe.archive_offering` | `outward` | No |
| `tajrobe.ask_group_question` | `outward` | No |
| `tajrobe.ask_question` | `outward` | No |
| `tajrobe.become_mentor` | `outward` | No |
| `tajrobe.book_session` | `outward` | No |
| `tajrobe.cancel_group_session` | `outward` | No |
| `tajrobe.cancel_session` | `outward` | No |
| `tajrobe.create_group_session` | `outward` | No |
| `tajrobe.create_offering` | `outward` | No |
| `tajrobe.decline_question` | `outward` | No |
| `tajrobe.decline_session_times` | `outward` | No |
| `tajrobe.join_group_session` | `outward` | No |
| `tajrobe.leave_group_session` | `outward` | No |
| `tajrobe.mark_group_question_answered` | `outward` | No |
| `tajrobe.open_session_dispute` | `outward` | No |
| `tajrobe.prepare_session` | `outward` | No |
| `tajrobe.propose_session_times` | `outward` | No |
| `tajrobe.report_connection_problem` | `outward` | No |
| `tajrobe.report_person` | `outward` | No |
| `tajrobe.review_session` | `outward` | No |
| `tajrobe.save_session_notes` | `outward` | No |
| `tajrobe.set_mentor_hours` | `outward` | No |
| `tajrobe.set_session_meeting_link` | `outward` | No |
| `tajrobe.update_mentor_profile` | `outward` | No |
| `tajrobe.update_offering` | `outward` | No |
| `tajrobe.draft_session_notes` | `read` | No |
| `tajrobe.find_mentors` | `read` | No |
| `tajrobe.get_group_session` | `read` | No |
| `tajrobe.get_mentor` | `read` | No |
| `tajrobe.get_mentor_reviews` | `read` | No |
| `tajrobe.get_mentor_slots` | `read` | No |
| `tajrobe.get_my_account` | `read` | No |
| `tajrobe.get_my_group_seat` | `read` | No |
| `tajrobe.get_my_mentor_hours` | `read` | No |
| `tajrobe.get_my_mentor_profile` | `read` | No |
| `tajrobe.get_question` | `read` | No |
| `tajrobe.get_session` | `read` | No |
| `tajrobe.get_session_attendance` | `read` | No |
| `tajrobe.get_session_notes` | `read` | No |
| `tajrobe.get_session_review` | `read` | No |
| `tajrobe.is_waiting_for_mentor` | `read` | No |
| `tajrobe.list_group_sessions` | `read` | No |
| `tajrobe.list_my_earnings` | `read` | No |
| `tajrobe.list_my_questions` | `read` | No |
| `tajrobe.list_my_sessions` | `read` | No |
| `tajrobe.list_session_disputes` | `read` | No |
| `tajrobe.list_staff_disputes` | `read` | No |
| `tajrobe.list_staff_payouts` | `read` | No |
| `tajrobe.list_staff_refunds` | `read` | No |
| `tajrobe.list_staff_reports` | `read` | No |
| `tajrobe.match_mentors` | `read` | No |
| `tajrobe.search_records` | `read` | No |
| `tajrobe.suggest_session_questions` | `read` | No |
| `tajrobe.check_session_task` | `write` | No |
| `tajrobe.stop_waiting_for_mentor` | `write` | No |
| `tajrobe.unblock_mentor` | `write` | No |
| `tajrobe.wait_for_mentor` | `write` | No |

## Events

| Direction | Published contract names |
| --- | --- |
| Publishes | `tajrobe.session.booked`, `tajrobe.session.completed`, `tajrobe.session.cancelled`, `tajrobe.session.no_show`, `tajrobe.review.published`, `tajrobe.question.answered` |
| Consumes | `core.dsr.requested`, `core.user.deleted`, `core.invoice.paid` |
| Webhooks | — |

Match the event identifier to the receiving record before replaying a delivery. Confirm the connection separately for this installation.

## HTTP operations

| Method | Path | Operation |
| --- | --- | --- |
| `GET` | `/healthz` | Health |
| `GET` | `/readyz` | Ready |
| `DELETE` | `/v1/blocks/{mentor_id}` | Unblock |
| `GET` | `/v1/blocks/{mentor_id}` | My Block |
| `GET` | `/v1/bookings` | List Bookings |
| `POST` | `/v1/bookings` | Create Booking |
| `POST` | `/v1/bookings/search` | Search My Bookings |
| `GET` | `/v1/bookings/{booking_id}` | Get Booking Detail |
| `POST` | `/v1/bookings/{booking_id}/accept-reschedule` | Accept Time |
| `GET` | `/v1/bookings/{booking_id}/attendance` | Get Attendance |
| `POST` | `/v1/bookings/{booking_id}/cancel` | Cancel Booking |
| `POST` | `/v1/bookings/{booking_id}/complete` | Complete Session |
| `POST` | `/v1/bookings/{booking_id}/connection-problem` | Connection Problem |
| `POST` | `/v1/bookings/{booking_id}/decline-reschedule` | Decline Times |
| `POST` | `/v1/bookings/{booking_id}/dispute` | Open Dispute |
| `GET` | `/v1/bookings/{booking_id}/disputes` | List Disputes |
| `GET` | `/v1/bookings/{booking_id}/files/{file_id}` | Open Attached File |
| `POST` | `/v1/bookings/{booking_id}/join` | Join Session |
| `PUT` | `/v1/bookings/{booking_id}/meeting-link` | Set Meeting Link |
| `POST` | `/v1/bookings/{booking_id}/no-show` | Report No Show |
| `GET` | `/v1/bookings/{booking_id}/notes` | Get Session Notes |
| `POST` | `/v1/bookings/{booking_id}/notes` | Save Session Notes |
| `PATCH` | `/v1/bookings/{booking_id}/notes/action-items` | Tick Action Item |
| `POST` | `/v1/bookings/{booking_id}/notes/draft` | Draft Session Notes |
| `PUT` | `/v1/bookings/{booking_id}/preparation` | Prepare Session |
| `POST` | `/v1/bookings/{booking_id}/preparation/draft` | Draft Preparation |
| `POST` | `/v1/bookings/{booking_id}/propose-reschedule` | Propose Times |
| `POST` | `/v1/bookings/{booking_id}/receipt` | Reconcile Receipt |
| `GET` | `/v1/bookings/{booking_id}/review` | Get Review |
| `POST` | `/v1/bookings/{booking_id}/review` | Create Review |
| `GET` | `/v1/calendar.ics` | Follow Calendar |
| `POST` | `/v1/files` | Upload File |
| `GET` | `/v1/health` | Health |
| `POST` | `/v1/holds` | Create Slot Hold |
| `GET` | `/v1/holds/{hold_id}` | Get Held Time |
| `DELETE` | `/v1/me` | Delete My Data |
| `GET` | `/v1/me` | Get Me |
| `GET` | `/v1/me/calendar` | Get My Calendar Link |
| `GET` | `/v1/me/calendar.ics` | Download My Calendar |
| `GET` | `/v1/me/export` | Export My Data |
| `GET` | `/v1/mentors` | Search Mentors |
| `GET` | `/v1/mentors/favourites` | My Favourite Mentors |
| `POST` | `/v1/mentors/guided-match` | Guided Match |
| `GET` | `/v1/mentors/me` | Get My Mentor Profile |
| `POST` | `/v1/mentors/me` | Apply Or Create Mentor |
| `PUT` | `/v1/mentors/me` | Update My Mentor Profile |
| `GET` | `/v1/mentors/me/availability` | Get My Availability |
| `PUT` | `/v1/mentors/me/availability` | Update My Availability |
| `GET` | `/v1/mentors/me/calendar.ics` | Get My Calendar Feed |
| `POST` | `/v1/mentors/me/confirm-email` | Confirm Work Email Verification |
| `GET` | `/v1/mentors/me/earnings` | List My Earnings |
| `POST` | `/v1/mentors/me/verify-email` | Request Work Email Verification |
| `GET` | `/v1/mentors/{mentor_id}` | Get Mentor Profile |
| `GET` | `/v1/mentors/{mentor_id}/availability` | Get Mentor Availability |
| `GET` | `/v1/mentors/{mentor_id}/calendar.ics` | Get Public Tokenized Calendar Feed |
| `DELETE` | `/v1/mentors/{mentor_id}/favourite` | Let Mentor Go |
| `PUT` | `/v1/mentors/{mentor_id}/favourite` | Keep Mentor |
| `GET` | `/v1/mentors/{mentor_id}/reviews` | Get Mentor Reviews |
| `DELETE` | `/v1/mentors/{mentor_id}/waiting` | Stop Waiting |
| `GET` | `/v1/mentors/{mentor_id}/waiting` | Am I Waiting |
| `PUT` | `/v1/mentors/{mentor_id}/waiting` | Wait For Times |
| `POST` | `/v1/offerings` | Create Offering |
| `DELETE` | `/v1/offerings/{offering_id}` | Delete Offering |
| `PUT` | `/v1/offerings/{offering_id}` | Update Offering |
| `GET` | `/v1/office-hours` | List Office Hours |
| `POST` | `/v1/office-hours` | Create Office Hour |
| `GET` | `/v1/office-hours/{office_hour_id}` | Get Office Hour |
| `POST` | `/v1/office-hours/{office_hour_id}/cancel` | Cancel Office Hour |
| `POST` | `/v1/office-hours/{office_hour_id}/questions` | Submit Question |
| `PATCH` | `/v1/office-hours/{office_hour_id}/questions/{question_id}` | Mark Question |
| `POST` | `/v1/office-hours/{office_hour_id}/register` | Register Seat |
| `DELETE` | `/v1/office-hours/{office_hour_id}/seat` | Cancel Seat |
| `GET` | `/v1/office-hours/{office_hour_id}/seat` | Get My Seat |
| `GET` | `/v1/ops/disputes` | Ops Disputes |
| `POST` | `/v1/ops/disputes/{id_}/decide` | Decide Dispute |
| `GET` | `/v1/ops/payouts` | Ops Payouts |
| `GET` | `/v1/ops/refunds` | Ops Refunds |
| `GET` | `/v1/ops/reports` | Ops Reports |
| `POST` | `/v1/ops/reports/{id_}/decide` | Decide Report |
| `POST` | `/v1/ops/{kind}/{id_}/sent` | Record Transfer |
| `GET` | `/v1/questions` | List Questions |
| `POST` | `/v1/questions` | Ask |
| `POST` | `/v1/questions/search` | Search My Questions |
| `GET` | `/v1/questions/{question_id}` | Get Question |
| `POST` | `/v1/questions/{question_id}/answer` | Answer |
| `GET` | `/v1/questions/{question_id}/audio/{part}` | Open Recording |
| `POST` | `/v1/questions/{question_id}/decline` | Decline |
| `POST` | `/v1/reports` | Report Person |

[Introduction](index.md) · [Features](features.md) · [AI agents](agents.md) · **Interfaces** · [Deployment](deployment.md)
