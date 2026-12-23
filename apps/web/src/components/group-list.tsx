import { Badge } from "@resana/ui/badge";
import { Card } from "@resana/ui/card";
import { getLocale, getTranslations } from "next-intl/server";
import type { components } from "@/lib/api/schema";
import { formatter } from "@/lib/format";
import { AppLink } from "./app-link";

export async function GroupList({ groups }: { groups: components["schemas"]["OfficeHourResponse"][] }) {
  const t = await getTranslations("groups");
  const common = await getTranslations("common");
  const f = formatter(await getLocale());
  return (
    <ul className="grid gap-4 md:grid-cols-2">
      {groups.map((group) => (
        <li key={group.id} className="min-w-0">
          <Card interactive className="relative grid h-full min-w-0 content-start gap-2 p-5 [overflow-wrap:anywhere]">
            <p className="text-sm text-muted">
              <time dateTime={group.start_time_utc}>{f.dateTime(group.start_time_utc)}</time>
            </p>
            <h3 className="font-semibold">
              <AppLink href={`/office-hours/${group.id}`} className="after:absolute after:inset-0">
                <bdi>{group.topic}</bdi>
              </AppLink>
            </h3>
            <p className="text-sm">{t("by", { name: group.mentor_name })}</p>
            <div className="mt-2 flex flex-wrap items-center gap-2">
              <Badge tone="outline">{t("seats", { left: f.number(group.remaining_seats), all: f.number(group.capacity) })}</Badge>
              <Badge tone="outline">{group.price_per_seat_toman ? f.toman(group.price_per_seat_toman) : common("free")}</Badge>
            </div>
          </Card>
        </li>
      ))}
    </ul>
  );
}
