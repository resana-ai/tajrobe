import { signInHref } from "@/lib/sign-in-link";
import { Badge } from "@resana/ui/badge";
import { Button } from "@resana/ui/button";
import { CheckboxField } from "@resana/ui/checkbox";
import { PageHeader } from "@resana/ui/page-header";
import { SectionTitle } from "@resana/ui/section-title";
import { CalendarClock, Star } from "lucide-react";
import type { Metadata } from "next";
import { getLocale, getTranslations } from "next-intl/server";
import { ActionButton, ActionForm, SubmitButton } from "@/components/action-form";
import { AppLink } from "@/components/app-link";
import { Favourite } from "@/components/favourite";
import { AreaField, TextField } from "@/components/form-field";
import { GroupList } from "@/components/group-list";
import { Rating, Verified } from "@/components/mentor-card";
import { param } from "@/components/pager";
import { Disclosure, Section, TimeChoice } from "@/components/parts";
import { api } from "@/lib/api/client";
import { optional, unwrap } from "@/lib/api/server";
import { formatter } from "@/lib/format";
import { annual } from "@/lib/holidays";
import { holdTime, reportMentor, unblockMentor, waitForTimes } from "@/lib/mutations";
import { pageLocale, recordId, type RecordProps } from "@/lib/page";
import { getMe } from "@/lib/session";
import { Signed } from "@/components/signs";

export async function generateMetadata({ params }: RecordProps): Promise<Metadata> {
  const mentor = unwrap(await (await api()).GET("/v1/mentors/{mentor_id}", { params: { path: { mentor_id: await recordId(params) } } }));
  return { title: mentor.display_name, description: mentor.headline };
}

export default async function MentorPage({ params, searchParams }: RecordProps) {
  await pageLocale(params);
  const id = await recordId(params);
  const chosen = param(await searchParams, "offering");
  const t = await getTranslations("mentor");
  const groupText = await getTranslations("groups");
  const list = await getTranslations("mentors");
  const common = await getTranslations("common");
  const hours = await getTranslations("hours");
  const f = formatter(await getLocale());
  const client = await api();
  const path = { mentor_id: id };
  const [mentorResult, reviewResult, groupResult, me] = await Promise.all([
    client.GET("/v1/mentors/{mentor_id}", { params: { path } }),
    client.GET("/v1/mentors/{mentor_id}/reviews", { params: { path } }),
    client.GET("/v1/office-hours", { params: { query: { mentor_id: id, limit: 5 } } }),
    getMe(),
  ]);
  const mentor = unwrap(mentorResult);
  const reviews = unwrap(reviewResult);
  const groups = unwrap(groupResult);
  const blocked = me ? optional(await client.GET("/v1/blocks/{mentor_id}", { params: { path } }))?.blocked_by_me : false;
  const offerings = blocked ? [] : (mentor.offerings ?? []);
  const offering = offerings.find((o) => o.id === chosen && o.offering_type === "session_1on1");
  const slots = offering
    ? unwrap(
        await client.GET("/v1/mentors/{mentor_id}/availability", {
          params: { path, query: { timezone: "Asia/Tehran", days_ahead: 14, duration: offering.duration_minutes } },
        }),
      ).slots
    : [];
  const waiting =
    offering && me && !slots.length ? (optional(await client.GET("/v1/mentors/{mentor_id}/waiting", { params: { path } }))?.waiting ?? false) : false;
  const favourite = me && !blocked ? optional(await client.GET("/v1/mentors/favourites"))?.items.some((kept) => kept.id === id) : undefined;
  return (
    <>
      <PageHeader
        breadcrumbs={[{ label: t("back"), href: "/mentors" }, { label: mentor.display_name }]}
        renderLink={(crumb, children) => <AppLink href={crumb.href}>{children}</AppLink>}
        title={mentor.display_name}
        description={mentor.headline}
        actions={favourite === undefined ? undefined : <Favourite wide id={id} name={mentor.display_name} on={favourite} />}
        meta={
          <>
            <span className="text-sm text-muted">{f.list([mentor.company_display, mentor.industry])}</span>
            {mentor.verified_work_email ? <Verified /> : null}
            <span className="text-sm">
              <Rating value={mentor.rating} reviews={mentor.reviews_count} />
            </span>
            {mentor.total_sessions ? <span className="text-sm text-muted">{list("sessionsDone", { n: mentor.total_sessions })}</span> : null}
          </>
        }
      />
      <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <div className="grid gap-5 lg:order-2">
          {blocked ? (
            <Section title={t("blocked")} description={t("blockedHint")}>
              <ActionButton action={unblockMentor} fields={{ mentor_id: id }} success={t("unblocked")} variant="outline" className="justify-self-start">
                {t("unblock")}
              </ActionButton>
            </Section>
          ) : (
            <Section icon={<CalendarClock aria-hidden />} title={t("offers")}>
              {offerings.length ? (
                <ul className="grid gap-3">
                  {offerings.map((o) => (
                    <li key={o.id} className="grid gap-2 rounded-control border border-line p-4 aria-current:border-fg" aria-current={o.id === offering?.id || undefined}>
                      <div className="flex items-start justify-between gap-3">
                        <h3 className="font-medium">{o.title}</h3>
                        <strong className="shrink-0 text-sm">{o.price_toman ? f.toman(o.price_toman) : common("free")}</strong>
                      </div>
                      <p className="text-sm text-muted">{o.description}</p>
                      <div className="flex flex-wrap items-center gap-2">
                        <Badge tone="outline">
                          {o.offering_type === "short_question" ? t("answerIn") : common("minutes", { n: o.duration_minutes })}
                        </Badge>
                        <Badge tone="outline">{list(o.language === "both" ? "both" : o.language === "en" ? "en" : "fa")}</Badge>
                        <Button asChild size="sm" variant={o.id === offering?.id ? "outline" : "primary"} className="ms-auto">
                          {o.offering_type === "short_question" ? (
                            <AppLink href={`/questions/new?mentor=${id}&offering=${o.id}`}>{t("ask")}</AppLink>
                          ) : (
                            <AppLink href={`/mentors/${id}?offering=${o.id}#times`}>{t("choose")}</AppLink>
                          )}
                        </Button>
                      </div>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-muted">{t("noOffers")}</p>
              )}
            </Section>
          )}
          {offering ? (
            <div id="times" className="scroll-mt-20">
              <Section title={t("times")} description={common("tehran")}>
                {slots.some((slot) => !annual(slot.jalali_date.slice(0, 4))) ? (
                  <p className="text-sm leading-7 text-muted">{hours("checkDate")}</p>
                ) : null}
                {slots.length ? (
                  me ? (
                    <ActionForm action={holdTime} className="grid gap-4">
                      <input type="hidden" name="offering_id" value={offering.id} />
                      <TimeChoice slots={slots} f={f} />
                      <p className="text-sm text-muted">{t("holdHint")}</p>
                      <SubmitButton>{t("hold")}</SubmitButton>
                    </ActionForm>
                  ) : (
                    <div className="grid gap-4">
                      <TimeChoice slots={slots} f={f} />
                      <Button asChild>
                        <a href={signInHref(f.locale, `/mentors/${id}?offering=${offering.id}`)}>
                          <Signed>{t("signInToBook")}</Signed>
                        </a>
                      </Button>
                    </div>
                  )
                ) : (
                  <div className="grid gap-3">
                    <p className="text-sm text-muted">{t("noTimes")}</p>
                    {me ? (
                      <ActionButton action={waitForTimes} fields={{ mentor_id: id, wait: String(!waiting) }} variant={waiting ? "ghost" : "primary"} className="justify-self-start">
                        {waiting ? t("stopWaiting") : t("wait")}
                      </ActionButton>
                    ) : (
                      <Button asChild className="justify-self-start">
                        <a href={signInHref(f.locale, `/mentors/${id}?offering=${offering.id}`)}>
                          <Signed>{t("signInToWait")}</Signed>
                        </a>
                      </Button>
                    )}
                    <p className="text-sm text-muted">{waiting ? t("waitingNow") : t("waitHint")}</p>
                  </div>
                )}
              </Section>
            </div>
          ) : null}
        </div>
        <div className="grid gap-5">
          <Section title={t("about")}>
            <p className="whitespace-pre-line leading-8">{mentor.bio}</p>
            {mentor.skills?.length ? (
              <ul className="flex flex-wrap gap-2" aria-label={t("skills")}>
                {mentor.skills.map((skill) => (
                  <li key={skill}>
                    <Badge tone="outline">{skill}</Badge>
                  </li>
                ))}
              </ul>
            ) : null}
          </Section>
          {!blocked && groups.length ? (
            <section className="grid gap-3">
              <SectionTitle className="font-semibold">{t("groups")}</SectionTitle>
              <GroupList groups={groups.slice(0, 4)} />
              {groups.length > 4 ? (
                <AppLink className="justify-self-start text-sm underline underline-offset-4" href={`/office-hours?mentor_id=${id}`}>
                  {groupText("seeAll")}
                </AppLink>
              ) : null}
            </section>
          ) : null}
          <Section title={t("reviews")}>
            {reviews.length ? (
              <ul className="divide-y divide-line">
                {reviews.map((review) => (
                  <li key={review.id} className="grid gap-1 py-3 first:pt-0 last:pb-0">
                    <div className="flex items-center justify-between gap-3 text-sm text-muted">
                      <span className="inline-flex items-center gap-1 text-fg" aria-label={list("reviewRating", { n: f.number(review.rating) })}>
                        <Star aria-hidden className="size-4" /> {f.number(review.rating)}
                      </span>
                      <time dateTime={review.created_at}>{f.date(review.created_at)}</time>
                    </div>
                    <p dir="auto">{review.review_text}</p>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-muted">{t("noReviews")}</p>
            )}
          </Section>
          {me ? (
            <Disclosure title={t("report")} description={t("reportBody")}>
              <ActionForm action={reportMentor} success={common("sent")} reset className="grid gap-4">
                <input type="hidden" name="mentor_id" value={id} />
                <TextField name="reason" label={common("reason")} required minLength={3} maxLength={100} />
                <AreaField name="details" label={common("details")} required minLength={10} maxLength={2000} />
                {blocked ? null : <CheckboxField name="block" label={t("block")} description={t("blockHint")} />}
                <SubmitButton variant="outline">{common("send")}</SubmitButton>
              </ActionForm>
            </Disclosure>
          ) : null}
        </div>
      </div>
    </>
  );
}
