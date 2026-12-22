import { Alert } from "@resana/ui/alert";
import { Button } from "@resana/ui/button";
import { Card } from "@resana/ui/card";
import { EmptyState } from "@resana/ui/empty-state";
import { Label } from "@resana/ui/input";
import { PageHeader } from "@resana/ui/page-header";
import { getLocale, getTranslations } from "next-intl/server";
import { ActionForm, SubmitButton } from "@/components/action-form";
import { AppLink } from "@/components/app-link";
import { AreaField } from "@/components/form-field";
import { Countdown } from "@/components/live";
import { Facts, Section } from "@/components/parts";
import { FilesField } from "@/components/upload";
import { api } from "@/lib/api/client";
import { unwrap } from "@/lib/api/server";
import { BRAND_ID } from "@/lib/constants";
import { formatter } from "@/lib/format";
import { book } from "@/lib/mutations";
import { pageLocale, recordId, type RecordProps, titled } from "@/lib/page";
import { getMe } from "@/lib/session";
import { Signed } from "@/components/signs";

export const generateMetadata = titled("booking");

export default async function BookingPage({ params }: RecordProps) {
  await pageLocale(params);
  const id = await recordId(params);
  const t = await getTranslations("booking");
  const session = await getTranslations("session");
  const common = await getTranslations("common");
  const f = formatter(await getLocale());
  const answer = await (await api()).GET("/v1/holds/{hold_id}", { params: { path: { hold_id: id } } });
  if (answer.response.status === 410) {
    return (
      <Card>
        <EmptyState
          art="calendar"
          product={BRAND_ID}
          locale={f.locale}
          title={t("over")}
          actions={
            <Button asChild>
              <AppLink href="/mentors">
                <Signed>{t("again")}</Signed>
              </AppLink>
            </Button>
          }
        />
      </Card>
    );
  }
  const held = unwrap(answer);
  const me = await getMe();
  const payer = me?.orgs.find((o) => o.id === me.org_id);
  const blocked = held.price_toman > 0 && !payer;
  return (
    <>
      <PageHeader title={t("title")} description={t("with", { offering: held.offering_title, mentor: held.mentor_name })} />
      <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <div className="grid gap-5 lg:order-2">
          <Alert tone="warning">
            <Countdown until={held.expires_at_utc} />
          </Alert>
          <Section title={f.day(held.start_time_utc)}>
            <Facts
              items={[
                [session("when"), `${f.time(held.start_time_utc)} – ${f.time(held.end_time_utc)}`],
                [t("price"), held.price_toman ? f.toman(held.price_toman) : common("free")],
                ...(payer && held.price_toman ? [[t("payer"), payer.name] as [string, string]] : []),
              ]}
            />
            <p className="text-sm text-muted">{t("rules")}</p>
          </Section>
        </div>
        {blocked ? (
          <Alert tone="warning" title={t("noWorkspace")}>
            {t("noWorkspaceBody")}
          </Alert>
        ) : (
          <Card className="p-5 sm:p-6">
            <ActionForm action={book} className="grid gap-5">
              <input type="hidden" name="hold_id" value={id} />
              <AreaField name="pre_session_goal" label={t("goal")} hint={t("goalHint")} rows={5} required minLength={10} maxLength={4000} />
              {held.intake_questions.map((question, index) => (
                <AreaField key={index} name="answers" label={question} rows={2} maxLength={1000} />
              ))}
              <div className="grid gap-2">
                <Label>{t("files")}</Label>
                <FilesField name="file_ids" />
                <p className="text-xs text-muted">{t("filesHint")}</p>
              </div>
              <SubmitButton size="lg">{held.price_toman ? t("pay") : t("book")}</SubmitButton>
            </ActionForm>
          </Card>
        )}
      </div>
    </>
  );
}
