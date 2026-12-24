import "server-only";
import { cookies } from "next/headers";
import { getLocale } from "next-intl/server";
import { ORG_COOKIE, SESSION_COOKIE } from "../constants";
import { env } from "../env";
import type { ApiResult } from "./server";

type Method = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";

interface Options {
  query?: Record<string, string | number | boolean | null | undefined>;
  body?: unknown;
  headers?: Record<string, string>;
  /** The workspace that pays, instead of the remembered one. */
  org?: string | null;
  /** Do not send the organisation: the call is the person's own. */
  personal?: boolean;
  /** Without the session: public endpoints. */
  anonymous?: boolean;
}

/**
 * Calls whose answers are open objects: the same
 * {data, error, response} shape as the typed client, so `unwrap` and `settle` serve both.
 */
export async function call<T = Record<string, unknown>>(
  method: Method,
  path: string,
  { query, body, headers = {}, org: chosen, personal = false, anonymous = false }: Options = {},
): Promise<ApiResult<T>> {
  const jar = await cookies();
  const token = anonymous ? undefined : jar.get(SESSION_COOKIE)?.value;
  const org = chosen === undefined ? jar.get(ORG_COOKIE)?.value : chosen;
  const url = new URL(`${env().API_INTERNAL_URL}${path}`);
  for (const [key, value] of Object.entries(query ?? {})) {
    if (value !== undefined && value !== null && value !== "") url.searchParams.set(key, String(value));
  }
  const sent: Record<string, string> = { Accept: "application/json", "Accept-Language": await getLocale(), ...headers };
  if (token) sent.Authorization = `Bearer ${token}`;
  if (org && !personal && !anonymous) sent["X-Resana-Org"] = org;
  if (body !== undefined) sent["Content-Type"] = "application/json";
  const response = await fetch(url, {
    method,
    headers: sent,
    body: body === undefined ? undefined : JSON.stringify(body),
    cache: "no-store",
    signal: AbortSignal.timeout(/^\/v1\/bookings\/[^/]+\/(notes|preparation)\/draft$/.test(path) ? 85_000 : 25_000),
  });
  const text = response.status === 204 ? "" : await response.text();
  let parsed: unknown;
  try {
    parsed = text ? JSON.parse(text) : undefined;
  } catch {
    parsed = undefined;
  }
  if (response.ok) return { data: (parsed ?? ({} as unknown)) as T, response };
  return { error: parsed, response };
}
