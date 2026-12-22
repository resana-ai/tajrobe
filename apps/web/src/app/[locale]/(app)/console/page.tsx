import { Card } from "@resana/ui/card";
import { CheckboxField } from "@resana/ui/checkbox";
import { EmptyState } from "@resana/ui/empty-state";
import { PageHeader } from "@resana/ui/page-header";
import { notFound } from "next/navigation";
import { getLocale, getTranslations } from "next-intl/server";
import type { ReactNode } from "react";
import { ActionForm, SubmitButton } from "@/components/action-form";
import { AreaField, TextField } from "@/components/form-field";
import { param } from "@/components/pager";
import { Facts, Section } from "@/components/parts";
import { Status } from "@/components/status";
import { ViewTabs } from "@/components/view-tabs";
import { api } from "@/lib/api/client";
import { unwrap } from "@/lib/api/server";
import { BRAND_ID } from "@/lib/constants";
import { formatter } from "@/lib/format";
import { decideDispute, decideReport, markSent } from "@/lib/mutations";
import { pageLocale, type PageProps, titled } from "@/lib/page";
import { getMe } from "@/lib/session";

export const generateMetadata = titled("console");

const QUEUES = ["disputes", "reports", "refunds", "payouts"] as const;

export default async function ConsolePage({ params, searchParams }: PageProps) {
  await pageLocale(params);
  const me = await getMe();
  if (!me?.is_staff) notFound();
  const sp = await searchParams;
  const t = await getTranslations("console");
  const common = await getTranslations("common");
  const earnings = await getTranslations("earnings");
  const f = formatter(await getLocale());
  const queue = QUEUES.find((q) => q === param(sp, "queue")) ?? "disputes";
  const done = param(sp, "done") === "1";
  const client = await api();
  const query = { params: { query: { done } } };
  const cards: { id: string; view: ReactNode }[] = [];
  const kind = (value: string) => (earnings.has(`kinds.${value}` as never) ? earnings(`kinds.${value}` as "kinds.booking") : value);
  const transfer = (queueName: "refunds" | "payouts", id: string) => (
    <ActionForm action={markSent} success={common("saved")} className="flex flex-wrap items-end gap-3">
      <input type="hidden" name="kind" value={queueName} />
      <input type="hidden" name="id" value={id} />
      <TextField name="transfer_ref" label={t("ref")} required minLength={4} maxLength={100} ltr className="min-w-48 flex-1" />
      <SubmitButton>{t("markSent")}</SubmitButton>
    </ActionForm>
  );
  const sentAs = (ref: string | null | undefined) => <Facts items={[[t("ref"), <bdi key="ref">{ref ?? "—"}</bdi>]]} />;

  if (queue === "disputes") {
    for (const d of unwrap(await client.GET("/v1/ops/disputes", query))) {
      cards.push({
        id: d.id,
        view: (
          <Section title={d.reason} description={f.dateTime(d.created_at)} actions={<Status value={d.status} />}>
            <p dir="auto" className="whitespace-pre-line">
              {d.details}
            </p>
            <Facts items={[[t("person"), <bdi key="by">{d.initiator_id}</bdi>]]} />
            {done ? (
              <p>{d.resolution_notes}</p>
            ) : (
              <ActionForm action={decideDispute} success={common("saved")} className="grid gap-4">
                <input type="hidden" name="id" value={d.id} />
                <TextField name="refund_percent" type="number" min={0} max={100} label={t("percent")} required className="max-w-56" />
                <AreaField name="notes" label={t("notes")} required minLength={5} maxLength={2000} />
                <SubmitButton className="justify-self-start">{t("decide")}</SubmitButton>
              </ActionForm>
            )}
          </Section>
        ),
      });
    }
  } else if (queue === "reports") {
    for (const r of unwrap(await client.GET("/v1/ops/reports", query))) {
      cards.push({
        id: r.id,
        view: (
          <Section title={r.reason} description={f.dateTime(r.created_at)} actions={<Status value={r.status} />}>
            <p dir="auto" className="whitespace-pre-line">
              {r.details}
            </p>
            <p className="text-sm text-muted">{f.list([t("by", { name: r.reporter_id }), t("about", { name: r.reported_user_id })])}</p>
            {done ? (
              <p>{r.resolution_notes}</p>
            ) : (
              <ActionForm action={decideReport} success={common("saved")} className="grid gap-4">
                <input type="hidden" name="id" value={r.id} />
                <AreaField name="notes" label={t("notes")} required minLength={5} maxLength={2000} />
                <CheckboxField name="suspend" label={t("suspend")} />
                <SubmitButton className="justify-self-start">{t("decide")}</SubmitButton>
              </ActionForm>
            )}
          </Section>
        ),
      });
    }
  } else if (queue === "refunds") {
    for (const r of unwrap(await client.GET("/v1/ops/refunds", query))) {
      cards.push({
        id: r.id,
        view: (
          <Section title={f.toman(r.amount_toman + r.goodwill_toman)} description={r.goodwill_toman ? t("goodwill", { amount: f.toman(r.goodwill_toman) }) : kind(r.ref_type)} actions={<Status value={r.status} />}>
            <Facts items={[[t("person"), <bdi key="who">{r.user_id}</bdi>], [t("payment"), <bdi key="pay">{r.payment_id}</bdi>]]} />
            {done ? sentAs(r.transfer_ref) : transfer("refunds", r.id)}
          </Section>
        ),
      });
    }
  } else {
    for (const p of unwrap(await client.GET("/v1/ops/payouts", query))) {
      cards.push({
        id: p.id,
        view: (
          <Section title={f.toman(p.net_amount_toman)} description={kind(p.ref_type)} actions={<Status value={p.status} />}>
            <Facts
              items={[
                [t("account"), p.sheba_number ? <bdi key="sheba">{p.sheba_number}</bdi> : t("noSheba")],
                [earnings("gross"), f.toman(p.gross_amount_toman)],
                [earnings("share"), f.toman(p.commission_amount_toman)],
              ]}
            />
            {done ? sentAs(p.transfer_ref) : transfer("payouts", p.id)}
          </Section>
        ),
      });
    }
  }
  return (
    <>
      <PageHeader title={t("title")} description={t("description")} />
      <ViewTabs label={t("title")} current={queue} items={QUEUES.map((value) => ({ value, label: t(value), href: `/console?queue=${value}` }))} />
      <ViewTabs
        label={t(queue)}
        current={done ? "1" : ""}
        items={[
          { value: "", label: t("waiting"), href: `/console?queue=${queue}` },
          { value: "1", label: t("done"), href: `/console?queue=${queue}&done=1` },
        ]}
      />
      {cards.length ? (
        <div className="grid gap-4 xl:grid-cols-2">
          {cards.map(({ id, view }) => (
            <div key={id} className="min-w-0">
              {view}
            </div>
          ))}
        </div>
      ) : (
        <Card>
          <EmptyState art="inbox" product={BRAND_ID} locale={f.locale} title={t("empty")} description={t("emptyBody")} />
        </Card>
      )}
    </>
  );
}
