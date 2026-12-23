import { Avatar } from "@resana/ui/avatar";
import { Badge } from "@resana/ui/badge";
import { Card } from "@resana/ui/card";
import { BadgeCheck, Star } from "lucide-react";
import { getLocale, getTranslations } from "next-intl/server";
import type { components } from "@/lib/api/schema";
import { formatter } from "@/lib/format";
import { AppLink } from "./app-link";
import { Favourite } from "./favourite";

export async function Verified() {
  const t = await getTranslations("mentors");
  return (
    <Badge tone="product">
      <BadgeCheck aria-hidden /> {t("verified")}
    </Badge>
  );
}

/** The average of what people gave, with how many they are. Without a review it says so. */
export async function Rating({ value, reviews }: { value?: number | null; reviews?: number }) {
  const t = await getTranslations("mentors");
  const f = formatter(await getLocale());
  if (!value || !reviews) return <span>{t("noReviews")}</span>;
  return (
    <span className="inline-flex items-center gap-1" aria-label={t("rating", { n: f.number(value), count: reviews })}>
      <Star aria-hidden className="size-4" /> {f.number(value)} <span className="text-muted">({f.number(reviews)})</span>
    </span>
  );
}

export async function MentorCard({ mentor, favourite }: { mentor: components["schemas"]["MentorSummary"]; favourite?: boolean }) {
  const t = await getTranslations("mentors");
  const common = await getTranslations("common");
  const f = formatter(await getLocale());
  return (
    <Card interactive className="relative flex flex-col gap-4 p-5">
      <div className="flex items-start gap-3">
        <Avatar name={mentor.display_name} />
        <div className="min-w-0">
          <h2 className="font-semibold">
            <AppLink href={`/mentors/${mentor.id}`} className="after:absolute after:inset-0">
              {mentor.display_name}
            </AppLink>
          </h2>
          <p className="text-sm text-muted">{mentor.company_display}</p>
        </div>
        {favourite === undefined ? null : (
          <div className="relative z-10 -me-2 -mt-2 ms-auto">
            <Favourite id={mentor.id} name={mentor.display_name} on={favourite} />
          </div>
        )}
      </div>
      <p className="line-clamp-2 text-sm">{mentor.headline}</p>
      {mentor.skills?.length ? (
        <ul className="flex flex-wrap gap-1.5">
          {mentor.skills.slice(0, 4).map((skill) => (
            <li key={skill}>
              <Badge tone="outline">{skill}</Badge>
            </li>
          ))}
        </ul>
      ) : null}
      <div className="mt-auto flex flex-wrap items-center gap-x-4 gap-y-2 border-t border-line pt-3 text-sm">
        <strong>{mentor.starting_price_toman ? t("from", { price: f.toman(mentor.starting_price_toman) }) : common("free")}</strong>
        <Rating value={mentor.rating} reviews={mentor.reviews_count} />
        {mentor.verified_work_email ? <BadgeCheck className="size-4" aria-label={t("verified")} role="img" /> : null}
      </div>
    </Card>
  );
}
