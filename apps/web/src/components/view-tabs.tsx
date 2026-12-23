import { Banknote, CalendarDays, CircleCheck, Flag, GraduationCap, Hourglass, type LucideIcon, Presentation, ReceiptText, Scale } from "lucide-react";
import type { ReactNode } from "react";
import { AppLink } from "./app-link";

const ICONS = new Map<string, LucideIcon>([
  ["1", CircleCheck],
  ["mentee", GraduationCap],
  ["mentor", Presentation],
  ["disputes", Scale],
  ["reports", Flag],
  ["refunds", ReceiptText],
  ["payouts", Banknote],
  ["", Hourglass],
]);

/** Use stable view keys so changing the language never changes an action's icon. */
export function ViewTabs({ label, items, current }: { label: string; items: { value: string; label: string; href: string; icon?: ReactNode }[]; current: string }) {
  return (
    <nav aria-label={label} className="mb-5 flex flex-wrap gap-x-1 border-b border-line">
      {items.map((item) => {
        const Icon = ICONS.get(item.value) ?? CalendarDays;
        return (
          <AppLink
            key={item.value}
            href={item.href}
            aria-current={item.value === current ? "page" : undefined}
            className="-mb-px inline-flex min-h-11 min-w-0 items-center gap-1.5 border-b-2 border-transparent px-2 sm:px-3 text-sm font-medium text-muted hover:text-fg aria-[current=page]:border-fg aria-[current=page]:text-fg max-sm:aria-[current=page]:bg-surface-2 [&_svg]:size-4 [&_svg]:shrink-0"
          >
            {item.icon ?? <Icon aria-hidden />}
            <span className="min-w-0 [overflow-wrap:anywhere]">{item.label}</span>
          </AppLink>
        );
      })}
    </nav>
  );
}
