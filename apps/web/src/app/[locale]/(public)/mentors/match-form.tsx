"use client";

import { Sparkles } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { useState } from "react";
import { ActionForm, SubmitButton } from "@/components/action-form";
import { AppLink } from "@/components/app-link";
import { AreaField, SelectField, TextField } from "@/components/form-field";
import { formatter } from "@/lib/format";
import { type Match, suggestMentors } from "@/lib/mutations";

export function MatchForm({ skill }: { skill?: string }) {
  const t = useTranslations("match");
  const locale = useLocale();
  const f = formatter(locale);
  const [matches, setMatches] = useState<Match[] | null>(null);
  const reason = ({ code, value }: Match["match_reasons"][number]) => {
    if (!t.has(`reasons.${code}` as never)) return value;
    const shown = code === "next_time" ? f.dateTime(value) : f.digits(value);
    return (t as (key: string, values: { value: string }) => string)(`reasons.${code}`, { value: shown });
  };
  return (
    <div className="grid gap-5">
      <ActionForm action={suggestMentors} keep onSuccess={(result) => setMatches(result.data?.matches ?? [])} className="grid gap-4">
        <AreaField name="role_or_goal" label={t("goal")} hint={t("goalHint")} rows={2} required minLength={3} maxLength={300} />
        <div className="grid items-start gap-4 sm:grid-cols-3">
          <TextField name="skill" label={t("skill")} hint={t("skillHint")} defaultValue={skill} maxLength={100} dir="auto" />
          <SelectField
            name="language"
            label={t("language")}
            defaultValue={locale === "en" ? "en" : "fa"}
            options={[{ value: "fa", label: t("fa") }, { value: "en", label: t("en") }, { value: "any", label: t("any") }]}
          />
          <TextField name="max_budget_toman" label={t("budget")} inputMode="numeric" />
        </div>
        <SubmitButton className="justify-self-start"><Sparkles aria-hidden /> {t("find")}</SubmitButton>
      </ActionForm>
      <div aria-live="polite">
        {matches?.length === 0 ? <p className="text-sm text-muted">{t("none")}</p> : null}
        {matches?.length ? (
          <ol className="divide-y divide-line">
            {matches.map(({ mentor, match_reasons, explanation }) => (
              <li key={mentor.id} className="grid gap-1 py-3">
                <AppLink href={`/mentors/${mentor.id}`} className="font-medium underline-offset-4 hover:underline">
                  {mentor.display_name}
                </AppLink>
                <p className="text-sm text-muted">{mentor.headline}</p>
                <p className="text-sm">{explanation || f.list(match_reasons.map(reason))}</p>
              </li>
            ))}
          </ol>
        ) : null}
      </div>
    </div>
  );
}
