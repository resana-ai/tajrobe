# Tajrobe · Features

[Introduction](index.md) · **Features** · [AI agents](agents.md) · [Interfaces](interfaces.md) · [Deployment](deployment.md) · [فارسی](../fa/features.md)

Find a mentor who has led a transition into your target role. Compare available slots in your time zone, review the session conditions and prepare one example to discuss.

<p align="center"><img src="../figures/features.svg" alt="First task, feature index and AI assistant" width="496"></p>

| Guide | Before you start |
| --- | --- |
| [Find the right mentor](features.md#topic-find-mentor) | You can look around without an account. To get suggestions or book, sign in with Resana. |
| [Book a session](features.md#topic-book-session) | Sign in first. A paid session is paid from a workspace in Resana where Tajrobe is switched on; a free session needs none. |
| [Get ready for a session](features.md#topic-prepare-session) | You need a booked session that has not started. |
| [Join and finish a session](features.md#topic-join-session) | The meeting opens 15 minutes before the start. Join from the session's page, because that is what marks you as present. |
| [Cancel and get your money back](features.md#topic-cancel-refund) | Check how long is left until the session starts; the refund depends on it. |
| [Ask one short question](features.md#topic-ask-question) | Choose a mentor who takes short questions; their page shows Ask a question. |
| [Take a seat in a group session](features.md#topic-group-session) | Group sessions have one mentor and up to 20 people. Sign in to take a seat. |
| [Become a mentor](features.md#topic-become-mentor) | Have a short description of your work ready, and a Sheba number if you want to be paid. |
| [Manage your hours and earnings](features.md#topic-mentor-hours-earnings) | You need a mentor profile. |
| [Your data, your calendar and safety](features.md#topic-privacy-safety) | You need to be signed in. |

![Tajrobe](../../images/workspace.png)

Tajrobe keeps availability, bookings and session status. Confirm the time and payment state before joining. A proposed time on its own does not reserve a seat.

<a id="topic-find-mentor"></a>

## Find the right mentor

<p align="center"><img src="../figures/guide-find-mentor.svg" alt="Find the right mentor" width="496"></p>

You can look around without an account. To get suggestions or book, sign in with Resana.

### Steps

1. Open Mentors and search by topic, skill or name.
2. To save time, open Help me choose, say what you want help with and the most you want to pay, and press Suggest mentors.

### Worked example

Mina has a design interview next week and wants feedback on one portfolio project. In Help me choose she describes that goal and sets the most she can spend.

Read the reasons beside the suggestions. Open a mentor who reviews portfolios and check for an available time before the interview.

### Check the result

You get up to five mentors, each with a reason. If nobody fits, use another word or raise the budget. On a mentor's page, Tell me when times open sends you one message when new times appear.

> **Field note**
>
> If you found the right mentor but see no times, request an availability alert on that profile. The alert doesn’t reserve a session.

### Related API operations and tools

- [`POST /v1/mentors/guided-match`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Fmentors%2Fguided-match)
- [`GET /v1/mentors/{mentor_id}`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Fmentors%2F%7Bmentor_id%7D)
- [`GET /v1/mentors/{mentor_id}/availability`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Fmentors%2F%7Bmentor_id%7D%2Favailability)
- [`tajrobe.match_mentors`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.match_mentors)
- [`tajrobe.get_mentor_slots`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.get_mentor_slots)

[Interactive chapter](../../explore.html?lang=en#guide/find-mentor) · [All features](features.md)

<a id="topic-book-session"></a>

## Book a session

<p align="center"><img src="../figures/guide-book-session.svg" alt="Book a session" width="496"></p>

Sign in first. A paid session is paid from a workspace in Resana where Tajrobe is switched on; a free session needs none.

### Steps

1. On the mentor's page choose a session, open See open times and press Keep this time.
2. The time is yours for ten minutes.
3. Write what you want from the session, add up to five files if they help, and press Continue to payment or Book for free.

### Worked example

Sam chooses a free 30-minute session on Tuesday to practice explaining a career change. He holds the time, enters that goal and completes the free booking.

Look for the Tuesday session under Sessions. If only the ten-minute hold was created and expired, check availability again before making other plans.

### Check the result

The session appears under Sessions. A paid session is confirmed when Resana confirms the payment, which can take a minute. If the ten minutes run out, choose a time again; nothing was charged.

> **Field note**
>
> If checkout appears to stall after payment, open Sessions and check the booking status before paying again.

### Related API operations and tools

- [`POST /v1/holds`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Fholds)
- [`POST /v1/bookings`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Fbookings)
- [`GET /v1/bookings`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Fbookings)
- [`tajrobe.book_session`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=outward+tajrobe.book_session)
- [`tajrobe.list_my_sessions`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.list_my_sessions)

[Interactive chapter](../../explore.html?lang=en#guide/book-session) · [All features](features.md)

<a id="topic-prepare-session"></a>

## Get ready for a session

<p align="center"><img src="../figures/guide-prepare-session.svg" alt="Get ready for a session" width="496"></p>

You need a booked session that has not started.

### Steps

1. Open the session and fill in Get ready: where you are now, and up to seven questions, the most important first.
2. Suggest questions with AI adds ideas made from your goal; keep the ones you like and save.

### Worked example

Before her portfolio review, Mina writes that her redesign is live but she has no usage figures yet. She puts “How can I show what changed?” first in her list of questions.

Save the preparation and reopen the session. The first question should still cover the redesign. Remove any suggested question about figures she does not have.

### Check the result

The mentor reads it before the session, and you can change it until the start. Suggested questions reach the mentor only after you save.

> **Field note**
>
> If a question you chose is missing, reopen your preparation notes and make sure it was saved among your seven questions before the session starts.

### Related API operations and tools

- [`GET /v1/bookings/{booking_id}`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Fbookings%2F%7Bbooking_id%7D)
- [`POST /v1/bookings/{booking_id}/preparation/draft`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Fbookings%2F%7Bbooking_id%7D%2Fpreparation%2Fdraft)
- [`PUT /v1/bookings/{booking_id}/preparation`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=put+%2Fv1%2Fbookings%2F%7Bbooking_id%7D%2Fpreparation)
- [`tajrobe.suggest_session_questions`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.suggest_session_questions)
- [`tajrobe.prepare_session`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=outward+tajrobe.prepare_session)

[Interactive chapter](../../explore.html?lang=en#guide/prepare-session) · [All features](features.md)

<a id="topic-join-session"></a>

## Join and finish a session

<p align="center"><img src="../figures/guide-join-session.svg" alt="Join and finish a session" width="496"></p>

The meeting opens 15 minutes before the start. Join from the session's page, because that is what marks you as present.

### Steps

1. Press Join the session, then Open the meeting.
2. If the connection fails, Connection problem moves the session once, free, to another open time.
3. If the other person has not come 15 minutes after the start, press The other person did not come.

### Worked example

Nika and her mentor both join, but they cannot hear each other. They use Connection problem and choose another available time that works for both.

Check the new date on the same booking before opening a meeting. The free move is available once, so avoid reporting either participant as absent.

### Check the result

After Finish the session you both have 24 hours to open a dispute. Until staff decide, no money moves. The mentor's notes and next steps appear on the same page.

> **Field note**
>
> If you opened an old meeting link directly, return to the session page and use Join the session so your attendance is recorded.

### Related API operations and tools

- [`POST /v1/bookings/{booking_id}/join`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Fbookings%2F%7Bbooking_id%7D%2Fjoin)
- [`POST /v1/bookings/{booking_id}/connection-problem`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Fbookings%2F%7Bbooking_id%7D%2Fconnection-problem)
- [`GET /v1/bookings/{booking_id}`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Fbookings%2F%7Bbooking_id%7D)
- [`tajrobe.join_session`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=critical+tajrobe.join_session)
- [`tajrobe.report_connection_problem`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=outward+tajrobe.report_connection_problem)

[Interactive chapter](../../explore.html?lang=en#guide/join-session) · [All features](features.md)

<a id="topic-cancel-refund"></a>

## Cancel and get your money back

<p align="center"><img src="../figures/guide-cancel-refund.svg" alt="Cancel and get your money back" width="496"></p>

Check how long is left until the session starts; the refund depends on it.

### Steps

1. Open the session, press Cancel the session and give a reason.
2. If the mentor suggests other times instead, choose one of them or press None of these work.

### Worked example

Arman’s session starts Friday at noon. On Wednesday morning he realizes he has a shift at work and cancels the session, giving that reason.

More than 24 hours remained, so check for a full refund amount on the cancelled booking. Check the bank transfer separately before counting the money as received.

### Check the result

Up to 24 hours before the start you get the whole amount back, and after that half. If the mentor cancels or does not come, you get all of it. The session's page shows the amount; Resana sends it to a bank account.

> **Field note**
>
> If a mentor’s proposed times don’t fit, choose None of these work on the session page. Check the updated status and refund amount there.

### Related API operations and tools

- [`POST /v1/bookings/{booking_id}/cancel`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Fbookings%2F%7Bbooking_id%7D%2Fcancel)
- [`GET /v1/bookings/{booking_id}`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Fbookings%2F%7Bbooking_id%7D)
- [`tajrobe.cancel_session`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=outward+tajrobe.cancel_session)
- [`tajrobe.get_session`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.get_session)

[Interactive chapter](../../explore.html?lang=en#guide/cancel-refund) · [All features](features.md)

<a id="topic-ask-question"></a>

## Ask one short question

<p align="center"><img src="../figures/guide-ask-question.svg" alt="Ask one short question" width="496"></p>

Choose a mentor who takes short questions; their page shows Ask a question.

### Steps

1. Write the question or press Record and say it.
2. Then press Ask for free or Continue to payment.

### Worked example

Tara needs one answer before revising her portfolio. She asks a mentor who accepts written questions, “Which part of this case study should I explain first?”

Open that question in Questions to read or play the reply. For a paid question left unanswered after 72 hours, check its refund status.

### Check the result

The answer comes within 72 hours under Questions, in writing or as a recording. If the mentor declines or the 72 hours pass without an answer, what you paid is returned.

> **Field note**
>
> If a mentor’s profile has no question button, check whether they offer short answers. Choose a mentor who accepts questions for a single follow-up.

### Related API operations and tools

- [`POST /v1/questions`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Fquestions)
- [`GET /v1/questions`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Fquestions)
- [`GET /v1/questions/{question_id}`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Fquestions%2F%7Bquestion_id%7D)
- [`tajrobe.ask_question`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=outward+tajrobe.ask_question)
- [`tajrobe.get_question`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.get_question)

[Interactive chapter](../../explore.html?lang=en#guide/ask-question) · [All features](features.md)

<a id="topic-group-session"></a>

## Take a seat in a group session

<p align="center"><img src="../figures/guide-group-session.svg" alt="Take a seat in a group session" width="496"></p>

Group sessions have one mentor and up to 20 people. Sign in to take a seat.

### Steps

1. Search Group sessions by topic, description or mentor.
2. Narrow the results by price or choose Seats available to see sessions that have not started and still have space.
3. Page links keep your filters.
4. Open a session and press Take a seat or Continue to payment.
5. You can also leave a question for the mentor.

### Worked example

Kian filters group sessions for Python and available seats. He opens a code review session, checks the start time and reserves one seat.

Return to the same session and check the seat before booking again. If the meeting link is missing, check back after the mentor adds it.

### Check the result

The meeting link appears on the page once the mentor has set it. Giving up your seat returns the whole amount up to 24 hours before, and half after that. If the mentor cancels, everyone gets all of it back.

> **Field note**
>
> If a session disappeared from your results, clear the available-seats filter and check whether the session has started or filled up.

### Related API operations and tools

- [`GET /v1/office-hours`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Foffice-hours)
- [`POST /v1/office-hours/{office_hour_id}/register`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Foffice-hours%2F%7Boffice_hour_id%7D%2Fregister)
- [`GET /v1/office-hours/{office_hour_id}/seat`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Foffice-hours%2F%7Boffice_hour_id%7D%2Fseat)
- [`tajrobe.list_group_sessions`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.list_group_sessions)
- [`tajrobe.get_my_group_seat`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.get_my_group_seat)

[Interactive chapter](../../explore.html?lang=en#guide/group-session) · [All features](features.md)

<a id="topic-become-mentor"></a>

## Become a mentor

<p align="center"><img src="../figures/guide-become-mentor.svg" alt="Become a mentor" width="496"></p>

Have a short description of your work ready, and a Sheba number if you want to be paid.

### Steps

1. Open Become a mentor and fill in your profile.
2. Choose whether your company is named, shown as an industry or hidden.
3. Then add what you offer, with its length and price, and your weekly hours.
4. A price of zero means free.

### Worked example

Tara offers a free 30-minute portfolio review on Monday evenings. She chooses to show her industry and keep her employer’s name private, then enters the offer and hours.

View her profile as a visitor. Check that the industry is visible, the employer is absent and the review shows the intended length and price.

### Check the result

People can now find and book you in those hours. Leave the meeting link empty to get a Jitsi room for each session, or give your own Google Meet, Zoom or Teams link. Confirming your work email adds a badge.

> **Field note**
>
> If your profile is ready but visitors can’t book, check that an offering fits inside your weekly hours, including the break between sessions.

### Related API operations and tools

- [`POST /v1/mentors/me`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Fmentors%2Fme)
- [`POST /v1/offerings`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Fofferings)
- [`PUT /v1/mentors/me/availability`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=put+%2Fv1%2Fmentors%2Fme%2Favailability)
- [`tajrobe.get_my_mentor_profile`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.get_my_mentor_profile)
- [`tajrobe.get_my_mentor_hours`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.get_my_mentor_hours)

[Interactive chapter](../../explore.html?lang=en#guide/become-mentor) · [All features](features.md)

<a id="topic-mentor-hours-earnings"></a>

## Manage your hours and earnings

<p align="center"><img src="../figures/guide-mentor-hours-earnings.svg" alt="Manage your hours and earnings" width="496"></p>

You need a mentor profile.

### Steps

1. In Weekly hours set your times, the break between sessions, the most sessions a day and your days off.
2. For a longer break, switch on I am away in your profile and choose the date you come back.
3. Earnings shows each amount.

### Worked example

Before travelling, Reza turns on I am away and sets a return date. He already has a Thursday booking and finished a paid session yesterday.

The Thursday booking still needs his attention. After the 24-hour dispute period, look up yesterday’s session in Earnings and compare his share with the transfer status.

### Check the result

While you are away nobody can find or book you, and booked sessions stay. An earning appears when the 24 hours for disputes are over, with Resana's share, yours, and whether it has been sent.

> **Field note**
>
> If you switched on away mode, review upcoming bookings separately. Sessions people already booked remain on your calendar.

### Related API operations and tools

- [`PUT /v1/mentors/me`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=put+%2Fv1%2Fmentors%2Fme)
- [`GET /v1/bookings`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Fbookings)
- [`GET /v1/mentors/me/earnings`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Fmentors%2Fme%2Fearnings)
- [`tajrobe.list_my_sessions`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.list_my_sessions)
- [`tajrobe.list_my_earnings`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=read+tajrobe.list_my_earnings)

[Interactive chapter](../../explore.html?lang=en#guide/mentor-hours-earnings) · [All features](features.md)

<a id="topic-privacy-safety"></a>

## Your data, your calendar and safety

<p align="center"><img src="../figures/guide-privacy-safety.svg" alt="Your data, your calendar and safety" width="496"></p>

You need to be signed in.

### Steps

1. Open Account to download everything Tajrobe holds about you, to delete it, or to copy a private calendar link.
2. Use Report or block on a mentor’s page to report them.
3. If you also block them, Unblock replaces the booking controls on their page.
4. Unblocking keeps the report.

### Worked example

A mentor sends Sam an unwelcome request. From the mentor’s profile Sam describes what happened, reports it and also chooses to block the mentor.

Reopen that profile. Unblock should appear where booking controls used to be. If Sam later unblocks the mentor, the original report remains with staff.

### Check the result

Deletion waits until coming sessions and open payments are settled. Anyone who has the calendar link can see when your sessions are, so keep it to yourself. Resana staff read every report, and the mentor never sees who sent it.

> **Field note**
>
> If you see Unblock instead of booking options, you previously blocked this mentor. Unblocking restores access and leaves your report on record.

### Related API operations and tools

- [`POST /v1/reports`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=post+%2Fv1%2Freports)
- [`GET /v1/blocks/{mentor_id}`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=get+%2Fv1%2Fblocks%2F%7Bmentor_id%7D)
- [`DELETE /v1/blocks/{mentor_id}`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=api&item=delete+%2Fv1%2Fblocks%2F%7Bmentor_id%7D)
- [`tajrobe.report_person`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=outward+tajrobe.report_person)
- [`tajrobe.unblock_mentor`](../../../apps/web/public/reference/index.html?lang=en&product=tajrobe&section=tools&item=write+tajrobe.unblock_mentor)

[Interactive chapter](../../explore.html?lang=en#guide/privacy-safety) · [All features](features.md)

[Introduction](index.md) · **Features** · [AI agents](agents.md) · [Interfaces](interfaces.md) · [Deployment](deployment.md)
