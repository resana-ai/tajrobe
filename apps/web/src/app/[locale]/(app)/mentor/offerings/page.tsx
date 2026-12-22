import { Card } from "@resana/ui/card";
import { EmptyState } from "@resana/ui/empty-state";
import { PageHeader } from "@resana/ui/page-header";
import { Plus } from "lucide-react";
import { getLocale, getTranslations } from "next-intl/server";
import { ActionButton } from "@/components/action-form";
import { Disclosure, Section } from "@/components/parts";
import { BRAND_ID } from "@/lib/constants";
import { formatter } from "@/lib/format";
import { mentorOnly } from "@/lib/mentor";
import { removeOffering } from "@/lib/mutations";
import { pageLocale, type PageProps, titled } from "@/lib/page";
import { OfferingForm } from "./offering-form";

export const generateMetadata = titled("offerings");

export default async function OfferingsPage({ params }: PageProps) {
  await pageLocale(params);
  const offerings = (await mentorOnly()).offerings ?? [];
  const t = await getTranslations("offerings");
  const mentor = await getTranslations("mentor");
  const common = await getTranslations("common");
  const f = formatter(await getLocale());
  return (
    <>
      <PageHeader title={t("title")} description={t("description")} />
      <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <div className="grid gap-4">
          {offerings.length ? (
            offerings.map((o) => (
              <Section
                key={o.id}
                title={o.title}
                description={f.list([
                  o.offering_type === "short_question" ? mentor("question") : mentor("session"),
                  o.offering_type === "short_question" ? mentor("answerIn") : common("minutes", { n: o.duration_minutes }),
                  o.price_toman ? f.toman(o.price_toman) : common("free"),
                ])}
                actions={
                  <ActionButton
                    action={removeOffering}
                    fields={{ id: o.id }}
                    size="sm"
                    variant="ghost"
                    confirm={{ title: `${t("remove")}: ${o.title}`, description: t("removeBody"), label: t("remove"), tone: "danger" }}
                  >
                    {t("remove")}
                  </ActionButton>
                }
              >
                <p className="text-sm">{o.description}</p>
                <Disclosure title={t("edit")}>
                  <OfferingForm offering={o} />
                </Disclosure>
              </Section>
            ))
          ) : (
            <Card>
              <EmptyState art="document" product={BRAND_ID} locale={f.locale} title={t("empty")} description={t("emptyBody")} />
            </Card>
          )}
        </div>
        <Section icon={<Plus aria-hidden />} title={t("addTitle")}>
          <OfferingForm />
        </Section>
      </div>
    </>
  );
}
