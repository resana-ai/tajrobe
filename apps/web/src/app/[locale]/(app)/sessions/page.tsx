import { Button } from "@resana/ui/button";
import { Card } from "@resana/ui/card";
import { EmptyState } from "@resana/ui/empty-state";
import { PageHeader } from "@resana/ui/page-header";
import { getLocale, getTranslations } from "next-intl/server";
import { AppLink } from "@/components/app-link";
import { CopilotReview } from "@/components/copilot-review";
import { Pager, param } from "@/components/pager";
import { ProductFigure } from "@/components/product-figure";
import { HistoryFinder } from "@/components/history-finder";
import { ResultFilters } from "@/components/result-filters";
import { Status } from "@/components/status";
import { ViewTabs } from "@/components/view-tabs";
import { api } from "@/lib/api/client";
import type { components } from "@/lib/api/schema";
import { unwrap } from "@/lib/api/server";
import { BRAND_ID } from "@/lib/constants";
import { copilotContext } from "@/lib/copilot";
import { formatter } from "@/lib/format";
import { historyPage } from "@/lib/history";
import { pageLocale, type PageProps, rightNow, titled } from "@/lib/page";
import { getMe } from "@/lib/session";
import { Signed } from "@/components/signs";

export const generateMetadata = titled("sessions");

type Booking = components["schemas"]["BookingDetailResponse"];
const AHEAD = ["awaiting_payment", "confirmed", "in_progress"];

async function List({ entries }: { entries: { period: string; booking: Booking }[] }) {
  const t = await getTranslations("sessions");
  const f = formatter(await getLocale());
  const status = await getTranslations("status");
  const fa = f.locale === "fa";
  return (
    <ResultFilters
      title={t("title")}
      fa={fa}
      layout="groups"
      search={fa ? "موضوع، نام یا تاریخ" : "Topic, name or date"}
      labels={fa ? ["بازهٔ زمانی", "وضعیت"] : ["Period", "Status"]}
      rows={entries.map(({ period, booking: b }) => ({
        text: [b.offering_title, b.role === "mentor" ? b.mentee_name : b.mentor_name, f.day(b.start_time_utc), f.time(b.start_time_utc)].join(" "),
        facets: [period, status.has(b.status) ? status(b.status) : b.status],
      }))}
    >
      {entries.map(({ booking: b }) => (
        <li key={b.id} className="relative flex flex-wrap items-center gap-x-5 gap-y-2 rounded-xl border border-line bg-surface p-4 hover:bg-surface-2/60">
          <time dateTime={b.start_time_utc} className="w-40 shrink-0 text-sm">
            <span className="block font-medium">{f.day(b.start_time_utc)}</span>
            <span className="text-muted">{f.time(b.start_time_utc)}</span>
          </time>
          <div className="min-w-0 flex-1 basis-52">
            <AppLink href={`/sessions/${b.id}`} className="font-medium after:absolute after:inset-0">
              {b.offering_title}
            </AppLink>
            <p className="text-sm text-muted">{t("with", { name: b.role === "mentor" ? (b.mentee_name ?? t("someone")) : b.mentor_name })}</p>
          </div>
          <Status value={b.status} />
        </li>
      ))}
    </ResultFilters>
  );
}

export default async function SessionsPage({ params, searchParams }: PageProps) {
  await pageLocale(params);
  const sp = await searchParams;
  const t = await getTranslations("sessions");
  const home = await getTranslations("home");
  const f = formatter(await getLocale());
  const me = await getMe();
  const role = me?.is_mentor && param(sp, "role") === "mentor" ? "mentor" : "mentee";
  const page = historyPage(param(sp, "cursor"));
  const { items: bookings, next } = page.read(
    unwrap(await (await api()).GET("/v1/bookings", { params: { query: { role, ...page.query } } })),
  );
  const now = rightNow();
  const open = bookings.filter((b) => AHEAD.includes(b.status)).sort((a, b) => a.start_time_utc.localeCompare(b.start_time_utc));
  // nobody has closed it yet: it is not ahead any more, and the mentor can still write the notes
  const over = open.filter((b) => Date.parse(b.end_time_utc) <= now);
  const ahead = open.filter((b) => Date.parse(b.end_time_utc) > now);
  const past = bookings.filter((b) => !AHEAD.includes(b.status));
  return (
    <>
      <div className="workspace-intro">
        <PageHeader title={t("title")} description={t("description")} />
        <ProductFigure panel scene="sessions" />
      </div>
      <CopilotReview locale={f.locale} context={copilotContext(me?.org_id, me?.orgs)} />
      {me?.is_mentor ? (
        <ViewTabs
          label={t("title")}
          current={role}
          items={[
            { value: "mentee", label: t("asMentee"), href: "/sessions" },
            { value: "mentor", label: t("asMentor"), href: "/sessions?role=mentor" },
          ]}
        />
      ) : null}
      <HistoryFinder key={role} kind="bookings" role={role} fa={f.locale === "fa"} />
      {bookings.length ? (
        <List entries={[
          ...over.map(booking => ({ period: t("over"), booking })),
          ...ahead.map(booking => ({ period: t("ahead"), booking })),
          ...past.map(booking => ({ period: t("past"), booking })),
        ]} />
      ) : (
        <Card>
          <EmptyState
            art="calendar"
            product={BRAND_ID}
            locale={f.locale}
            title={t("empty")}
            description={role === "mentor" ? t("emptyMentor") : t("emptyBody")}
            actions={
              role === "mentee" ? (
                <Button asChild>
                  <AppLink href="/mentors">
                    <Signed>{home("find")}</Signed>
                  </AppLink>
                </Button>
              ) : null
            }
          />
        </Card>
      )}
      <Pager path="/sessions" params={sp} next={next} />
    </>
  );
}
