import { afterEach, beforeEach, expect, it, vi } from "vitest";

const GOOD = {
  ENVIRONMENT: "production",
  APP_URL: "https://tajrobe.example.org",
  API_INTERNAL_URL: "http://tajrobe-api:8000",
  OIDC_ISSUER: "http://resana-core:8000",
  OIDC_PUBLIC_ISSUER: "https://core.example.org",
  SESSION_SECRET: "s".repeat(40),
};

beforeEach(() => {
  vi.resetModules();
  for (const [name, value] of Object.entries(GOOD)) vi.stubEnv(name, value);
});
afterEach(() => vi.unstubAllEnvs());

it("starts with real settings", async () => {
  const { env } = await import("./env");
  expect(env().APP_URL).toBe(GOOD.APP_URL);
});

it.each([
  ["SESSION_SECRET", undefined],
  ["APP_URL", "http://localhost:3360"],
  ["API_INTERNAL_URL", undefined],
  ["OIDC_ISSUER", undefined],
  ["OIDC_PUBLIC_ISSUER", "http://localhost:8000"],
])("does not start in production with a development %s, and does in development", async (name, value) => {
  vi.stubEnv(name, value);
  const { env } = await import("./env");
  expect(() => env()).toThrow(name);
  vi.stubEnv("ENVIRONMENT", "development");
  expect(env()).toBeTruthy();
});
