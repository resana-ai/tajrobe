"use client";

import { IsoFigure, type IsoStep } from "@resana/ui/iso";
import { renderScene, VIEW } from "@resana/ui/iso/engine";
import { ArrowLeft, CalendarClock, Clock, MessagesSquare, NotebookPen, Tags, UserRound, Users, Video, Wallet } from "lucide-react";
import { useLocale } from "next-intl";
import type { ComponentProps } from "react";
import { Link, usePathname } from "@/i18n/navigation";
import { type SceneName, scenes } from "./scenes";

type Text = readonly [en: string, fa: string];
type Entry = { id: string; icon: IsoStep["icon"]; label: Text; description: Text; href: string };

const entries: Record<SceneName, readonly Entry[]> = {
  home: [
    { id: "mentor", icon: UserRound, label: ["Search mentors", "جست‌وجوی منتور"], description: ["Find someone who has done the work you want to do.", "کسی را پیدا کنید که کار دلخواه شما را انجام داده است."], href: "/mentors#mentor-search" },
    { id: "times", icon: CalendarClock, label: ["Choose a mentor", "انتخاب منتور"], description: ["Open a mentor’s profile and choose a service to see available times.", "برای دیدن زمان‌های آزاد، پروفایل منتور را باز کنید و یکی از خدمات را انتخاب کنید."], href: "/mentors#mentor-results" },
    { id: "talk", icon: MessagesSquare, label: ["Conversation", "گفت‌وگو"], description: ["Meet one to one, ask a short question or join a group.", "تک‌به‌تک حرف بزنید، سؤال کوتاه بپرسید یا به جلسهٔ گروهی بروید."], href: "/office-hours" },
    { id: "notes", icon: NotebookPen, label: ["Next steps", "قدم‌های بعدی"], description: ["Notes and tasks stay with the session.", "یادداشت‌ها و کارها کنار همان جلسه می‌مانند."], href: "/sessions" },
  ],
  sessions: [
    { id: "week", icon: CalendarClock, label: ["My sessions", "جلسه‌های من"], description: ["", ""], href: "/sessions" },
    { id: "join", icon: Video, label: ["Find a mentor", "پیدا کردن منتور"], description: ["", ""], href: "/mentors" },
    { id: "notes", icon: NotebookPen, label: ["Questions", "سؤال‌ها"], description: ["", ""], href: "/questions" },
  ],
  questions: [
    { id: "ask", icon: MessagesSquare, label: ["Questions", "سؤال‌ها"], description: ["", ""], href: "/questions" },
    { id: "answer", icon: NotebookPen, label: ["My sessions", "جلسه‌های من"], description: ["", ""], href: "/sessions" },
    { id: "people", icon: UserRound, label: ["Find a mentor", "پیدا کردن منتور"], description: ["", ""], href: "/mentors" },
  ],
  groups: [
    { id: "seats", icon: Users, label: ["Find a mentor", "پیدا کردن منتور"], description: ["", ""], href: "/mentors" },
    { id: "table", icon: MessagesSquare, label: ["Ask a question", "سؤال بپرسید"], description: ["", ""], href: "/questions" },
  ],
  mentor: [
    { id: "services", icon: Tags, label: ["What I offer", "خدمات من"], description: ["", ""], href: "/mentor/offerings" },
    { id: "hours", icon: Clock, label: ["Weekly hours", "ساعت‌های هفتگی"], description: ["", ""], href: "/mentor/availability" },
    { id: "income", icon: Wallet, label: ["Earnings", "درآمد"], description: ["", ""], href: "/earnings" },
  ],
};

/** The scene of a section. Its pieces answer to the pointer; its buttons lead to the pages they show. */
export function ProductFigure({ panel = false, scene = "home" }: { panel?: boolean; scene?: SceneName }) {
  const fa = useLocale() === "fa";
  const here = usePathname();
  // the first piece is the one that speaks: a link to the page the person is on already comes last
  const ordered = [...entries[scene]].sort((a, b) => Number(a.href === here) - Number(b.href === here));
  const pick = (text: Text) => text[fa ? 1 : 0];
  return (
    <IsoFigure
      scene={scenes[scene]}
      size={panel ? "panel" : "hero"}
      label={fa ? "تصویر تعاملی" : "Interactive picture"}
      hint={fa ? "با کلیدهای چپ و راست بین بخش‌ها حرکت کنید. برای چرخاندن تصویر، شیفت را هم نگه دارید." : "Use the arrow keys to move between parts. Hold Shift and press Left or Right to rotate."}
      steps={ordered.map((entry) => ({
        ...entry,
        label: pick(entry.label),
        description: pick(entry.description),
      }))}
      renderLink={(step) => {
        const content = (
          <>
            <step.icon aria-hidden className="size-4" />
            {step.label}
            <ArrowLeft aria-hidden className="size-4 ltr:rotate-180" />
          </>
        );
        // A native fragment preserves current filters and unsaved fields.
        return step.href?.startsWith(`${here}#`) ? (
          <a className="product-step" href={step.href.slice(here.length)}>{content}</a>
        ) : (
          <Link className="product-step" href={step.href as ComponentProps<typeof Link>["href"]}>{content}</Link>
        );
      }}
    />
  );
}

/** The same scene as a still picture. */
export function ProductScene({ className = "", scene = "home" }: { className?: string; scene?: SceneName }) {
  return <svg aria-hidden className={`iso-scene ${className}`} viewBox={`0 0 ${VIEW[0]} ${VIEW[1]}`} dangerouslySetInnerHTML={{ __html: renderScene(scenes[scene]) }} />;
}
