import { Card } from "@resana/ui/card";
import { PageHeader } from "@resana/ui/page-header";
import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Refine } from "@/components/refine";
import { ActionForm, SubmitButton } from "@/components/action-form";
import { AppLink } from "@/components/app-link";
import { AreaField, DateField, TextField, TimeField } from "@/components/form-field";
import { mentorOnly } from "@/lib/mentor";
import { planGroup } from "@/lib/mutations";
import { pageLocale, type PageProps } from "@/lib/page";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "groups" });
  return { title: t("new") };
}

export default async function PlanGroupPage({ params }: PageProps) {
  await pageLocale(params);
  const profile = await mentorOnly();
  const t = await getTranslations("groups");
  const common = await getTranslations("common");
  const mentor = await getTranslations("profile");
  return (
    <div className="mx-auto max-w-2xl">
      <PageHeader
        breadcrumbs={[{ label: t("backAll"), href: "/office-hours" }, { label: t("new") }]}
        renderLink={(crumb, children) => <AppLink href={crumb.href}>{children}</AppLink>}
        title={t("new")}
        description={t("description")}
      />
      <Card className="p-5 sm:p-6">
        <ActionForm action={planGroup} className="grid gap-5">
          <TextField name="topic" label={t("topic")} required minLength={5} maxLength={255} />
          <AreaField name="description" label={t("about")} rows={4} required minLength={10} maxLength={4000} />
          <Refine target="description" surface="group-session" field="Description of a group session" />
          <div className="grid gap-5 sm:grid-cols-3">
            <DateField name="date" field="start_time_utc" label={t("date")} hint={common("tehran")} />
            <TimeField name="start" label={t("start")} required />
            <TimeField name="end" field="end_time_utc" label={t("end")} required />
          </div>
          <div className="grid gap-5 sm:grid-cols-2">
            <TextField name="capacity" type="number" min={1} max={20} defaultValue={20} label={t("capacity")} required />
            <TextField name="price" field="price_per_seat_toman" label={t("price")} defaultValue={0} inputMode="numeric" required />
          </div>
          <TextField name="meeting_url" type="url" label={mentor("room")} defaultValue={profile.meeting_url ?? ""} pattern="https://.*" maxLength={500} />
          <SubmitButton size="lg" className="justify-self-start">
            {t("publish")}
          </SubmitButton>
        </ActionForm>
      </Card>
    </div>
  );
}
