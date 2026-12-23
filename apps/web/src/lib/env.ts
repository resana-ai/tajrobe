import "server-only";
import { z } from "zod";

/** Server-side configuration, validated once. Values come from the Helm ConfigMap / ExternalSecret. */

const DEV_SECRET = "dev-only-session-secret-change-me-000000";

const schema = z.object({
  /** Where this server reaches tajrobe-api inside the cluster or the compose network. */
  API_INTERNAL_URL: z.url().default("http://localhost:9360"),
  /** This app's public address (the OIDC redirect and cookie security follow it). */
  APP_URL: z.url().default("http://localhost:3360"),
  /** Resana Core's issuer: sign-in discovery and token verification. */
  OIDC_ISSUER: z.url().default("http://localhost:8080"),
  /** Issuer as the browser sees it, when it differs from the in-cluster address (local compose). */
  OIDC_PUBLIC_ISSUER: z.url().optional(),
  /** The public PKCE client this app is registered as in Core. */
  OIDC_CLIENT_ID: z.string().default("tajrobe-web"),
  /** Only for a confidential client; the registered clients are public. */
  OIDC_CLIENT_SECRET: z.string().optional(),
  /** Scopes the sign-in asks Core for. Core grants the staff scope (tajrobe.ops:write) to staff alone and the core.* scopes of the client by default. */
  OIDC_SCOPES: z.string().default("openid profile email offline_access tajrobe.mentors:read tajrobe.bookings:read tajrobe.bookings:write tajrobe.questions:read tajrobe.questions:write tajrobe.sessions:read tajrobe.sessions:write tajrobe.reviews:write tajrobe.safety:write tajrobe.mentor:read tajrobe.mentor:write tajrobe.ops:read tajrobe.ops:write core.ai:use core.agents:write core.approvals:write"),
  /** Signs the short-lived cookies of a login in flight; at least 32 characters, from Vault. */
  SESSION_SECRET: z.string().min(32).default(DEV_SECRET),
});

export type Env = z.infer<typeof schema>;

let cached: Env | undefined;

/** The names of settings a real deployment must not run with. The image sets ENVIRONMENT=production. */
function unsafeForProduction(value: Env): string[] {
  return [
    ...(value.SESSION_SECRET === DEV_SECRET ? ["SESSION_SECRET must be your own secret"] : []),
    ...(value.APP_URL.startsWith("https://") ? [] : ["APP_URL must be an https address"]),
    ...(["API_INTERNAL_URL", "OIDC_ISSUER"] as const).filter((name) => !process.env[name]).map((name) => `${name} is required`),
    ...((value.OIDC_PUBLIC_ISSUER ?? value.OIDC_ISSUER).startsWith("https://") ? [] : ["OIDC_PUBLIC_ISSUER must be an https address"]),
  ];
}

export function env(): Env {
  if (cached) return cached;
  const value = schema.parse(process.env);
  const wrong = process.env.ENVIRONMENT === "production" ? unsafeForProduction(value) : [];
  if (wrong.length) throw new Error(`Tajrobe does not start: ${wrong.join("; ")}`);
  cached = value;
  return cached;
}
