import { LoadingScreen } from "@resana/ui/loading";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { type ReactNode, Suspense } from "react";
import { PersonShell, PublicHeader } from "@/components/frame";
import { getMe } from "@/lib/session";

/** Mentors and group sessions are open to everybody; people who signed in keep their own menu around them. */
async function Frame({ children }: { children: ReactNode }) {
  const me = await getMe();
  if (me) return <PersonShell me={me}>{children}</PersonShell>;
  return (
    <div className="mx-auto min-h-dvh max-w-6xl px-5 pb-16">
      <PublicHeader />
      <main id="main" className="pt-6">
        {children}
      </main>
    </div>
  );
}

export default async function PublicLayout({ children, params }: { children: ReactNode; params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("common");
  return (
    <Suspense fallback={<LoadingScreen label={t("loading")} />}>
      <Frame>{children}</Frame>
    </Suspense>
  );
}
