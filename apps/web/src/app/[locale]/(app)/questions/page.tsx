import { Button } from "@resana/ui/button";
import { Card } from "@resana/ui/card";
import { EmptyState } from "@resana/ui/empty-state";
import { PageHeader } from "@resana/ui/page-header";
import { Mic } from "lucide-react";
import { getLocale, getTranslations } from "next-intl/server";
import { AppLink } from "@/components/app-link";
import { Pager, param } from "@/components/pager";
import { HistoryFinder } from "@/components/history-finder";
import { ResultFilters } from "@/components/result-filters";
import { Status } from "@/components/status";
import { ProductFigure } from "@/components/product-figure";
import { ViewTabs } from "@/components/view-tabs";
import { api } from "@/lib/api/client";
import { unwrap } from "@/lib/api/server";
import { BRAND_ID } from "@/lib/constants";
import { formatter } from "@/lib/format";
import { historyPage } from "@/lib/history";
import { pageLocale, type PageProps, titled } from "@/lib/page";
import { getMe } from "@/lib/session";
import { Signed } from "@/components/signs";

export const generateMetadata = titled("questions");

export default async function QuestionsPage({ params, searchParams }: PageProps) {
  await pageLocale(params);
  const sp = await searchParams;
  const t = await getTranslations("questions");
  const home = await getTranslations("home");
  const f = formatter(await getLocale());
  const me = await getMe();
  const role = me?.is_mentor && param(sp, "role") === "mentor" ? "mentor" : "mentee";
  const status = await getTranslations("status");
  const fa = f.locale === "fa";
  const page = historyPage(param(sp, "cursor"));
  const { items: questions, next } = page.read(
    unwrap(await (await api()).GET("/v1/questions", { params: { query: { role, ...page.query } } })),
  );
  return (
    <>
      <div className="workspace-intro section-intro">
        <PageHeader title={t("title")} description={t("description")} />
        <ProductFigure panel scene="questions" />
      </div>
      {me?.is_mentor ? (
        <ViewTabs
          label={t("title")}
          current={role}
          items={[
            { value: "mentee", label: t("asked"), href: "/questions" },
            { value: "mentor", label: t("received"), href: "/questions?role=mentor" },
          ]}
        />
      ) : null}
      <HistoryFinder key={role} kind="questions" role={role} fa={f.locale === "fa"} />
      <Card>
        {questions.length ? (
          <ResultFilters
            title={t("title")}
            fa={fa}
            search={fa ? "متن سؤال یا نام" : "Question or name"}
            labels={[fa ? "وضعیت" : "Status"]}
            rows={questions.map(q => ({
              text: [q.question_text || t("voice"), q.role === "mentor" ? q.mentee_name : q.mentor_name].join(" "),
              facets: [status.has(q.status) ? status(q.status) : q.status],
            }))}
          >
            {questions.map((q) => (
              <li key={q.id} className="relative flex flex-wrap items-center gap-x-5 gap-y-2 p-4 hover:bg-surface-2/60 sm:px-6">
                <div className="min-w-0 flex-1 basis-60">
                  <AppLink href={`/questions/${q.id}`} className="line-clamp-2 font-medium after:absolute after:inset-0">
                    {q.question_text || (
                      <span className="inline-flex items-center gap-2">
                        <Mic aria-hidden className="size-4" /> {t("voice")}
                      </span>
                    )}
                  </AppLink>
                  <p className="text-sm text-muted">
                    {q.role === "mentor" ? t("from", { name: q.mentee_name ?? t("anonymous") }) : t("by", { name: q.mentor_name })}
                  </p>
                </div>
                {q.status === "pending" ? <span className="text-sm text-muted">{t("due", { time: f.dateTime(q.deadline_at_utc) })}</span> : null}
                <Status value={q.status} />
              </li>
            ))}
          </ResultFilters>
        ) : (
          <EmptyState
            art="inbox"
            product={BRAND_ID}
            locale={f.locale}
            title={t("empty")}
            description={role === "mentee" ? t("emptyBody") : undefined}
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
        )}
      </Card>
      <Pager path="/questions" params={sp} next={next} />
    </>
  );
}
