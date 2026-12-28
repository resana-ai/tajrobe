# Missing .env.example and .env.dev Configuration Files

**Status:** Closed  
**Severity:** Medium  
**Area:** Env  
**Evidence:** 
- Monorepo root, `apps/api/`, and `apps/web/` contain no `.env`, `.env.example`, or `.env.dev` files.
- [`apps/api/src/tajrobe_api/config.py`](../../apps/api/src/tajrobe_api/config.py#L9) references `env_file=".env"`.

**Description:**
The repository provides no example environment variable template (`.env.example`) or local development environment file (`.env.dev`). New engineers and automated CI test runners have no checked-in contract of all required configuration variables, defaults, or format constraints.

**Impact:**
Developer onboarding friction, high risk of missing environment variables in local setups, and undocumented configuration requirements.

**Remediation:**
1. Create `.env.example` at the repository root documenting all backend, frontend, and shared AI gateway keys:
   `DATABASE_URL`, `VALKEY_URL`, `CORS_ORIGINS`, `CORE_API_URL`, `CORE_OIDC_ISSUER`, `CORE_OIDC_JWKS_URL`, `CORE_SERVICE_TOKEN`, `JWT_SECRET`, `LITELLM_BASE_URL`, `LITELLM_API_KEY`, `LITELLM_TIMEOUT_SECONDS`, `LITELLM_MAX_RETRIES`, `AI_SIMPLE_FALLBACK`.
2. Create `.env.dev` with pre-filled local development defaults matching `compose.yaml`.

**Related:**
- [docs/rules/engineering-handbook.md §5](../../docs/rules/engineering-handbook.md)
- [AI-001-missing-openai-compatible-client.md](AI-001-missing-openai-compatible-client.md)

**Resolution:**
Created `.env.example` documenting all required configuration keys across backend, database, mock services, frontend, and LiteLLM gateway without secrets. Created `.env.dev` with functional, safe local development defaults aligned with `compose.yaml`.
