import { Alert } from "@resana/ui/alert";
import { Card } from "@resana/ui/card";
import { PageHeader } from "@resana/ui/page-header";
import { notFound } from "next/navigation";
import { getLocale, getTranslations } from "next-intl/server";
import { Refine } from "@/components/refine";
import { ActionForm, SubmitButton } from "@/components/action-form";
import { AppLink } from "@/components/app-link";
import { AreaField } from "@/components/form-field";
import { param } from "@/components/pager";
import { Facts } from "@/components/parts";
import { RecordField } from "@/components/upload";
import { api } from "@/lib/api/client";
import { unwrap } from "@/lib/api/server";
import { formatter } from "@/lib/format";
import { askQuestion } from "@/lib/mutations";
import { pageLocale, type PageProps, recordId, titled } from "@/lib/page";
import { getMe } from "@/lib/session";

export const generateMetadata = titled("questions");

export default async function AskPage({ params, searchParams }: PageProps) {
  await pageLocale(params);
  const sp = await searchParams;
  const mentorId = await recordId(Promise.resolve({ id: param(sp, "mentor") ?? "" }));
  const t = await getTranslations("questions");
  const booking = await getTranslations("booking");
  const common = await getTranslations("common");
  const f = formatter(await getLocale());
  const mentor = unwrap(await (await api()).GET("/v1/mentors/{mentor_id}", { params: { path: { mentor_id: mentorId } } }));
  const offering = mentor.offerings?.find((o) => o.id === param(sp, "offering") && o.offering_type === "short_question");
  if (!offering) notFound();
  const me = await getMe();
  const payer = me?.orgs.find((o) => o.id === me.org_id);
  const paid = offering.price_toman > 0;
  return (
    <div className="mx-auto max-w-2xl">
      <PageHeader
        breadcrumbs={[{ label: mentor.display_name, href: `/mentors/${mentorId}` }, { label: offering.title }]}
        renderLink={(crumb, children) => <AppLink href={crumb.href}>{children}</AppLink>}
        title={t("new", { name: mentor.display_name })}
        description={offering.description}
      />
      {paid && !payer ? (
        <Alert tone="warning" title={booking("noWorkspace")}>
          {booking("noWorkspaceBody")}
        </Alert>
      ) : (
        <Card className="p-5 sm:p-6">
          <ActionForm action={askQuestion} className="grid gap-5">
            <input type="hidden" name="offering_id" value={offering.id} />
            <AreaField name="question_text" label={t("text")} hint={t("textHint")} rows={6} maxLength={1500} />
            <Refine target="question_text" surface="question" field="A question to a mentor" />
            <RecordField name="audio" />
            <Facts
              items={[
                [booking("price"), paid ? f.toman(offering.price_toman) : common("free")],
                ...(paid && payer ? [[booking("payer"), payer.name] as [string, string]] : []),
              ]}
            />
            <SubmitButton size="lg">{paid ? t("askPay") : t("ask")}</SubmitButton>
          </ActionForm>
        </Card>
      )}
    </div>
  );
}
