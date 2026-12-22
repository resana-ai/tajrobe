import { Card } from "@resana/ui/card";
import { EmptyState } from "@resana/ui/empty-state";
import { PageHeader } from "@resana/ui/page-header";
import { Stat } from "@resana/ui/stat";
import { Table, TBody, TD, TH, THead, TR } from "@resana/ui/table";
import { getLocale, getTranslations } from "next-intl/server";
import { Status } from "@/components/status";
import { api } from "@/lib/api/client";
import { unwrap } from "@/lib/api/server";
import { BRAND_ID } from "@/lib/constants";
import { formatter } from "@/lib/format";
import { mentorOnly } from "@/lib/mentor";
import { pageLocale, type PageProps, titled } from "@/lib/page";

export const generateMetadata = titled("earnings");

export default async function EarningsPage({ params }: PageProps) {
  await pageLocale(params);
  await mentorOnly();
  const t = await getTranslations("earnings");
  const f = formatter(await getLocale());
  const rows = unwrap(await (await api()).GET("/v1/mentors/me/earnings"));
  const sum = (sent: boolean) => rows.filter((r) => (r.status === "processed") === sent).reduce((total, r) => total + r.net_amount_toman, 0);
  return (
    <>
      <PageHeader title={t("title")} description={t("description")} />
      {rows.length ? (
        <div className="grid gap-5">
          <div className="grid gap-4 sm:grid-cols-2">
            <Stat label={t("waiting")} value={f.toman(sum(false))} />
            <Stat label={t("sent")} value={f.toman(sum(true))} />
          </div>
          <Card className="overflow-x-auto p-3">
            <Table aria-label={t("title")}>
              <THead>
                <TR>
                  {(["date", "for", "gross", "share", "net", "state", "ref"] as const).map((key) => (
                    <TH key={key}>{t(key)}</TH>
                  ))}
                </TR>
              </THead>
              <TBody>
                {rows.map((r) => (
                  <TR key={r.id}>
                    <TD mobileLabel={t("date")}>{f.date(r.created_at)}</TD>
                    <TD mobileLabel={t("for")}>{t.has(`kinds.${r.ref_type}` as never) ? t(`kinds.${r.ref_type}` as "kinds.booking") : r.ref_type}</TD>
                    <TD mobileLabel={t("gross")}>{f.toman(r.gross_amount_toman)}</TD>
                    <TD mobileLabel={t("share")}>{f.toman(r.commission_amount_toman)}</TD>
                    <TD mobileLabel={t("net")} className="font-medium">{f.toman(r.net_amount_toman)}</TD>
                    <TD mobileLabel={t("state")}>
                      <Status value={r.status} />
                    </TD>
                    <TD mobileLabel={t("ref")}>
                      <span dir="ltr">{r.transfer_ref ?? "—"}</span>
                    </TD>
                  </TR>
                ))}
              </TBody>
            </Table>
          </Card>
        </div>
      ) : (
        <Card>
          <EmptyState art="chart" product={BRAND_ID} locale={f.locale} title={t("empty")} description={t("emptyBody")} />
        </Card>
      )}
    </>
  );
}
