"use client";

import { Button } from "@resana/ui/button";
import { LocaleSwitcher } from "@resana/ui/locale-switcher";
import { ThemeToggle } from "@resana/ui/theme";
import { useLocale, useTranslations } from "next-intl";
import { usePathname } from "@/i18n/navigation";
import { signInHref } from "@/lib/sign-in-link";
import { PublicAssistant } from "./assistant-launcher";

/** Shared layouts persist across directory pages. Resolve the current page at navigation time. */
export function PublicActions({ endpoint, path }: { endpoint: string | null; path?: string }) {
  const t = useTranslations("common");
  const locale = useLocale();
  const current = usePathname();
  const pathname = path ?? current;
  // The switcher retains the local filters. Neither Core nor sign-in receives search text.
  const destination = /^\/(mentors|office-hours)(\/|$)/.test(pathname) ? pathname : undefined;
  return (
    <div className="flex items-center gap-2">
      {endpoint && <PublicAssistant url={endpoint} locale={locale} pathname={pathname} />}
      <LocaleSwitcher
        options={[
          { locale: "fa", href: pathname },
          { locale: "en", href: pathname === "/" ? "/en" : `/en${pathname}` },
        ]}
      />
      <ThemeToggle />
      <Button asChild size="sm" variant="outline">
        <a href={signInHref(locale, destination)} aria-label={t("signIn")}>
          <span className="sm:hidden">{t("signInShort")}</span>
          <span className="hidden sm:inline">{t("signIn")}</span>
        </a>
      </Button>
    </div>
  );
}
