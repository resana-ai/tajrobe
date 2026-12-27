# What the assistant can do in Tajrobe

Printed by `python -m tajrobe_api.mcp.actions` from `apps/api/src/tajrobe_api/mcp/actions.py`; do not edit it here.

- `read` looks, `write` changes only the person's own list and can be undone. Core's policy can stop both kinds of change.
- `outward`: another person sees it, or it may cost money. An agent gets `pending_approval` until the person agrees in Resana.
- `critical`: the tool does nothing. It answers with the page and what to fill in there, and the person presses the button.

| Action of the API | Tool | Class | Page |
|---|---|---|---|
| `GET /v1/me` | `get_my_account` | read | `/account` |
| `GET /v1/me/calendar` | none: the private calendar address is a key: it is shown on /account only | | |
| `GET /v1/me/calendar.ics` | none: only the account holder can download the calendar | | |
| `GET /v1/calendar.ics` | none: read by calendar apps with the private address | | |
| `GET /v1/mentors/me` | `get_my_mentor_profile` | read | `/mentor` |
| `POST /v1/mentors/me` | `become_mentor` | outward | `/mentor` |
| `PUT /v1/mentors/me` | `update_mentor_profile` | outward | `/mentor` |
| `POST /v1/mentors/me/verify-email` | none: proof of a work address: the code goes to the person, who types it on /mentor | | |
| `POST /v1/mentors/me/confirm-email` | none: a one-time code: only the person types it, on /mentor | | |
| `POST /v1/offerings` | `create_offering` | outward | `/mentor/offerings` |
| `PUT /v1/offerings/{offering_id}` | `update_offering` | outward | `/mentor/offerings` |
| `DELETE /v1/offerings/{offering_id}` | `archive_offering` | outward | `/mentor/offerings` |
| `GET /v1/mentors/me/earnings` | `list_my_earnings` | read | `/earnings` |
| `GET /v1/mentors/me/availability` | `get_my_mentor_hours` | read | `/mentor/availability` |
| `PUT /v1/mentors/me/availability` | `set_mentor_hours` | outward | `/mentor/availability` |
| `GET /v1/mentors/me/calendar.ics` | none: read by calendar apps with the private address | | |
| `GET /v1/mentors/{mentor_id}/calendar.ics` | none: read by calendar apps with the private address | | |
| `GET /v1/mentors` | `find_mentors` | read | |
| `POST /v1/mentors/guided-match` | `match_mentors` | read | `/mentors` |
| `GET /v1/mentors/favourites` | none: a private list of the pages, on /mentors/favourites | | |
| `GET /v1/mentors/{mentor_id}` | `get_mentor` | read | `/mentors/{mentor_id}` |
| `GET /v1/mentors/{mentor_id}/availability` | `get_mentor_slots` | read | |
| `PUT /v1/mentors/{mentor_id}/favourite` | none: a private list of the pages: the heart on a mentor's card | | |
| `DELETE /v1/mentors/{mentor_id}/favourite` | none: a private list of the pages: the heart on a mentor's card | | |
| `GET /v1/mentors/{mentor_id}/waiting` | `is_waiting_for_mentor` | read | `/mentors/{mentor_id}` |
| `PUT /v1/mentors/{mentor_id}/waiting` | `wait_for_mentor` | write | `/mentors/{mentor_id}` |
| `DELETE /v1/mentors/{mentor_id}/waiting` | `stop_waiting_for_mentor` | write | `/mentors/{mentor_id}` |
| `GET /v1/mentors/{mentor_id}/reviews` | `get_mentor_reviews` | read | `/mentors/{mentor_id}` |
| `POST /v1/holds` | `book_session` | outward | |
| `GET /v1/holds/{hold_id}` | `book_session` | outward | |
| `POST /v1/bookings` | `book_session` | outward | |
| `GET /v1/bookings` | `list_my_sessions` | read | |
| `POST /v1/bookings/search` | `search_records` | read | |
| `GET /v1/bookings/{booking_id}` | `get_session` | read | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/receipt` | none: only the payer checks the private receipt on the session page | | |
| `GET /v1/bookings/{booking_id}/files/{file_id}` | none: a signed file address: the file opens on the session's page | | |
| `POST /v1/bookings/{booking_id}/cancel` | `cancel_session` | outward | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/propose-reschedule` | `propose_session_times` | outward | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/accept-reschedule` | `accept_session_time` | outward | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/decline-reschedule` | `decline_session_times` | outward | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/connection-problem` | `report_connection_problem` | outward | `/sessions/{session_id}` |
| `PUT /v1/bookings/{booking_id}/preparation` | `prepare_session` | outward | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/preparation/draft` | `suggest_session_questions` | read | `/sessions/{session_id}` |
| `PUT /v1/bookings/{booking_id}/meeting-link` | `set_session_meeting_link` | outward | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/join` | `join_session` | critical | `/sessions/{session_id}` |
| `GET /v1/bookings/{booking_id}/attendance` | `get_session_attendance` | read | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/no-show` | `report_no_show` | critical | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/complete` | `complete_session` | critical | `/sessions/{session_id}` |
| `GET /v1/bookings/{booking_id}/notes` | `get_session_notes` | read | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/notes` | `save_session_notes` | outward | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/notes/draft` | `draft_session_notes` | read | `/sessions/{session_id}` |
| `PATCH /v1/bookings/{booking_id}/notes/action-items` | `check_session_task` | write | `/sessions/{session_id}` |
| `GET /v1/bookings/{booking_id}/review` | `get_session_review` | read | `/sessions/{session_id}` |
| `POST /v1/bookings/{booking_id}/review` | `review_session` | outward | `/sessions/{session_id}` |
| `POST /v1/files` | none: raw file bytes: the person adds a file or recording on the page | | |
| `POST /v1/questions` | `ask_question` | outward | |
| `GET /v1/questions` | `list_my_questions` | read | `/questions` |
| `POST /v1/questions/search` | `search_records` | read | |
| `GET /v1/questions/{question_id}` | `get_question` | read | `/questions/{question_id}` |
| `GET /v1/questions/{question_id}/audio/{part}` | none: a signed file address: the recording plays on the question's page | | |
| `POST /v1/questions/{question_id}/answer` | `answer_question` | outward | `/questions/{question_id}` |
| `POST /v1/questions/{question_id}/decline` | `decline_question` | outward | `/questions/{question_id}` |
| `POST /v1/office-hours` | `create_group_session` | outward | `/office-hours/{group_session_id}` |
| `GET /v1/office-hours` | `list_group_sessions` | read | `/office-hours` |
| `GET /v1/office-hours/{office_hour_id}` | `get_group_session` | read | `/office-hours/{group_session_id}` |
| `GET /v1/office-hours/{office_hour_id}/seat` | `get_my_group_seat` | read | `/office-hours/{group_session_id}` |
| `POST /v1/office-hours/{office_hour_id}/register` | `join_group_session` | outward | `/office-hours/{group_session_id}` |
| `DELETE /v1/office-hours/{office_hour_id}/seat` | `leave_group_session` | outward | `/office-hours/{group_session_id}` |
| `POST /v1/office-hours/{office_hour_id}/cancel` | `cancel_group_session` | outward | `/office-hours/{group_session_id}` |
| `POST /v1/office-hours/{office_hour_id}/questions` | `ask_group_question` | outward | `/office-hours/{group_session_id}` |
| `PATCH /v1/office-hours/{office_hour_id}/questions/{question_id}` | `mark_group_question_answered` | outward | `/office-hours/{group_session_id}` |
| `POST /v1/bookings/{booking_id}/dispute` | `open_session_dispute` | outward | `/sessions/{session_id}` |
| `GET /v1/bookings/{booking_id}/disputes` | `list_session_disputes` | read | `/sessions/{session_id}` |
| `POST /v1/reports` | `report_person` | outward | `/account` |
| `GET /v1/blocks/{mentor_id}` | none: only the signed-in person sees their own block status on the mentor's profile | | |
| `DELETE /v1/blocks/{mentor_id}` | `unblock_mentor` | write | `/mentors/{mentor_id}` |
| `GET /v1/me/export` | `export_my_data` | critical | `/account` |
| `DELETE /v1/me` | `delete_my_data` | critical | `/account` |
| `GET /v1/ops/disputes` | `list_staff_disputes` | read | `/console` |
| `POST /v1/ops/disputes/{id_}/decide` | `decide_dispute` | critical | `/console` |
| `GET /v1/ops/reports` | `list_staff_reports` | read | `/console` |
| `POST /v1/ops/reports/{id_}/decide` | `decide_report` | critical | `/console` |
| `GET /v1/ops/payouts` | `list_staff_payouts` | read | `/console` |
| `GET /v1/ops/refunds` | `list_staff_refunds` | read | `/console` |
| `POST /v1/ops/{kind}/{id_}/sent` | `record_transfer` | critical | `/console` |
