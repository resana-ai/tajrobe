"use client";

import { FeatureMenu } from "@/components/feature-menu";
import type { copilotContext } from "@/lib/copilot";
import { AssistantLauncher, launcherHref, useAssistantLauncher } from "./assistant-launcher";
import { AppShell, type NavSection } from "@resana/ui/app-shell";
import { Avatar } from "@resana/ui/avatar";
import { Button } from "@resana/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@resana/ui/dropdown-menu";
import { LocaleSwitcher } from "@resana/ui/locale-switcher";
import { ThemeToggle } from "@resana/ui/theme";
import {
  CalendarClock,
  CalendarDays,
  GraduationCap,
  LogOut,
  MessageCircleQuestion,
  Scale,
  Search,
  Tags,
  UserRound,
  Users,
  Wallet,
} from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import type { ComponentProps, ReactNode } from "react";
import {
  CommandField,
  CommandPalette,
  copilotLabel,
} from "@/components/command-palette";
import { Link, usePathname, useRouter } from "@/i18n/navigation";

function ShellLink({ href, ...props }: Omit<ComponentProps<typeof Link>, "href"> & { href: string }) {
  return <Link href={href as ComponentProps<typeof Link>["href"]} {...props} />;
}

export interface ShellAccess {
  /** The person has a mentor profile. */
  mentor: boolean;
  /** Tajrobe staff: disputes, reports and owed transfers. */
  staff: boolean;
}

/** One shell for people looking for a mentor, mentors and staff; sections appear by what the person may do. */
export function Shell({
  brand,
  drawerBrand,
  userName,
  access,
  copilot = null,
  copilotBase = null,
  children,
}: {
  brand: ReactNode;
  drawerBrand?: ReactNode;
  userName: string;
  access: ShellAccess;
  /** Core's copilot when Tajrobe runs with Resana Core; the command menu then also asks Resana Copilot. */
  copilot?: ReturnType<typeof copilotContext>;
  copilotBase?: string | null;
  children: ReactNode;
}) {
  const t = useTranslations("shell");
  const locale = useLocale();
  const pathname = usePathname();
  const assistant = useAssistantLauncher(copilot?.org);
  const entry = copilot ?? (copilotBase ? { url: copilotBase, signedIn: true } : null);
  const router = useRouter();
  const nav: NavSection[] = [];
  nav.push({
    title: t("find"),
    items: [
      { href: "/mentors", label: t("mentors"), icon: <Search /> },
      { href: "/office-hours", label: t("groups"), icon: <Users /> },
    ],
  });
  nav.push({
    title: t("mine"),
    items: [
      { href: "/sessions", label: t("sessions"), icon: <CalendarClock /> },
      { href: "/questions", label: t("questions"), icon: <MessageCircleQuestion /> },
      { href: "/account", label: t("account"), icon: <UserRound /> },
    ],
  });
  nav.push({
    title: t("mentoring"),
    items: access.mentor
      ? [
          { href: "/mentor", label: t("profile"), icon: <GraduationCap />, exact: true },
          { href: "/mentor/offerings", label: t("offerings"), icon: <Tags /> },
          { href: "/mentor/availability", label: t("hours"), icon: <CalendarDays /> },
          { href: "/earnings", label: t("earnings"), icon: <Wallet /> },
        ]
      : [{ href: "/mentor", label: t("become"), icon: <GraduationCap /> }],
  });
  if (access.staff) {
    nav.push({ title: t("staff"), items: [{ href: "/console", label: t("console"), icon: <Scale /> }] });
  }
  const pages = nav.flatMap((section) => section.items.map((item) => ({ href: item.href, label: item.label })));
  return (
    <>
      <AppShell
        brand={brand}
        drawerBrand={drawerBrand}
        nav={nav}
        pathname={pathname}
        linkComponent={ShellLink}
        navLabel={t("navigation")}
        topbarStart={<CommandField locale={locale} copilot={Boolean(copilot)} product="tajrobe" pathname={pathname} />}
        copilot={
          entry
            ? {
                href: launcherHref(entry, locale, pathname),
                label: copilotLabel(locale),
                onOpen: assistant.open,
              }
            : undefined
        }
        topbarEnd={
          <>
            <CommandField locale={locale} copilot={Boolean(copilot)} compact />
            <FeatureMenu />
            <LocaleSwitcher
              options={[
                { locale: "fa", href: pathname === "/" ? "/" : pathname },
                { locale: "en", href: `/en${pathname === "/" ? "" : pathname}` },
              ]}
            />
            <ThemeToggle />
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" size="icon">
                  <span className="sr-only">{t("account")}</span>
                  <span aria-hidden>
                    <Avatar name={userName} size="sm" />
                  </span>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent collisionPadding={8} className="max-w-[min(22rem,calc(100vw-1.5rem))]">
                <DropdownMenuLabel dir="auto" className="whitespace-normal wrap-anywhere">{userName}</DropdownMenuLabel>
                <DropdownMenuSeparator />
                <form action="/api/auth/logout" method="post">
                  <DropdownMenuItem asChild>
                    <button type="submit" className="min-h-[44px] w-full">
                      <LogOut /> {t("signOut")}
                    </button>
                  </DropdownMenuItem>
                </form>
              </DropdownMenuContent>
            </DropdownMenu>
          </>
        }
      >
        {children}
      </AppShell>
      {entry ? <AssistantLauncher {...assistant} context={entry} locale={locale} pathname={pathname} /> : null}
      <CommandPalette
        url={copilot?.url ?? null}
        org={copilot?.org ?? null}
        product="tajrobe"
        pathname={pathname}
        locale={locale}
        links={pages}
        onNavigate={(href) => router.push(href as Parameters<typeof router.push>[0])}
      />
    </>
  );
}
