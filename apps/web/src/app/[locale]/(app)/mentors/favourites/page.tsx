import { Button } from "@resana/ui/button";
import { Card } from "@resana/ui/card";
import { EmptyState } from "@resana/ui/empty-state";
import { PageHeader } from "@resana/ui/page-header";
import { getLocale, getTranslations } from "next-intl/server";
import { AppLink } from "@/components/app-link";
import { MentorCard } from "@/components/mentor-card";
import { ProductFigure } from "@/components/product-figure";
import { api } from "@/lib/api/client";
import { unwrap } from "@/lib/api/server";
import { BRAND_ID } from "@/lib/constants";
import { formatter } from "@/lib/format";
import { pageLocale, type PageProps, titled } from "@/lib/page";
import { Signed } from "@/components/signs";

export const generateMetadata = titled("favourites");

/** The mentors a person kept, also those who are away now. */
export default async function FavouritesPage({ params }: PageProps) {
  await pageLocale(params);
  const t = await getTranslations("favourites");
  const f = formatter(await getLocale());
  const { items } = unwrap(await (await api()).GET("/v1/mentors/favourites"));
  return (
    <>
      <div className="workspace-intro">
        <PageHeader
          breadcrumbs={[{ label: t("back"), href: "/mentors" }, { label: t("title") }]}
          renderLink={(crumb, children) => <AppLink href={crumb.href}>{children}</AppLink>}
          title={t("title")}
          description={t("description")}
        />
        <ProductFigure panel />
      </div>
      {items.length ? (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {items.map((mentor) => (
            <MentorCard key={mentor.id} mentor={mentor} favourite />
          ))}
        </div>
      ) : (
        <Card>
          <EmptyState
            device="people"
            product={BRAND_ID}
            locale={f.locale}
            title={t("empty")}
            description={t("emptyBody")}
            actions={
              <Button asChild>
                <AppLink href="/mentors">
                  <Signed>{t("back")}</Signed>
                </AppLink>
              </Button>
            }
          />
        </Card>
      )}
    </>
  );
}
