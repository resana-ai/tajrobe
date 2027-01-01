"use client";

import { Button } from "@resana/ui/button";
import { CheckboxField } from "@resana/ui/checkbox";
import { DatePicker } from "@resana/ui/date-picker";
import { Input } from "@resana/ui/input";
import { SectionTitle } from "@resana/ui/section-title";
import { Plus, X } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { useRef, useState } from "react";
import { ActionForm, SubmitButton } from "@/components/action-form";
import { TextField, TimeSelect } from "@/components/form-field";
import type { components } from "@/lib/api/schema";
import { formatter } from "@/lib/format";
import { holidayDates } from "@/lib/holidays";
import { saveHours } from "@/lib/mutations";

interface Rule {
  key: number;
  day: number;
  start: string;
  end: string;
  buffer?: number;
  max?: number;
}

const DAYS = [0, 1, 2, 3, 4, 5, 6] as const;

export function HoursForm({ rules, buffer, max, daysOff, openings = [] }: {
  rules: Omit<Rule, "key">[];
  buffer: number;
  max: number;
  daysOff: { date: string; reason: string }[];
  openings?: components["schemas"]["AvailabilityExceptionItem"][];
}) {
  const t = useTranslations("hours");
  const common = useTranslations("common");
  const f = formatter(useLocale());
  const next = useRef(rules.length);
  const [weekly, setWeekly] = useState({ buffer: String(buffer), max: String(max) });
  const [rows, setRows] = useState<(Rule & { draftBuffer?: string; draftMax?: string })[]>(
    () => rules.map((rule, key) => ({ ...rule, key })),
  );
  const remember = (key: number, field: "draftBuffer" | "draftMax", value: string) => {
    setRows((current) => current.map((item) => (item.key === key ? { ...item, [field]: value } : item)));
  };
  const [off, setOff] = useState(daysOff);
  const [special, setSpecial] = useState(openings);
  const [each, setEach] = useState(rules.some((rule) => (rule.buffer ?? buffer) !== buffer || (rule.max ?? max) !== max));
  const add = (day: number) => {
    next.current += 1;
    const key = next.current;
    setRows((all) => [...all, { key, day, start: "17:00", end: "20:00" }]);
  };
  return (
    <ActionForm action={saveHours} success={common("saved")} keep className="grid gap-6">
      <ul className="divide-y divide-line">
        {DAYS.map((day) => {
          const own = rows.filter((row) => row.day === day);
          return (
            <li key={day} className="grid gap-3 py-4 first:pt-0 sm:grid-cols-[7rem_minmax(0,1fr)_auto] sm:items-start">
              <h2 className="pt-2 font-medium">{t(`days.${day}`)}</h2>
              <div className="grid gap-2">
                {own.length ? (
                  own.map((row) => (
                    <div key={row.key} className="grid grid-cols-[minmax(6.25rem,7rem)_1.25rem_minmax(6.25rem,7rem)_2.5rem] items-center justify-start gap-2 text-sm">
                      <input type="hidden" name="rule_day" value={day} />
                      <TimeSelect name="rule_start" defaultValue={row.start} aria-label={f.list([t(`days.${day}`), t("from")])} required />
                      <span className="text-muted">{t("to")}</span>
                      <TimeSelect name="rule_end" defaultValue={row.end} aria-label={f.list([t(`days.${day}`), t("to")])} required />
                      <Button variant="ghost" size="icon" aria-label={t("remove")} onClick={() => setRows((all) => all.filter((r) => r.key !== row.key))}>
                        <X aria-hidden />
                      </Button>
                      {each ? (
                        <div className="col-span-full grid grid-cols-2 gap-2">
                          <input type="hidden" name="range_key" value={row.key} />
                          <TextField
                            name="buffer_minutes" type="number" min={0} max={60} required
                            label={t("bufferShort")} field={`buffer_minutes.${row.key}`}
                            defaultValue={row.draftBuffer ?? (row.buffer !== undefined && row.buffer !== buffer ? row.buffer : weekly.buffer)}
                            onChange={(event) => remember(row.key, "draftBuffer", event.currentTarget.value)}
                          />
                          <TextField
                            name="daily_max_sessions" type="number" min={1} max={12} required
                            label={t("maxShort")} field={`daily_max_sessions.${row.key}`}
                            defaultValue={row.draftMax ?? (row.max !== undefined && row.max !== max ? row.max : weekly.max)}
                            onChange={(event) => remember(row.key, "draftMax", event.currentTarget.value)}
                          />
                        </div>
                      ) : null}
                    </div>
                  ))
                ) : (
                  <p className="pt-2 text-sm text-muted">{t("closed")}</p>
                )}
              </div>
              <Button variant="outline" size="sm" className="justify-self-start" aria-label={`${t("add")}: ${t(`days.${day}`)}`} onClick={() => add(day)}>
                <Plus aria-hidden /> {t("add")}
              </Button>
            </li>
          );
        })}
      </ul>
      <div className="border-t border-line pt-6">
        <CheckboxField label={t("each")} description={t("eachHint")} checked={each} onCheckedChange={(on) => setEach(on === true)} />
      </div>
      <div className="grid gap-4 sm:grid-cols-2" hidden={each}>
        {each ? null : (
          <>
            <TextField
              name="buffer_minutes" type="number" min={0} max={60} label={t("buffer")} required
              defaultValue={weekly.buffer}
              onChange={(event) => setWeekly({ ...weekly, buffer: event.currentTarget.value })}
            />
            <TextField
              name="daily_max_sessions" type="number" min={1} max={12} label={t("max")} required
              defaultValue={weekly.max}
              onChange={(event) => setWeekly({ ...weekly, max: event.currentTarget.value })}
            />
          </>
        )}
      </div>
      {special.length ? (
        <div className="grid gap-3 border-t border-line pt-6">
          <SectionTitle className="font-medium">{t("openings")}</SectionTitle>
          <p className="text-sm text-muted">{t("openingsBody")}</p>
          <ul className="grid gap-2">
            {special.map(({ exception_date, start_time_local, end_time_local, reason }, index) => (
              <li key={`${exception_date}-${index}`} className="flex items-center justify-between gap-2 rounded-control border border-line ps-3 text-sm">
                <input type="hidden" name="opening_date" value={exception_date} />
                <input type="hidden" name="opening_start" value={start_time_local ?? ""} />
                <input type="hidden" name="opening_end" value={end_time_local ?? ""} />
                <input type="hidden" name="opening_reason" value={reason ?? ""} />
                <div className="grid min-w-0 gap-1 py-2">
                  <span>
                    {f.date(exception_date)}{" "}
                    {start_time_local && end_time_local ? (
                      <bdi dir="ltr">{f.digits(start_time_local)}–{f.digits(end_time_local)}</bdi>
                    ) : t("closed")}
                  </span>
                  {reason ? <span className="break-words text-muted" dir="auto">{reason}</span> : null}
                </div>
                <Button variant="ghost" size="icon" aria-label={`${t("remove")}: ${f.date(exception_date)}`} onClick={() => setSpecial((all) => all.filter((_, i) => index !== i))}>
                  <X aria-hidden />
                </Button>
              </li>
            ))}
          </ul>
        </div>
      ) : null}
      <div className="grid gap-3 border-t border-line pt-6">
        <SectionTitle className="font-medium">{t("off")}</SectionTitle>
        <p className="text-sm text-muted">{t("offBody")}</p>
        {off.length ? (
          <ul className="grid gap-2">
            {off.map(({ date, reason }) => (
              <li key={date} className="grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-2 rounded-control border border-line ps-3 text-sm">
                <input type="hidden" name="day_off" value={date} />
                {f.date(date)}
                <Input name="day_off_reason" defaultValue={reason} maxLength={150} dir="auto" placeholder={t("offReason")} aria-label={`${t("offReason")}: ${f.date(date)}`} />
                <Button variant="ghost" size="icon" aria-label={`${t("remove")}: ${f.date(date)}`} onClick={() => setOff((all) => all.filter((d) => d.date !== date))}>
                  <X aria-hidden />
                </Button>
              </li>
            ))}
          </ul>
        ) : null}
        <DatePicker
          value={null}
          holidays={holidayDates}
          isDateDisabled={(date) => special.some((entry) => entry.exception_date === date)}
          placeholder={t("offAdd")}
          className="max-w-64"
          onChange={(date) => date && setOff((all) => (all.some((d) => d.date === date) ? all : [...all, { date, reason: "" }].sort((a, b) => a.date.localeCompare(b.date))))}
        />
      </div>
      <SubmitButton size="lg" className="justify-self-start">
        {common("save")}
      </SubmitButton>
    </ActionForm>
  );
}
