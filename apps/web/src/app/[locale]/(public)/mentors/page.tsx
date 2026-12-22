import { Badge } from "@resana/ui/badge";
import { Button } from "@resana/ui/button";
import { Card } from "@resana/ui/card";
import { EmptyState } from "@resana/ui/empty-state";
import { PageHeader } from "@resana/ui/page-header";
import { Heart } from "lucide-react";
import { getLocale, getTranslations } from "next-intl/server";
import { AppLink } from "@/components/app-link";
import { FilterBar } from "@/components/filter-bar";
import { MentorCard } from "@/components/mentor-card";
import { Pager, param } from "@/components/pager";
import { Disclosure } from "@/components/parts";
import { FragmentSection } from "@/components/fragment-section";
import { ProductFigure } from "@/components/product-figure";
import { Link } from "@/i18n/navigation";
import { api } from "@/lib/api/client";
import { optional, unwrap } from "@/lib/api/server";
import { BRAND_ID } from "@/lib/constants";
import { formatter } from "@/lib/format";
import { pageLocale, type PageProps, titled } from "@/lib/page";
import { getMe } from "@/lib/session";
import { MatchForm } from "./match-form";

export const generateMetadata = titled("mentors");

const PRICES = [500_000, 1_000_000, 2_000_000];
const YEARS = [3, 5, 10];
const SORTS = ["price", "experience", "rating"] as const;

export default async function MentorsPage({ params, searchParams }: PageProps) {
  await pageLocale(params);
  const sp = await searchParams;
  const t = await getTranslations("mentors");
  const match = await getTranslations("match");
  const f = formatter(await getLocale());
  const price = param(sp, "price");
  const years = param(sp, "years");
  const page = unwrap(
    await (await api()).GET("/v1/mentors", {
      params: {
        query: {
          query: param(sp, "q"),
          skill: param(sp, "skill")?.slice(0, 100),
          language: param(sp, "language"),
          free_only: price === "free" || undefined,
          max_price: price && /^\d{1,9}$/.test(price) ? Number(price) : undefined,
          verified: param(sp, "checked") === "1" || undefined,
          min_years: years && /^\d{1,2}$/.test(years) ? Math.min(Number(years), 60) : undefined,
          sort: SORTS.find((value) => value === param(sp, "sort")),
          cursor: param(sp, "cursor"),
          limit: 12,
        },
      },
    }),
  );
  const me = await getMe();
  const kept = me ? optional(await (await api()).GET("/v1/mentors/favourites")) : undefined;
  const favourites = kept && new Set(kept.items.map((mentor) => mentor.id));
  return (
    <>
      <div className="workspace-intro">
        <PageHeader
          title={t("title")}
          description={t("description")}
          actions={
            kept ? (
              <Button asChild variant="outline">
                <AppLink href="/mentors/favourites">
                  <Heart aria-hidden /> {t("favourites", { n: f.number(kept.total) })}
                </AppLink>
              </Button>
            ) : undefined
          }
        />
        <ProductFigure panel />
      </div>
      <FragmentSection id="mentor-search" label={t("search")} className="scroll-mt-24">
        <FilterBar
          search={t("search")}
          selects={[
            { name: "language", label: t("language"), options: [{ value: "fa", label: t("fa") }, { value: "en", label: t("en") }] },
            {
              name: "price",
              label: t("price"),
              options: [
                { value: "free", label: t("freeOnly") },
                ...PRICES.map((value) => ({ value: String(value), label: t("upTo", { price: f.toman(value) }) })),
              ],
            },
            { name: "years", label: t("anyYears"), options: YEARS.map((n) => ({ value: String(n), label: t("yearsAtLeast", { n }) })) },
            { name: "checked", label: t("anyone"), options: [{ value: "1", label: t("verified") }] },
            { name: "sort", label: t("sort.best"), options: SORTS.map((value) => ({ value, label: t(`sort.${value}`) })) },
          ]}
        />
      </FragmentSection>
      {param(sp, "skill") ? (
        <p className="mb-4 flex flex-wrap items-center gap-2 text-sm">
          <Badge tone="outline">{t("bySkill", { skill: param(sp, "skill")?.slice(0, 100) ?? "" })}</Badge>
          <Link className="underline underline-offset-4" href="/mentors">{t("allMentors")}</Link>
        </p>
      ) : null}
      {me ? (
        <div className="mb-5">
          <Disclosure title={match("title")} description={match("body")}>
            <MatchForm skill={param(sp, "skill")?.slice(0, 100)} />
          </Disclosure>
        </div>
      ) : null}
      <FragmentSection id="mentor-results" label={t("title")} className="scroll-mt-24">
        {page.items.length ? (
          <>
            <p className="mb-3 text-sm text-muted">{t("count", { n: page.total })}</p>
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
              {page.items.map((mentor) => (
                <MentorCard key={mentor.id} mentor={mentor} favourite={favourites?.has(mentor.id)} />
              ))}
            </div>
          </>
        ) : (
          <Card>
            <EmptyState art="search" product={BRAND_ID} locale={f.locale} title={t("empty")} description={t("emptyBody")} />
          </Card>
        )}
        <Pager path="/mentors" params={sp} next={page.next_cursor} />
      </FragmentSection>
    </>
  );
}
