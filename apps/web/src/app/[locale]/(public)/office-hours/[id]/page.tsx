import { signInHref } from "@/lib/sign-in-link";
import { Alert } from "@resana/ui/alert";
import { Button } from "@resana/ui/button";
import { PageHeader } from "@resana/ui/page-header";
import { getLocale, getTranslations } from "next-intl/server";
import { ActionButton, ActionForm, SubmitButton } from "@/components/action-form";
import { AppLink } from "@/components/app-link";
import { AreaField } from "@/components/form-field";
import { Refresh } from "@/components/live";
import { param } from "@/components/pager";
import { Facts, Section } from "@/components/parts";
import { Status } from "@/components/status";
import { api } from "@/lib/api/client";
import { optional, unwrap } from "@/lib/api/server";
import { formatter } from "@/lib/format";
import { cancelGroup, leaveSeat, queueQuestion, takeSeat, tickQueued } from "@/lib/mutations";
import { pageLocale, recordId, type RecordProps, rightNow, titled } from "@/lib/page";
import { getMe } from "@/lib/session";
import { Signed } from "@/components/signs";

export const generateMetadata = titled("groups");

export default async function GroupPage({ params, searchParams }: RecordProps) {
  await pageLocale(params);
  const id = await recordId(params);
  const sp = await searchParams;
  const t = await getTranslations("groups");
  const common = await getTranslations("common");
  const session = await getTranslations("session");
  const f = formatter(await getLocale());
  const client = await api();
  const path = { office_hour_id: id };
  const group = unwrap(await client.GET("/v1/office-hours/{office_hour_id}", { params: { path } }));
  const me = await getMe();
  const mine = me ? optional(await client.GET("/v1/office-hours/{office_hour_id}/seat", { params: { path } })) : null;
  const isMentor = mine?.role === "mentor";
  const seated = isMentor || mine?.seat_status === "registered";
  const waiting = mine?.seat_status === "awaiting_payment";
  const open = group.status === "scheduled" && Date.parse(group.end_time_utc) > rightNow();
  const paid = group.price_per_seat_toman > 0;
  return (
    <>
      <PageHeader
        breadcrumbs={[{ label: t("backAll"), href: "/office-hours" }, { label: group.topic }]}
        renderLink={(crumb, children) => <AppLink href={crumb.href}>{children}</AppLink>}
        title={group.topic}
        description={t("by", { name: group.mentor_name })}
        meta={<Status value={mine?.seat_status ?? group.status} />}
      />
      <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <div className="grid gap-5">
          <Section title={session("when")}>
            <Facts
              items={[
                [f.day(group.start_time_utc), `${f.time(group.start_time_utc)} – ${f.time(group.end_time_utc)}`],
                [t("capacity"), t("seats", { left: f.number(group.remaining_seats), all: f.number(group.capacity) })],
                [session("money"), paid ? f.toman(group.price_per_seat_toman) : common("free")],
              ]}
            />
            <p className="whitespace-pre-line leading-8">{group.description}</p>
            <p className="text-sm text-muted">{common("tehran")}</p>
          </Section>
          {seated ? (
            <Section title={t("queue")}>
              {mine?.questions?.length ? (
                <ol className="divide-y divide-line">
                  {mine.questions.map((q) => (
                    <li key={q.id} className="flex items-center justify-between gap-3 py-3">
                      <p dir="auto" className={q.is_answered ? "text-muted line-through" : undefined}>
                        {q.question}
                      </p>
                      {isMentor ? (
                        <ActionButton size="sm" variant="outline" action={tickQueued} fields={{ id, question_id: q.id, is_answered: String(!q.is_answered) }}>
                          {q.is_answered ? t("undo") : t("done")}
                        </ActionButton>
                      ) : q.is_answered ? (
                        <span className="shrink-0 text-sm text-muted">{t("done")}</span>
                      ) : null}
                    </li>
                  ))}
                </ol>
              ) : (
                <p className="text-sm text-muted">{t("noQueue")}</p>
              )}
              {open && !isMentor ? (
                <ActionForm action={queueQuestion} reset success={common("sent")} className="grid gap-3">
                  <input type="hidden" name="id" value={id} />
                  <AreaField name="question_text" label={t("add")} rows={2} required minLength={5} maxLength={1000} />
                  <SubmitButton variant="outline" className="justify-self-start">
                    {common("send")}
                  </SubmitButton>
                </ActionForm>
              ) : null}
            </Section>
          ) : null}
        </div>
        <div className="grid gap-5">
          {waiting ? (
            <Alert
              tone="warning"
              title={t("payTitle")}
              action={
                mine?.checkout_url ? (
                  <Button asChild size="sm">
                    <a href={mine.checkout_url}>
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
          {seated && open ? (
            mine?.meeting_url ? (
              <Button asChild size="lg">
                <a href={mine.meeting_url} target="_blank" rel="noopener noreferrer">
                  {t("room")}
                </a>
              </Button>
            ) : (
              <Alert>{t("roomLater")}</Alert>
            )
          ) : null}
          {open && !me ? (
            <Button asChild size="lg">
              <a href={signInHref(f.locale, `/office-hours/${id}`)}>
                <Signed>{t("signIn")}</Signed>
              </a>
            </Button>
          ) : null}
          {open && me && !seated && !waiting ? (
            <Section title={t("register")}>
              <ActionForm action={takeSeat} className="grid gap-4">
                <input type="hidden" name="id" value={id} />
                <AreaField name="question_text" label={t("firstQuestion")} rows={3} maxLength={1000} />
                <SubmitButton disabled={!group.remaining_seats}>{paid ? t("registerPay") : t("register")}</SubmitButton>
              </ActionForm>
            </Section>
          ) : null}
          {open && isMentor ? (
            <ActionButton action={cancelGroup} fields={{ id }} variant="outline" confirm={{ title: t("cancel"), description: t("cancelBody"), label: t("cancel"), tone: "danger" }}>
              {t("cancel")}
            </ActionButton>
          ) : null}
          {open && !isMentor && (seated || waiting) ? (
            <ActionButton action={leaveSeat} fields={{ id }} variant="outline" confirm={{ title: t("leave"), description: t("leaveBody"), label: t("leave"), tone: "danger" }}>
              {t("leave")}
            </ActionButton>
          ) : null}
        </div>
      </div>
    </>
  );
}
