import { Button } from "@resana/ui/button";
import { ChevronLeft } from "lucide-react";
import { getTranslations } from "next-intl/server";
import { AppLink } from "./app-link";
import { Signed } from "@/components/signs";

/** Cursor pagination as plain links: `?cursor=` is added to the current filters. */
export async function Pager({
  path,
  params,
  next,
  previous,
}: {
  path: string;
  params: Record<string, string | string[] | undefined>;
  next?: string | null;
  previous?: string;
}) {
  const t = await getTranslations("common");
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (key === "cursor" || value === undefined) continue;
    for (const v of Array.isArray(value) ? value : [value]) query.append(key, v);
  }
  const first = query.toString();
  const hasCursor = typeof params.cursor === "string" && params.cursor !== "";
  if (!next && !hasCursor) return null;
  const withCursor = new URLSearchParams(query);
  if (next) withCursor.set("cursor", next);
  const before = new URLSearchParams(query);
  if (previous) before.set("cursor", previous);
  return (
    <nav aria-label={t("pages")} className="flex flex-wrap items-center gap-2 py-4">
      {hasCursor ? (
        <Button asChild variant="ghost" size="sm">
          <AppLink href={`${path}${first ? `?${first}` : ""}`}>
            <Signed>{t("firstPage")}</Signed>
          </AppLink>
        </Button>
      ) : (
        <span />
      )}
      {previous ? (
        <Button asChild variant="outline" size="sm">
          <AppLink rel="prev" href={`${path}?${before}`}>
            <ChevronLeft aria-hidden className="rtl:rotate-180" />{t("previousPage")}
          </AppLink>
        </Button>
      ) : null}
      {next ? (
        <Button asChild variant="outline" size="sm">
          <AppLink rel="next" className="ms-auto" href={`${path}?${withCursor.toString()}`}>
            {t("nextPage")}
            <ChevronLeft aria-hidden className="ltr:rotate-180" />
          </AppLink>
        </Button>
      ) : null}
    </nav>
  );
}

/** First value of a search param. */
export function param(params: Record<string, string | string[] | undefined>, key: string): string | undefined {
  const value = params[key];
  const first = Array.isArray(value) ? value[0] : value;
  return first === "" ? undefined : first;
}
