"use client";

import { Heart } from "lucide-react";
import { useTranslations } from "next-intl";
import { ActionButton } from "@/components/action-form";
import { keepMentor } from "@/lib/mutations";

/** The heart on a mentor's card and profile. Only the signed-in person sees their own. */
export function Favourite({ id, name, on, wide = false }: { id: string; name: string; on: boolean; wide?: boolean }) {
  const t = useTranslations("mentors");
  const label = on ? t("unfavourite") : t("favourite");
  return (
    <ActionButton
      action={keepMentor}
      fields={{ mentor_id: id, keep: String(!on) }}
      variant={wide ? "outline" : "ghost"}
      size={wide ? "sm" : "icon"}
      aria-pressed={on}
      aria-label={wide ? undefined : `${t("favourite")}: ${name}`}
      title={label}
    >
      <Heart aria-hidden className={on ? "fill-current" : undefined} />
      {wide ? label : null}
    </ActionButton>
  );
}
