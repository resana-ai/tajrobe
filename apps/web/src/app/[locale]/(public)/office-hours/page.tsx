import { Button } from "@resana/ui/button";
import { Card } from "@resana/ui/card";
import { EmptyState } from "@resana/ui/empty-state";
import { PageHeader } from "@resana/ui/page-header";
import { getLocale, getTranslations } from "next-intl/server";
import { AppLink } from "@/components/app-link";
import { FilterBar } from "@/components/filter-bar";
import { GroupList } from "@/components/group-list";
import { Pager, param } from "@/components/pager";
import { ProductFigure } from "@/components/product-figure";
import { api } from "@/lib/api/client";
import { unwrap } from "@/lib/api/server";
import { BRAND_ID } from "@/lib/constants";
import { formatter } from "@/lib/format";
import { pageLocale, type PageProps, titled } from "@/lib/page";
import { getMe } from "@/lib/session";
import { Signed } from "@/components/signs";

export const generateMetadata = titled("groups");

const pageSize = 20;

export default async function GroupsPage({ params, searchParams }: PageProps) {
  await pageLocale(params);
  const t = await getTranslations("groups");
  const common = await getTranslations("common");
  const f = formatter(await getLocale());
  const sp = await searchParams;
  const q = param(sp, "q")?.trim().slice(0, 160);
  const chosenPrice = param(sp, "price");
  const price = chosenPrice === "free" || chosenPrice === "paid" ? chosenPrice : undefined;
  const available = param(sp, "available") === "true";
  const mentor = param(sp, "mentor_id");
  const mentorId = mentor && /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(mentor) ? mentor : undefined;
  const cursor = Number(param(sp, "cursor"));
  const offset = cursor > 0 && cursor <= 100_000 && cursor % pageSize === 0 ? cursor : 0;
  const result = await (await api()).GET("/v1/office-hours", {
    params: { query: { q, price, available, mentor_id: mentorId, offset, limit: pageSize } },
  });
  const groups = unwrap(result);
  const total = Number(result.response.headers.get("x-total-count") ?? groups.length);
  const filtered = Boolean(q || price || available || mentorId || offset);
  const query = { q, price, available: available ? "true" : undefined, mentor_id: mentorId };
  const all = new URLSearchParams();
  if (q) all.set("q", q);
  if (price) all.set("price", price);
  if (available) all.set("available", "true");
  const me = await getMe();
  const plan = me?.is_mentor ? (
    <Button asChild>
      <AppLink href="/mentor/group">
        <Signed>{t("new")}</Signed>
      </AppLink>
    </Button>
  ) : null;
  return (
    <>
      <div className="workspace-intro">
        <PageHeader title={t("title")} description={t("description")} actions={plan} />
        <ProductFigure panel scene="groups" />
      </div>
      <FilterBar
        search={t("search")}
        searchMaxLength={160}
        selects={[
          { name: "price", label: t("allPrices"), options: [{ value: "free", label: common("free") }, { value: "paid", label: t("paid") }] },
          { name: "available", label: t("availability"), options: [{ value: "true", label: t("openSeats") }] },
        ]}
      />
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2 text-sm">
        {groups.length ? (
          <p role="status" className="text-muted">
            {t("matches", { first: f.number(offset + 1), last: f.number(offset + groups.length), total: f.number(total) })}
          </p>
        ) : null}
        {mentorId ? (
          <AppLink href={all.size ? `/office-hours?${all}` : "/office-hours"} className="underline underline-offset-4">
            {t("allMentors")}
          </AppLink>
        ) : null}
      </div>
      {groups.length ? (
        <GroupList groups={groups} />
      ) : (
        <Card>
          <EmptyState
            art={filtered ? "search" : "people"}
            product={BRAND_ID}
            locale={f.locale}
            title={filtered ? t("noMatch") : t("empty")}
            description={filtered ? t("tryAgain") : t("emptyBody")}
          />
        </Card>
      )}
      <Pager
        path="/office-hours"
        params={{ ...query, cursor: offset ? String(offset) : undefined }}
        previous={offset > pageSize ? String(offset - pageSize) : undefined}
        next={offset + pageSize < total && offset < 100_000 ? String(offset + pageSize) : undefined}
      />
    </>
  );
}
