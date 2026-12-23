"use client";

import { Button } from "@resana/ui/button";
import { ChevronLeft, ChevronRight, History, Search, X } from "lucide-react";
import { useRef, useState } from "react";
import { findHistory, type HistoryAnswer, type HistoryKind, type HistoryRole } from "@/lib/find-history";
import { AppLink } from "./app-link";

export function HistoryFinder({ kind, role, fa }: { kind: HistoryKind; role: HistoryRole; fa: boolean }) {
  const [text, setText] = useState("");
  const [result, setResult] = useState<HistoryAnswer>();
  const [offset, setOffset] = useState(0);
  const [pending, setPending] = useState(false);
  const request = useRef(0);
  const input = useRef<HTMLInputElement>(null);
  const say = (en: string, ir: string) => fa ? ir : en;
  const number = (n: number) => n.toLocaleString(fa ? "fa-IR" : "en");
  const sessions = kind === "bookings";
  const title = sessions ? say("Search all sessions", "جست‌وجو در همهٔ جلسه‌ها")
    : say("Search all questions", "جست‌وجو در همهٔ سؤال‌ها");
  const placeholder = sessions ? say("Name, topic or booking code", "نام، موضوع یا کد رزرو")
    : say("Name, topic, question, transcript or answer", "نام، موضوع، سؤال، متن صدا یا جواب");
  const errors = {
    expired: say("Sign in again to search your records.", "برای جست‌وجوی سوابق دوباره وارد شوید."),
    denied: say("Your account cannot read this history.", "به این سوابق دسترسی ندارید."),
    invalid: say("Enter a word or number.", "یک کلمه یا عدد وارد کنید."),
    unavailable: say("Could not reach your history. Try again.", "دسترسی به سوابق ممکن نشد. دوباره تلاش کنید."),
  };

  function change(value: string) {
    request.current++;
    setText(value);
    setOffset(0);
    setResult(undefined);
    setPending(false);
  }

  async function run(start: number) {
    const id = ++request.current;
    setPending(true);
    const response = await findHistory(kind, role, text, start).catch(() => ({ error: "unavailable" } as const));
    if (id !== request.current) return;
    setResult(response);
    setOffset(start);
    setPending(false);
  }

  return (
    <details className="rounded-xl border border-line bg-surface px-4 py-3">
      <summary className="cursor-pointer text-sm font-medium focus-visible:outline-2">
        <History aria-hidden className="mx-2 inline size-4" />{title}
      </summary>
      <form role="search" aria-label={title} className="mt-4 flex min-w-0 flex-wrap items-end gap-2"
        onSubmit={event => { event.preventDefault(); void run(0); }}>
        <label className="grid min-w-0 flex-1 basis-52 gap-1.5 text-sm">
          {placeholder}
          <input ref={input} type="search" dir="auto" maxLength={160} autoComplete="off" required
            className="h-10 w-full min-w-0 rounded-lg border border-line bg-surface px-3 text-fg focus-visible:outline-2"
            value={text} onChange={event => change(event.currentTarget.value)} />
        </label>
        <Button type="submit" disabled={pending || !text.trim()}>
          <Search aria-hidden /> {say("Search", "جست‌وجو")}
        </Button>
        {text ? <Button variant="ghost" type="button" onClick={() => { change(""); input.current?.focus(); }}>
          <X aria-hidden /> {say("Clear", "پاک کردن")}
        </Button> : null}
      </form>
      <div role="status" className="mt-2 text-sm text-muted-fg">
        {pending ? say("Searching your history…", "در حال جست‌وجو در سوابق…")
          : !result ? say("This searches every page for your current role.", "همهٔ صفحه‌های نقش فعلی شما جست‌وجو می‌شوند.")
          : "error" in result ? errors[result.error]
          : !result.items.length ? say("No matches. Try a different word.", "نتیجه‌ای نبود. واژهٔ دیگری امتحان کنید.")
          : say(`${number(offset + 1)}–${number(offset + result.items.length)} of ${number(result.total)}`,
            `${number(offset + 1)} تا ${number(offset + result.items.length)} از ${number(result.total)}`)}
      </div>
      {result && "items" in result && (
        <>
          <ul className="mt-2 divide-y divide-line">
            {result.items.map(item => (
              <li key={item.id}>
                <AppLink href={`/${sessions ? "sessions" : "questions"}/${item.id}`}
                  className="flex min-w-0 flex-wrap items-baseline justify-between gap-2 rounded-md py-3 text-sm hover:underline focus-visible:outline-2">
                  <span className="min-w-0 break-words font-medium [overflow-wrap:anywhere]"><bdi>{item.title}</bdi>{item.contact && <> · <bdi>{item.contact}</bdi></>}</span>
                  <span className="text-xs">{item.date} · {item.status}</span>
                </AppLink>
              </li>
            ))}
          </ul>
          {(offset > 0 || result.total > 10) && (
            <nav aria-label={title} className="flex flex-wrap justify-between gap-2 pt-3">
              <Button size="sm" type="button" variant="outline" disabled={pending || !offset} onClick={() => void run(Math.max(0, offset - 10))}>
                <ChevronLeft aria-hidden className="rtl:rotate-180" />{say("Previous", "قبلی")}
              </Button>
              <Button size="sm" type="button" variant="outline" disabled={pending || offset + 10 >= result.total || offset >= 100_000}
                onClick={() => void run(offset + 10)}>
                {say("Next", "بعدی")}<ChevronRight aria-hidden className="rtl:rotate-180" />
              </Button>
            </nav>
          )}
        </>
      )}
    </details>
  );
}
