/** The link is a public role directory. Nothing about a session belongs in it. */
export function masirRolesUrl(locale: string, base = process.env.MASIR_WEB_URL): string | null {
  if (!base) return null;
  try {
    const url = new URL(base);
    const loopback = process.env.ENVIRONMENT !== "production" && ["localhost", "127.0.0.1", "[::1]"].includes(url.hostname);
    if (url.protocol !== "https:" && !(loopback && url.protocol === "http:")) return null;
    if (url.username || url.password || url.search || url.hash || url.pathname !== "/") return null;
    return new URL(locale === "fa" ? "/roles" : "/en/roles", url).href;
  } catch {
    return null;
  }
}
