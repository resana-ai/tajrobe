import { Alert } from "@resana/ui/alert";
import { Button } from "@resana/ui/button";
import { CopyButton } from "@resana/ui/copy-button";
import { PageHeader } from "@resana/ui/page-header";
import { PlatformIcon } from "@resana/ui/platform-icon";
import { SectionTitle } from "@resana/ui/section-title";
import { ArrowUpRight, CalendarDays, Check, FileText, ReceiptText, Square } from "lucide-react";
import { getLocale, getTranslations } from "next-intl/server";
import type { ReactNode } from "react";
import { ActionButton, ActionForm, SubmitButton } from "@/components/action-form";
import { AppLink } from "@/components/app-link";
import { ReviewLink } from "@/components/copilot-review";
import { CopyStep } from "@/components/copy-step";
import { AreaField, SelectField, TextField } from "@/components/form-field";
import { Refresh } from "@/components/live";
import { param } from "@/components/pager";
import { Disclosure, Facts, Section, TimeChoice } from "@/components/parts";
import { Status } from "@/components/status";
import { api } from "@/lib/api/client";
import { optional, unwrap } from "@/lib/api/server";
import { googleCalendarLink } from "@/lib/calendar";
import { copilotContext } from "@/lib/copilot";
import { env } from "@/lib/env";
import { formatter } from "@/lib/format";
import { masirRolesUrl } from "@/lib/masir-url";
import {
  acceptTime,
  cancelSession,
  completeSession,
  declineTimes,
  moveForConnection,
  openDispute,
  proposeTimes,
  reconcileReceipt,
  reportNoShow,
  reviewMentor,
  setMeetingLink,
  tickStep,
} from "@/lib/mutations";
import { pageLocale, recordId, type RecordProps, rightNow, titled } from "@/lib/page";
import { getMe } from "@/lib/session";
import { JoinForm, NotesForm, PrepareForm } from "./session-forms";
import { Signed } from "@/components/signs";

/** The logo of the place where a session is held; a mentor's own link has none. */
const ROOMS: Record<string, string> = { jitsi: "jitsi", google_meet: "googleMeet", zoom: "zoom", teams: "teams" };

export const generateMetadata = titled("sessions");

const LIVE = ["confirmed", "in_progress"];
/** While a dispute is open, and when somebody did not come, the notes stay as they are. */
const NOTED = [...LIVE, "completed", "settled"];
const FINISHED = ["completed", "settled"];
const NO_SHOW = ["mentee_no_show", "mentor_no_show"];
const QUARTER = 15 * 60_000;

export default async function SessionPage({ params, searchParams }: RecordProps) {
  await pageLocale(params);
  const id = await recordId(params);
  const sp = await searchParams;
  const t = await getTranslations("session");
  const list = await getTranslations("sessions");
  const common = await getTranslations("common");
  const f = formatter(await getLocale());
  const client = await api();
  const path = { booking_id: id };
  const b = unwrap(await client.GET("/v1/bookings/{booking_id}", { params: { path } }));
  const now = rightNow();
  const start = Date.parse(b.start_time_utc);
  const end = Date.parse(b.end_time_utc);
  const live = LIVE.includes(b.status);
  const finished = FINISHED.includes(b.status);
  const mentor = b.role === "mentor";
  const learner = finished && b.role === "mentee" ? await getMe() : null;
  const masir = learner ? masirRolesUrl(f.locale) : null;
  const paymentReturn = Boolean(param(sp, "failed") || param(sp, "paid"));
  const paymentExpired = b.status === "expired" || (b.status === "awaiting_payment" &&
    (!b.payment_due_at || Date.parse(b.payment_due_at) <= now));
  const other = mentor ? (b.mentee_name ?? list("someone")) : b.mentor_name;
  const started = now >= start;
  const movable = live && !b.reschedule_proposals.length;
  // the mentor suggests times before the start; a bad connection moves the session after it
  const canPropose = mentor && movable && !started;
  const canMove = movable && !b.has_connection_rescheduled && started;
  const [attendance, notes, review, disputes, slots] = await Promise.all([
    started && b.status !== "cancelled" ? client.GET("/v1/bookings/{booking_id}/attendance", { params: { path } }).then(optional) : null,
    started ? client.GET("/v1/bookings/{booking_id}/notes", { params: { path } }).then(optional) : null,
    finished ? client.GET("/v1/bookings/{booking_id}/review", { params: { path } }).then(optional) : null,
    b.dispute_deadline_at || b.status === "disputed"
      ? client.GET("/v1/bookings/{booking_id}/disputes", { params: { path } }).then(optional)
      : null,
    canPropose || canMove
      ? client
          .GET("/v1/mentors/{mentor_id}/availability", {
            params: {
              path: { mentor_id: b.mentor_id },
              query: { timezone: "Asia/Tehran", days_ahead: 14, duration: Math.round((end - start) / 60_000) },
            },
          })
          .then(optional)
      : null,
  ]);
  const times = slots?.slots ?? [];
  const disputeOpen = disputes?.some((d) => d.status === "pending_review") ?? false;
  const canDispute =
    (b.status === "completed" || NO_SHOW.includes(b.status)) && !disputeOpen && Boolean(b.dispute_deadline_at) && Date.parse(b.dispute_deadline_at!) > now;
  return (
    <>
      <PageHeader
        breadcrumbs={[{ label: t("backAll"), href: mentor ? "/sessions?role=mentor" : "/sessions" }, { label: b.offering_title }]}
        renderLink={(crumb, children) => <AppLink href={crumb.href}>{children}</AppLink>}
        title={b.offering_title}
        description={list("with", { name: other })}
        meta={
          <>
            <Status value={b.status} />
            <span className="text-sm text-muted" dir="ltr">
              {b.booking_code}
            </span>
          </>
        }
      />
      <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <div className="grid min-w-0 gap-5 lg:order-2">
          {!mentor && b.paid && b.receipt_id ? (
            <div data-receipt="paid" className="grid min-w-0 gap-3 rounded-card border border-line bg-surface p-5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="flex items-center gap-2 font-medium"><ReceiptText aria-hidden className="size-5" />{t("receiptPaid")}</h2>
                <span className="text-sm tabular-nums">{f.toman(b.price_toman)}</span>
              </div>
              <div className="grid min-w-0 gap-2 border-t border-line pt-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-sm text-muted">{t("receiptNumber")}</span>
                  <CopyButton size="sm" text={b.receipt_id} label={t("copyReceipt")} />
                </div>
                <code dir="ltr" className="select-all break-all text-start font-mono text-xs leading-5">{b.receipt_id}</code>
              </div>
              {paymentExpired ? <p className="text-sm text-muted">{t("receiptRefund")}</p> : null}
            </div>
          ) : !mentor && (b.status === "awaiting_payment" || paymentExpired) ? (
            <div className="grid gap-3 rounded-card border border-line p-5" data-receipt={paymentExpired ? "expired" : "pending"}>
              <h2 className="font-medium">{paymentExpired ? t("receiptExpired") : t("receiptPending")}</h2>
              <p className="text-sm text-muted">
                {paymentExpired ? t("receiptExpiredBody") : b.payment_due_at ? t("payBody", { time: f.time(b.payment_due_at) }) : null}
              </p>
              <p className="text-sm">{t("receiptHint")}</p>
              <div className="flex flex-wrap gap-2">
                <ActionButton size="sm" action={reconcileReceipt} fields={{ id }}>
                  <ReceiptText aria-hidden /> {t("checkReceipt")}
                </ActionButton>
                {!paymentExpired && !paymentReturn && b.checkout_url ? (
                  <Button asChild variant="outline" size="sm">
                    <a href={b.checkout_url}><Signed>{t("resumeCheckout")}</Signed></a>
                  </Button>
                ) : null}
                {paymentExpired ? <AppLink className="self-center text-sm underline underline-offset-4" href={`/mentors/${b.mentor_id}`}>{t("otherTimes")}</AppLink> : null}
              </div>
              {!paymentExpired ? <Refresh seconds={20} /> : null}
            </div>
          ) : null}
          <Section title={t("when")}>
            <Facts
              items={[
                [f.day(b.start_time_utc), <bdi key="time" dir="ltr">{f.time(b.start_time_utc)} – {f.time(b.end_time_utc)}</bdi>],
                [t("money"), b.price_toman ? f.toman(b.price_toman) : common("free")],
                ...(b.room
                  ? ([
                      [
                        t("place"),
                        <span key="room" className="flex items-center gap-2">
                          <PlatformIcon name={ROOMS[b.room] ?? ""} size={24} />
                          {t("roomKind", { kind: b.room })}
                        </span>,
                      ],
                    ] as [string, ReactNode][])
                  : []),
              ]}
            />
            <p className="text-sm text-muted">{common("tehran")}</p>
            {b.escrow_held ? <p className="text-sm text-muted">{t("escrow")}</p> : null}
            {live && !started ? (
              <Button asChild variant="outline" size="sm" className="justify-self-start">
                <a
                  href={googleCalendarLink({ title: b.offering_title, start: b.start_time_utc, end: b.end_time_utc, page: `${env().APP_URL.replace(/\/+$/, "")}/sessions/${id}` })}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  <PlatformIcon name="googleCalendar" size={20} /> {t("toGoogle")}
                </a>
              </Button>
            ) : null}
            {live && now >= start - QUARTER ? <JoinForm id={id} /> : live ? <p className="text-sm text-muted">{t("joinHint")}</p> : null}
            {live && !b.has_meeting_link && !mentor ? <Alert tone="warning">{t("noLink")}</Alert> : null}
            {live && mentor ? (
              <ActionForm action={setMeetingLink} success={common("saved")} className="grid gap-3">
                <input type="hidden" name="id" value={id} />
                <TextField name="meeting_url" type="url" label={b.has_meeting_link ? t("replaceLink") : t("addLink")} hint={b.has_meeting_link ? t("replaceLinkHint") : t("addLinkHint")} required pattern="https://.*" maxLength={500} />
                <SubmitButton variant="outline" className="justify-self-start">
                  {common("save")}
                </SubmitButton>
              </ActionForm>
            ) : null}
          </Section>
          {b.status === "cancelled" ? (
            <Alert>
              {t("cancelledBy", { who: b.cancelled_by === "mentor" ? t("mentor") : t("mentee"), reason: b.cancellation_reason ?? "—" })}
              {b.refund_amount_toman && !mentor ? <p className="mt-1">{t("refund", { amount: f.toman(b.refund_amount_toman) })}</p> : null}
            </Alert>
          ) : null}
          {b.reschedule_proposals.length ? (
            mentor ? (
              <Alert>{t("waitingForMentee")}</Alert>
            ) : (
              <Section title={t("proposed")}>
                <div className="grid gap-2">
                  {b.reschedule_proposals.map((slot, index) => (
                    <ActionButton key={slot.start_time_utc} action={acceptTime} fields={{ id, index: String(index) }} variant="outline">
                      {t("accept", { time: f.dateTime(slot.start_time_utc) })}
                    </ActionButton>
                  ))}
                </div>
                <ActionForm action={declineTimes} className="grid gap-3">
                  <input type="hidden" name="id" value={id} />
                  <TextField name="reason" label={common("reason")} required minLength={3} maxLength={255} />
                  <SubmitButton variant="ghost">{t("declineAll")}</SubmitButton>
                </ActionForm>
              </Section>
            )
          ) : null}
          {live && started ? (
            <div className="flex flex-wrap gap-2">
              <ActionButton action={completeSession} fields={{ id }} confirm={{ title: t("complete"), description: t("completeBody"), label: t("complete") }}>
                {t("complete")}
              </ActionButton>
              {now >= start + QUARTER ? (
                <ActionButton action={reportNoShow} fields={{ id }} variant="outline" confirm={{ title: t("noShow"), description: t("noShowBody"), label: t("noShow"), tone: "danger" }}>
                  {t("noShow")}
                </ActionButton>
              ) : null}
            </div>
          ) : null}
          {canMove && times.length ? (
            <Disclosure title={t("connection")} description={t("connectionBody")}>
              <ActionForm action={moveForConnection} className="grid gap-4">
                <input type="hidden" name="id" value={id} />
                <TimeChoice slots={times} f={f} />
                <SubmitButton variant="outline">{t("move")}</SubmitButton>
              </ActionForm>
            </Disclosure>
          ) : null}
          {canPropose && times.length ? (
            <Disclosure title={t("propose")} description={t("proposeBody")}>
              <ActionForm action={proposeTimes} success={common("sent")} className="grid gap-4">
                <input type="hidden" name="id" value={id} />
                <TimeChoice slots={times} f={f} several />
                <SubmitButton variant="outline">{common("send")}</SubmitButton>
              </ActionForm>
            </Disclosure>
          ) : null}
          {(live && !started) || b.status === "awaiting_payment" ? (
            <Disclosure title={t("cancel")} description={t("cancelBody")}>
              <ActionForm action={cancelSession} className="grid gap-4">
                <input type="hidden" name="id" value={id} />
                <TextField name="reason" label={common("reason")} required minLength={3} maxLength={255} />
                <SubmitButton variant="danger">{t("cancel")}</SubmitButton>
              </ActionForm>
            </Disclosure>
          ) : null}
          {disputeOpen ? <Alert>{t("disputeOpen")}</Alert> : null}
          {canDispute ? (
            <Disclosure title={t("dispute")} description={t("disputeBody", { time: f.dateTime(b.dispute_deadline_at) })}>
              <ActionForm action={openDispute} success={common("sent")} className="grid gap-4">
                <input type="hidden" name="id" value={id} />
                <SelectField
                  name="reason"
                  label={common("reason")}
                  options={(["late", "quality", "conduct", "other"] as const).map((value) => ({ value, label: t(`disputeReasons.${value}`) }))}
                />
                <AreaField name="details" label={common("details")} required minLength={10} maxLength={4000} />
                <SubmitButton variant="outline">{common("send")}</SubmitButton>
              </ActionForm>
            </Disclosure>
          ) : null}
        </div>
        <div className="grid gap-5">
          <Section title={t("goal")}>
            <p dir="auto" className="whitespace-pre-line leading-8">
              {b.pre_session_goal}
            </p>
            {b.intake_questions.length ? (
              <div>
                <SectionTitle as="h3" className="mb-2 text-sm font-medium">{t("answers")}</SectionTitle>
                <Facts items={b.intake_questions.map((question, index) => [question, b.intake_answers[index] || "—"])} />
              </div>
            ) : null}
            {b.files.length ? (
              <div>
                <SectionTitle as="h3" className="mb-2 text-sm font-medium">{t("files")}</SectionTitle>
                <ul className="grid gap-1">
                  {b.files.map((file) => (
                    <li key={file.file_id}>
                      <a href={`/api/open/bookings/${id}/files/${file.file_id}`} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-2 text-sm underline underline-offset-4">
                        <FileText aria-hidden className="size-4" />
                        <span dir="auto">{file.file_name}</span>
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            ) : null}
          </Section>
          {b.preparation || (live && !started) ? (
            <Section title={t("prepare")} description={mentor ? undefined : t("prepareBody")}>
              {!mentor && live && !started ? (
                <PrepareForm id={id} situation={b.preparation?.situation} questions={b.preparation?.questions} />
              ) : b.preparation ? (
                <>
                  {b.preparation.situation ? (
                    <p dir="auto" className="whitespace-pre-line leading-8">
                      {b.preparation.situation}
                    </p>
                  ) : null}
                  {b.preparation.questions?.length ? (
                    <ol className="grid list-inside list-decimal gap-2 rtl:list-[persian]">
                      {b.preparation.questions.map((question, index) => (
                        <li key={index} dir="auto">
                          {question}
                        </li>
                      ))}
                    </ol>
                  ) : null}
                </>
              ) : (
                <p className="text-sm text-muted">{t("notPrepared")}</p>
              )}
            </Section>
          ) : null}
          {attendance?.length ? (
            <Section title={t("attendance")}>
              <Facts items={attendance.map((a) => [a.role === "mentor" ? t("mentor") : t("mentee"), f.time(a.joined_at)])} />
            </Section>
          ) : null}
          {started && b.status !== "cancelled" ? (
            <Section title={t("notes")}>
              {notes ? (
                <>
                  <p dir="auto" className="whitespace-pre-line leading-8">
                    {notes.mentor_notes}
                  </p>
                  {notes.action_items.length ? (
                    <ul className="divide-y divide-line">
                      {notes.action_items.map((step, index) => (
                        <li key={step.id} className="flex flex-wrap items-center gap-3 py-2">
                          <ActionButton
                            action={tickStep}
                            fields={{ id, item_id: step.id!, completed: String(!step.completed) }}
                            variant="ghost"
                            size="icon"
                            aria-label={step.title}
                            aria-pressed={step.completed}
                            disabled={mentor}
                          >
                            {step.completed ? <Check aria-hidden /> : <Square aria-hidden />}
                          </ActionButton>
                          <span dir="auto" className={`min-w-0 flex-1 basis-40 [overflow-wrap:anywhere] ${step.completed ? "text-muted line-through" : ""}`}>
                            {step.title}
                          </span>
                          {step.due_date ? (
                            <span className="ms-auto inline-flex shrink-0 items-center gap-1 text-sm text-muted">
                              <CalendarDays aria-hidden className="size-4" /> {t("until", { date: f.date(step.due_date) })}
                            </span>
                          ) : null}
                          {masir ? <CopyStep title={step.title} number={index + 1} /> : null}
                        </li>
                      ))}
                    </ul>
                  ) : null}
                </>
              ) : (
                <p className="text-sm text-muted">{t("noNotes")}</p>
              )}
              {mentor && NOTED.includes(b.status) ? <NotesForm id={id} notes={notes?.mentor_notes} steps={notes?.action_items} /> : null}
              {masir && notes?.action_items.length ? (
                <aside data-masir-handoff="" className="grid gap-3 rounded-card border border-line p-4">
                  <p className="text-sm leading-6 text-muted">{t("planStep")}</p>
                  <Button asChild variant="outline" className="min-h-11 justify-self-start">
                    <a href={masir} target="_blank" rel="noopener noreferrer">
                      {t("chooseRole")} <ArrowUpRight aria-hidden className="size-4 rtl:-rotate-90" />
                    </a>
                  </Button>
                </aside>
              ) : null}
              {learner ? (
                <ReviewLink locale={f.locale} context={copilotContext(learner.org_id, learner.orgs)} topic="career_plan" />
              ) : null}
            </Section>
          ) : null}
          {review ? (
            <Section title={mentor ? t("review") : t("reviewed")} description={t("star", { n: f.number(review.rating) })}>
              <p dir="auto">{review.review_text}</p>
            </Section>
          ) : finished && !mentor ? (
            <Section title={t("review")} description={t("publicHint")}>
              <ActionForm action={reviewMentor} success={common("sent")} className="grid gap-4">
                <input type="hidden" name="id" value={id} />
                <SelectField
                  name="rating"
                  label={t("stars")}
                  defaultValue="5"
                  options={[5, 4, 3, 2, 1].map((n) => ({ value: String(n), label: t("star", { n: f.number(n) }) }))}
                />
                <AreaField name="review_text" label={t("reviewText")} required minLength={3} maxLength={4000} />
                <SubmitButton className="justify-self-start">{t("publish")}</SubmitButton>
              </ActionForm>
            </Section>
          ) : null}
        </div>
      </div>
    </>
  );
}
