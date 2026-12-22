import { Alert } from "@resana/ui/alert";
import { Button } from "@resana/ui/button";
import { PageHeader } from "@resana/ui/page-header";
import { SectionTitle } from "@resana/ui/section-title";
import { MessageCircle } from "lucide-react";
import { getLocale, getTranslations } from "next-intl/server";
import { Refine } from "@/components/refine";
import { ActionForm, SubmitButton } from "@/components/action-form";
import { AppLink } from "@/components/app-link";
import { AreaField, TextField } from "@/components/form-field";
import { Refresh } from "@/components/live";
import { param } from "@/components/pager";
import { Disclosure, Section } from "@/components/parts";
import { Status } from "@/components/status";
import { RecordField } from "@/components/upload";
import { api } from "@/lib/api/client";
import { unwrap } from "@/lib/api/server";
import { formatter } from "@/lib/format";
import { answerQuestion, declineQuestion } from "@/lib/mutations";
import { pageLocale, recordId, type RecordProps, titled } from "@/lib/page";
import { Signed } from "@/components/signs";

export const generateMetadata = titled("questions");

export default async function QuestionPage({ params, searchParams }: RecordProps) {
  await pageLocale(params);
  const id = await recordId(params);
  const sp = await searchParams;
  const t = await getTranslations("questions");
  const session = await getTranslations("session");
  const common = await getTranslations("common");
  const f = formatter(await getLocale());
  const q = unwrap(await (await api()).GET("/v1/questions/{question_id}", { params: { path: { question_id: id } } }));
  const mentor = q.role === "mentor";
  return (
    <div className="mx-auto grid max-w-3xl gap-5">
      <PageHeader
        breadcrumbs={[{ label: t("backAll"), href: mentor ? "/questions?role=mentor" : "/questions" }, { label: t("question") }]}
        renderLink={(crumb, children) => <AppLink href={crumb.href}>{children}</AppLink>}
        title={mentor ? t("from", { name: q.mentee_name ?? t("anonymous") }) : t("by", { name: q.mentor_name })}
        meta={
          <>
            <Status value={q.status} />
            <span className="text-sm text-muted">{f.dateTime(q.created_at)}</span>
          </>
        }
      />
      {q.status === "awaiting_payment" ? (
        <Alert
          tone="warning"
          title={t("payTitle")}
          action={
            q.checkout_url ? (
              <Button asChild size="sm">
                <a href={q.checkout_url}>
                  <Signed>{common("pay")}</Signed>
                </a>
              </Button>
            ) : null
          }
        >
          {param(sp, "failed") ? session("payFailed") : param(sp, "paid") ? session("paidWait") : null}
          {param(sp, "paid") ? <Refresh /> : null}
        </Alert>
      ) : null}
      <Section title={t("question")}>
        {q.question_text ? (
          <p dir="auto" className="whitespace-pre-line leading-8">
            {q.question_text}
          </p>
        ) : null}
        {q.has_question_audio ? <audio controls preload="none" src={`/api/open/questions/${id}/audio/question`} className="w-full" aria-label={t("voice")} /> : null}
        {q.question_transcript ? (
          <div className="text-sm" data-transcript="ready">
            <SectionTitle as="h3" className="font-medium">{t("transcript")}</SectionTitle>
            <p dir="auto" className="mt-1 whitespace-pre-line text-muted">
              {q.question_transcript}
            </p>
          </div>
        ) : q.transcript_status === "waiting" ? (
          <p role="status" className="text-sm text-muted" data-transcript="waiting">
            {t("transcribing")}
            <Refresh seconds={15} />
          </p>
        ) : q.transcript_status === "unavailable" ? (
          <p role="status" className="text-sm text-muted" data-transcript="unavailable">{t("noTranscript")}</p>
        ) : null}
      </Section>
      {q.status === "answered" ? (
        <Section icon={<MessageCircle aria-hidden />} title={t("answer")} description={f.dateTime(q.answered_at_utc)}>
          {q.answer_text ? (
            <p dir="auto" className="whitespace-pre-line leading-8">
              {q.answer_text}
            </p>
          ) : null}
          {q.has_answer_audio ? <audio controls preload="none" src={`/api/open/questions/${id}/audio/answer`} className="w-full" aria-label={t("answer")} /> : null}
        </Section>
      ) : null}
      {q.status === "declined" ? <Alert>{t("declined", { reason: q.decline_reason ?? "—" })}</Alert> : null}
      {q.status === "expired" ? <Alert>{t("overdue")}</Alert> : null}
      {q.status === "pending" && !mentor ? <Alert>{t("waiting", { time: f.dateTime(q.deadline_at_utc) })}</Alert> : null}
      {q.status === "pending" && mentor ? (
        <>
          <Section title={t("yourAnswer")} description={t("due", { time: f.dateTime(q.deadline_at_utc) })}>
            <ActionForm action={answerQuestion} success={common("sent")} className="grid gap-4">
              <input type="hidden" name="id" value={id} />
              <AreaField name="answer_text" label={t("answer")} rows={6} maxLength={10000} />
              <Refine target="answer_text" surface="answer" field="A mentor's answer" />
              <RecordField name="audio" />
              <SubmitButton className="justify-self-start">{t("sendAnswer")}</SubmitButton>
            </ActionForm>
          </Section>
          <Disclosure title={t("decline")} description={t("declineBody")}>
            <ActionForm action={declineQuestion} className="grid gap-4">
              <input type="hidden" name="id" value={id} />
              <TextField name="reason" label={common("reason")} required minLength={3} maxLength={255} />
              <SubmitButton variant="outline">{t("decline")}</SubmitButton>
            </ActionForm>
          </Disclosure>
        </>
      ) : null}
    </div>
  );
}
