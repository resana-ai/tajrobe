"use client";

import { useLocale, useTranslations } from "next-intl";
import { useEffect, useState } from "react";
import { useRouter } from "@/i18n/navigation";

/** Reloads the page's data now and then, while the answer comes from outside (a payment). */
export function Refresh({ seconds = 4 }: { seconds?: number }) {
  const router = useRouter();
  useEffect(() => {
    const timer = setInterval(() => router.refresh(), seconds * 1000);
    return () => clearInterval(timer);
  }, [router, seconds]);
  return null;
}

/** "Kept for you for 9:12", then the page reloads and says the time is no longer held. */
export function Countdown({ until }: { until: string }) {
  const t = useTranslations("booking");
  const locale = useLocale();
  const router = useRouter();
  const [left, setLeft] = useState<number | null>(null);
  useEffect(() => {
    const tick = () => {
      const seconds = Math.max(0, Math.round((Date.parse(until) - Date.now()) / 1000));
      setLeft(seconds);
      if (seconds === 0) {
        clearInterval(timer);
        router.refresh();
      }
    };
    const timer = setInterval(tick, 1000);
    tick();
    return () => clearInterval(timer);
  }, [until, router]);
  if (left === null) return <span className="inline-block h-5" />;
  if (left === 0) return <span role="status">{t("over")}</span>;
  const digits = (value: number, min = 1) => value.toLocaleString(locale === "fa" ? "fa-IR" : "en", { minimumIntegerDigits: min });
  return <span className="tabular-nums">{t("kept", { time: `${digits(Math.floor(left / 60))}:${digits(left % 60, 2)}` })}</span>;
}
