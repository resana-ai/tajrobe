"use client";

import { Button } from "@resana/ui/button";
import { Check, Copy } from "lucide-react";
import { useTranslations } from "next-intl";
import { useEffect, useRef, useState } from "react";

/** A deliberate clipboard operation, restricted to the one visible step. */
export function CopyStep({ title, number }: { title: string; number: number }) {
  const t = useTranslations("session");
  const [status, setStatus] = useState<"ready" | "copied" | "manual">("ready");
  const manual = useRef<HTMLInputElement>(null);
  useEffect(() => {
    if (status === "manual") {
      manual.current?.focus();
      manual.current?.select();
    }
    if (status !== "copied") return;
    const timer = setTimeout(() => setStatus("ready"), 2500);
    return () => clearTimeout(timer);
  }, [status]);
  return (
    <div className="grid min-w-0 gap-1">
      <Button
        variant="outline"
        type="button"
        size="sm"
        className="min-h-11"
        aria-label={t("copyStepNumber", { number })}
        onClick={async () => {
          try {
            await navigator.clipboard.writeText(title);
            setStatus("copied");
          } catch {
            setStatus("manual");
            manual.current?.select();
          }
        }}
      >
        {status === "copied" ? <Check aria-hidden /> : <Copy aria-hidden />}
        <span aria-live="polite">{t(status === "copied" ? "stepCopied" : "copyStep")}</span>
      </Button>
      {status === "manual" ? (
        <label className="grid gap-1 text-sm text-muted">
          <span role="status">{t("copyManually")}</span>
          <input ref={manual} className="w-full rounded-control border border-line bg-surface px-3 py-2 text-fg" dir="auto" value={title} readOnly />
        </label>
      ) : null}
    </div>
  );
}
