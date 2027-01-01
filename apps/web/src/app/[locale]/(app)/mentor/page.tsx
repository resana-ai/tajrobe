import { Alert } from "@resana/ui/alert";
import { Button } from "@resana/ui/button";
import { Card } from "@resana/ui/card";
import { todayIsoInTehran } from "@resana/ui/jalali";
import { PageHeader } from "@resana/ui/page-header";
import { SwitchField } from "@resana/ui/switch";
import { CalendarOff } from "lucide-react";
import { getLocale, getTranslations } from "next-intl/server";
import { Refine } from "@/components/refine";
import { ActionForm, SubmitButton } from "@/components/action-form";
import { AppLink } from "@/components/app-link";
import { AreaField, DateField, SelectField, TextField } from "@/components/form-field";
import { Verified } from "@/components/mentor-card";
import { Section } from "@/components/parts";
import { ProductFigure } from "@/components/product-figure";
import { formatter } from "@/lib/format";
import { saveProfile, setAway } from "@/lib/mutations";
import { myProfile } from "@/lib/mentor";
import { pageLocale, type PageProps, titled } from "@/lib/page";
import { getMe } from "@/lib/session";
import { WorkEmail } from "./work-email";
import { Signed } from "@/components/signs";

export const generateMetadata = titled("profile");

const ZONES = ["Asia/Tehran", "Asia/Dubai", "Europe/Istanbul", "Europe/Berlin", "Europe/London", "America/Toronto", "America/Los_Angeles", "Australia/Sydney"];

export default async function ProfilePage({ params }: PageProps) {
  await pageLocale(params);
  const t = await getTranslations("profile");
  const common = await getTranslations("common");
  const f = formatter(await getLocale());
  const profile = await myProfile();
  const me = await getMe();
  const zones = profile && !ZONES.includes(profile.timezone) ? [profile.timezone, ...ZONES] : ZONES;
  return (
    <>
      <div className="workspace-intro">
        <PageHeader
          title={profile ? t("title") : t("applyTitle")}
          description={profile ? t("body") : t("applyBody")}
          actions={
            profile?.is_active && !profile.vacation_mode ? (
              <Button asChild variant="outline">
                <AppLink href={`/mentors/${profile.id}`}>
                  <Signed>{t("see")}</Signed>
                </AppLink>
              </Button>
            ) : null
          }
        />
        <ProductFigure panel scene={profile ? "mentor" : "home"} />
      </div>
      {profile && !profile.is_active ? (
        <Alert tone="warning" className="mb-5">
          {t("suspended")}
        </Alert>
      ) : null}
      <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <Card className="p-5 sm:p-6">
          <ActionForm action={saveProfile} success={common("saved")} className="grid gap-5">
            <input type="hidden" name="exists" value={String(Boolean(profile))} />
            <TextField name="display_name" label={t("name")} defaultValue={profile?.display_name ?? me?.name} required minLength={2} maxLength={100} />
            <TextField name="headline" placeholder={t("headlineEx")} label={t("headline")} defaultValue={profile?.headline} required minLength={5} maxLength={200} />
            <AreaField name="bio" label={t("bio")} defaultValue={profile?.bio} rows={6} required minLength={10} />
            <Refine target="bio" surface="mentor-bio" field="A mentor's introduction" />
            <div className="grid gap-5 sm:grid-cols-2">
              <TextField name="industry" placeholder={t("industryEx")} label={t("industry")} defaultValue={profile?.industry} required minLength={2} maxLength={100} />
              <TextField name="years_experience" label={t("years")} defaultValue={profile?.years_experience} inputMode="numeric" />
              <TextField name="company_name" placeholder={t("companyEx")} label={t("company")} defaultValue={profile?.company_name ?? ""} maxLength={100} />
              <SelectField
                name="company_display_mode"
                label={t("companyMode")}
                defaultValue={profile?.company_display_mode ?? "named"}
                options={(["named", "industry_only", "hidden"] as const).map((value) => ({ value, label: t(value) }))}
              />
            </div>
            <TextField name="skills" placeholder={t("skillsEx")} label={t("skills")} defaultValue={profile?.skills?.join(f.locale === "en" ? ", " : "، ")} />
            <SelectField name="timezone" label={t("zone")} defaultValue={profile?.timezone ?? "Asia/Tehran"} options={zones.map((value) => ({ value, label: `${f.zone(value)} (${value.split("/")[1]?.replace("_", " ")})` }))} />
            <TextField name="meeting_url" type="url" label={t("room")} hint={t(profile?.automatic_room ? "roomAuto" : "roomHint")} defaultValue={profile?.meeting_url ?? ""} pattern="https://.*" maxLength={500} />
            <TextField name="sheba_payee_id" label={t("sheba")} hint={t("shebaHint")} defaultValue={profile?.sheba_payee_id ?? ""} ltr placeholder="IR" />
            <SubmitButton size="lg" className="justify-self-start">
              {profile ? common("save") : t("create")}
            </SubmitButton>
          </ActionForm>
        </Card>
        {profile ? (
          <div className="grid gap-5">
            <Section title={t("email")} description={profile.verified_work_email ? t("emailDone", { domain: profile.work_email_domain ?? "" }) : t("emailBody")}>
              {profile.verified_work_email ? <Verified /> : <WorkEmail />}
            </Section>
            <Section icon={<CalendarOff aria-hidden />} title={t("away")} description={t("awayBody")}>
              <ActionForm action={setAway} success={common("saved")} className="grid gap-4">
                <SwitchField key={String(profile.vacation_mode)} name="away" label={t("awaySwitch")} defaultChecked={profile.vacation_mode} />
                <DateField
                  key={profile.vacation_return_date ?? "no-return"}
                  name="until"
                  field="vacation_return_date"
                  label={t("awayUntil")}
                  defaultValue={profile.vacation_return_date ? todayIsoInTehran(new Date(profile.vacation_return_date)) : null}
                />
                <SubmitButton variant="outline" className="justify-self-start">
                  {common("save")}
                </SubmitButton>
              </ActionForm>
            </Section>
          </div>
        ) : null}
      </div>
    </>
  );
}
