# تجربه · رابط‌ها

[معرفی](index.md) · [امکانات](features.md) · [دستیار و عامل‌ها](agents.md) · **رابط‌ها** · [راه‌اندازی](deployment.md) · [English](../en/interfaces.md)

یک فاصلهٔ مهارتی از مسیر را به جلسه بیاورید. تمرین توافق‌شده را در برنامه ثبت کنید و نتیجه‌هایی را که می‌خواهید در ویترین نشان دهید انتخاب کنید.

<p align="center"><img src="../figures/connections.svg" alt="اتصال و تبادل رویداد" width="496"></p>

برای هر درخواست از نشانی سرویس همان محیط و توکن مختص مخاطب آن استفاده کنید. الگوی مسیر را با شناسهٔ پروندهٔ مجاز پر کنید. روش، پارامترها و پاسخ را در مرجع تعاملی بخوانید.

[مرجع تعاملی](../../../apps/web/public/reference/index.html) · [اتصال‌ها](../../explore.html?lang=fa#connections) · [فیلتر ابزارها](../../explore.html?lang=fa#tools)

## دامنه‌های دسترسی

خط تیره یعنی این ویژگی در شرح عمومی آن دامنه ثبت نشده است. مجوز مؤثر را در نشست جاری بررسی کنید.

| دامنه | کاربرد | دستیار | فقط کارکنان |
| --- | --- | --- | --- |
| `tajrobe.mentors:read` | پیدا کردن منتور و زمان‌های آزاد | بله | — |
| `tajrobe.bookings:read` | دیدن جلسه‌های شما | بله | — |
| `tajrobe.bookings:write` | رزرو، جابه‌جایی و لغو جلسه | بله | — |
| `tajrobe.questions:read` | خواندن سؤال‌ها و جواب‌ها | بله | — |
| `tajrobe.questions:write` | سؤال پرسیدن از منتور | بله | — |
| `tajrobe.sessions:read` | خواندن یادداشت جلسه | بله | — |
| `tajrobe.sessions:write` | ثبت یادداشت و حضور | بله | — |
| `tajrobe.reviews:write` | ثبت نظر دربارهٔ منتور | بله | — |
| `tajrobe.safety:write` | گزارش مشکل | بله | — |
| `tajrobe.mentor:read` | دیدن پروفایل منتوری شما | بله | — |
| `tajrobe.mentor:write` | مدیریت پروفایل و زمان‌های منتوری | بله | — |
| `tajrobe.ops:read` | دیدن گزارش‌های ایمنی | — | بله |
| `tajrobe.ops:write` | تصمیم دربارهٔ گزارش‌های ایمنی | — | بله |

## ابزارهای MCP

<p align="center"><img src="../figures/tools.svg" alt="گردش کار و ابزارها" width="496"></p>

ردیف‌ها کلاس هر ابزار را نشان می‌دهند. برای هر تغییر ابتدا سیاست همان ابزار و مراحل تأیید را بخوانید.

| ابزار | نوع | نیاز به فعال‌سازی در مرجع |
| --- | --- | --- |
| `tajrobe.complete_session` | `critical` | خیر |
| `tajrobe.decide_dispute` | `critical` | خیر |
| `tajrobe.decide_report` | `critical` | خیر |
| `tajrobe.delete_my_data` | `critical` | خیر |
| `tajrobe.export_my_data` | `critical` | خیر |
| `tajrobe.join_session` | `critical` | خیر |
| `tajrobe.record_transfer` | `critical` | خیر |
| `tajrobe.report_no_show` | `critical` | خیر |
| `tajrobe.accept_session_time` | `outward` | خیر |
| `tajrobe.answer_question` | `outward` | خیر |
| `tajrobe.archive_offering` | `outward` | خیر |
| `tajrobe.ask_group_question` | `outward` | خیر |
| `tajrobe.ask_question` | `outward` | خیر |
| `tajrobe.become_mentor` | `outward` | خیر |
| `tajrobe.book_session` | `outward` | خیر |
| `tajrobe.cancel_group_session` | `outward` | خیر |
| `tajrobe.cancel_session` | `outward` | خیر |
| `tajrobe.create_group_session` | `outward` | خیر |
| `tajrobe.create_offering` | `outward` | خیر |
| `tajrobe.decline_question` | `outward` | خیر |
| `tajrobe.decline_session_times` | `outward` | خیر |
| `tajrobe.join_group_session` | `outward` | خیر |
| `tajrobe.leave_group_session` | `outward` | خیر |
| `tajrobe.mark_group_question_answered` | `outward` | خیر |
| `tajrobe.open_session_dispute` | `outward` | خیر |
| `tajrobe.prepare_session` | `outward` | خیر |
| `tajrobe.propose_session_times` | `outward` | خیر |
| `tajrobe.report_connection_problem` | `outward` | خیر |
| `tajrobe.report_person` | `outward` | خیر |
| `tajrobe.review_session` | `outward` | خیر |
| `tajrobe.save_session_notes` | `outward` | خیر |
| `tajrobe.set_mentor_hours` | `outward` | خیر |
| `tajrobe.set_session_meeting_link` | `outward` | خیر |
| `tajrobe.update_mentor_profile` | `outward` | خیر |
| `tajrobe.update_offering` | `outward` | خیر |
| `tajrobe.draft_session_notes` | `read` | خیر |
| `tajrobe.find_mentors` | `read` | خیر |
| `tajrobe.get_group_session` | `read` | خیر |
| `tajrobe.get_mentor` | `read` | خیر |
| `tajrobe.get_mentor_reviews` | `read` | خیر |
| `tajrobe.get_mentor_slots` | `read` | خیر |
| `tajrobe.get_my_account` | `read` | خیر |
| `tajrobe.get_my_group_seat` | `read` | خیر |
| `tajrobe.get_my_mentor_hours` | `read` | خیر |
| `tajrobe.get_my_mentor_profile` | `read` | خیر |
| `tajrobe.get_question` | `read` | خیر |
| `tajrobe.get_session` | `read` | خیر |
| `tajrobe.get_session_attendance` | `read` | خیر |
| `tajrobe.get_session_notes` | `read` | خیر |
| `tajrobe.get_session_review` | `read` | خیر |
| `tajrobe.is_waiting_for_mentor` | `read` | خیر |
| `tajrobe.list_group_sessions` | `read` | خیر |
| `tajrobe.list_my_earnings` | `read` | خیر |
| `tajrobe.list_my_questions` | `read` | خیر |
| `tajrobe.list_my_sessions` | `read` | خیر |
| `tajrobe.list_session_disputes` | `read` | خیر |
| `tajrobe.list_staff_disputes` | `read` | خیر |
| `tajrobe.list_staff_payouts` | `read` | خیر |
| `tajrobe.list_staff_refunds` | `read` | خیر |
| `tajrobe.list_staff_reports` | `read` | خیر |
| `tajrobe.match_mentors` | `read` | خیر |
| `tajrobe.search_records` | `read` | خیر |
| `tajrobe.suggest_session_questions` | `read` | خیر |
| `tajrobe.check_session_task` | `write` | خیر |
| `tajrobe.stop_waiting_for_mentor` | `write` | خیر |
| `tajrobe.unblock_mentor` | `write` | خیر |
| `tajrobe.wait_for_mentor` | `write` | خیر |

## رویدادها

| مسیر | نام‌های ثبت‌شده |
| --- | --- |
| انتشار | `tajrobe.session.booked`, `tajrobe.session.completed`, `tajrobe.session.cancelled`, `tajrobe.session.no_show`, `tajrobe.review.published`, `tajrobe.question.answered` |
| مصرف | `core.dsr.requested`, `core.user.deleted`, `core.invoice.paid` |
| وب‌هوک | — |

پیش از تکرار تحویل، شناسهٔ رویداد و وضعیت مقصد را با هم ببینید. مشخصات یک رویداد به معنای وجود اتصال فعال در محیط شما نیست.

## عملیات HTTP

| روش | مسیر | عنوان در قرارداد |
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

[معرفی](index.md) · [امکانات](features.md) · [دستیار و عامل‌ها](agents.md) · **رابط‌ها** · [راه‌اندازی](deployment.md)
