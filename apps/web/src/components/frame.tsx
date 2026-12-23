import { connection } from "next/server";
import { Suspense, type ReactNode } from "react";
import { copilotContext, copilotUrl } from "@/lib/copilot";
import type { Me } from "@/lib/session";
import { AppLink } from "./app-link";
import { PublicActions } from "./public-actions";
import { Brand } from "./brand";
import { FeatureMenu } from "./feature-menu";
import { Shell } from "./shell";

export function PersonShell({ me, children }: { me: Me; children: ReactNode }) {
  const org = me.orgs.find((o) => o.id === me.org_id);
  return (
    <Shell
      brand={<Brand org={org?.name} />}
      drawerBrand={<Brand org={org?.name} />}
      userName={me.name}
      access={{ mentor: me.is_mentor, staff: me.is_staff }}
      copilot={copilotContext(me.org_id, me.orgs)}
      copilotBase={copilotUrl()}
    >
      {children}
    </Shell>
  );
}

// Read the configured origin at request time, including on prerendered guides.
async function RuntimeActions({ path }: { path?: string }) {
  await connection();
  return <PublicActions endpoint={copilotUrl()} path={path} />;
}

/** The header of pages that need no account. */
export function PublicHeader({ path }: { path?: string }) {
  return (
    <header className="landing-top">
      <AppLink href="/" className="flex items-center gap-3">
        <Brand />
      </AppLink>
      <FeatureMenu />
      <Suspense fallback={<PublicActions endpoint={null} path={path} />}>
        <RuntimeActions path={path} />
      </Suspense>
    </header>
  );
}
