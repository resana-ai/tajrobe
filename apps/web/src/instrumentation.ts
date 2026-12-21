import { registerOTel } from "@vercel/otel";

// Next only logs an error thrown here and then answers every request with 500, so the process ends instead
function stop(error: unknown): never {
  console.error("This web does not start:", error instanceof Error ? error.message : error);
  if (process.env.NEXT_RUNTIME === "nodejs") process.exit(1);
  throw error;
}

export async function register() {
  if (process.env.NEXT_RUNTIME === "nodejs") {
    const { env } = await import("./lib/env");
    try {
      env(); // wrong settings stop the server here, not at somebody's sign-in
    } catch (error) {
      stop(error);
    }
  }
  if (process.env.OTEL_EXPORTER_OTLP_ENDPOINT) registerOTel({ serviceName: "tajrobe-web" });
}
