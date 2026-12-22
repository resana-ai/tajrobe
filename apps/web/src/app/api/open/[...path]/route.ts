import { NextResponse } from "next/server";
import { call } from "@/lib/api/raw";

const ALLOWED = /^(bookings\/[0-9a-f-]{36}\/files\/[A-Za-z0-9_-]{1,80}|questions\/[0-9a-f-]{36}\/audio\/(question|answer))$/;

/** Files stay in Core. The API checks who asks and gives a short-lived address; the browser is sent there. */
export async function GET(_: Request, { params }: { params: Promise<{ path: string[] }> }) {
  const path = (await params).path.join("/");
  if (!ALLOWED.test(path)) return new NextResponse(null, { status: 404 });
  const { data, response } = await call<{ url: string }>("GET", `/v1/${path}`);
  if (!data) return new NextResponse(null, { status: response.status });
  return NextResponse.redirect(data.url, { status: 303, headers: { "Cache-Control": "no-store" } });
}
