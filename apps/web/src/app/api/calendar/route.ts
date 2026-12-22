import { cookies } from "next/headers";
import { SESSION_COOKIE } from "@/lib/constants";
import { env } from "@/lib/env";

/** A file snapshot. The private subscription URL never enters the download. */
export async function GET() {
  const headers = { "Cache-Control": "private, no-store" };
  const access = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!access) return new Response(null, { status: 401, headers });
  const upstream = await fetch(`${env().API_INTERNAL_URL}/v1/me/calendar.ics`, {
    headers: { Authorization: `Bearer ${access}`, Accept: "text/calendar" },
    redirect: "error",
    cache: "no-store",
    signal: AbortSignal.timeout(25_000),
  }).catch(() => null);
  const mediaType = upstream?.headers.get("content-type")?.split(";", 1)[0]?.trim().toLowerCase();
  if (upstream?.status !== 200 || mediaType !== "text/calendar") {
    await upstream?.body?.cancel().catch(() => undefined);
    const status = upstream?.status === 401 || upstream?.status === 403 ? upstream.status : 503;
    return new Response(null, { status, headers });
  }
  return new Response(upstream.body, {
    headers: {
      ...headers,
      "Content-Type": "text/calendar; charset=utf-8",
      "Content-Disposition": 'attachment; filename="tajrobe.ics"',
      "X-Content-Type-Options": "nosniff",
    },
  });
}
