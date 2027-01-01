import { Card } from "@resana/ui/card";
import { CopyButton } from "@resana/ui/copy-button";
import { PageHeader } from "@resana/ui/page-header";
import { getLocale, getTranslations } from "next-intl/server";
import { Section } from "@/components/parts";
import { api } from "@/lib/api/client";
import { unwrap } from "@/lib/api/server";
import { formatter } from "@/lib/format";
import { annual, solarYear } from "@/lib/holidays";
import { mentorOnly } from "@/lib/mentor";
import { pageLocale, type PageProps, rightNow, titled } from "@/lib/page";
import { HoursForm } from "./hours-form";

export const generateMetadata = titled("hours");

export default async function HoursPage({ params }: PageProps) {
  await pageLocale(params);
  await mentorOnly();
  const t = await getTranslations("hours");
  const f = formatter(await getLocale());
  const hours = unwrap(await (await api()).GET("/v1/mentors/me/availability"));
  const first = hours.rules[0];
  const now = rightNow();
  const horizon = [solarYear(new Date(now)), solarYear(new Date(now + 60 * 86_400_000))];
  const missing = [...new Set(horizon)].filter((year) => !annual(year));
  return (
    <>
      <PageHeader title={t("title")} description={t("description", { zone: f.zone(hours.timezone) })} />
      <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <Card className="p-5 sm:p-6">
          {missing.length ? (
            <p className="mb-4 border-s-2 border-line-strong ps-3 text-sm leading-7 text-muted">
              {t("calendarMissing", { years: f.list(missing.map((year) => f.digits(year))) })}
            </p>
          ) : null}
          <HoursForm
            rules={hours.rules.map((rule) => ({ day: rule.day_of_week, start: rule.start_time_local, end: rule.end_time_local, buffer: rule.buffer_minutes, max: rule.daily_max_sessions }))}
            buffer={first?.buffer_minutes ?? 15}
            max={first?.daily_max_sessions ?? 4}
            daysOff={hours.exceptions.filter((e) => !e.is_available).map((e) => ({ date: e.exception_date, reason: e.reason ?? "" }))}
            openings={hours.exceptions.filter((e) => e.is_available)}
          />
        </Card>
        <Section title={t("feed")} description={hours.calendar_feed_url ? t("feedBody") : t("noFeed")}>
          {hours.calendar_feed_url ? <CopyButton text={hours.calendar_feed_url} label={t("copy")} className="justify-self-start" /> : null}
        </Section>
      </div>
    </>
  );
}
