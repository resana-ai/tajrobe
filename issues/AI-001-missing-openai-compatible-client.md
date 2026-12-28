# Missing OpenAI-Compatible Client for LiteLLM Gateway Integration

**Status:** Closed
**Severity:** High
**Area:** AI
**SAI reference:** SAI-01
**Evidence:** 
- [`apps/api/pyproject.toml`](../../apps/api/pyproject.toml#L7-L26): dependencies list lacks `openai` or any OpenAI-compatible client.
- [`apps/api/src/tajrobe_api/config.py`](../../apps/api/src/tajrobe_api/config.py#L7-L36): `Settings` class lacks `LITELLM_BASE_URL`, `LITELLM_API_KEY`, `LITELLM_TIMEOUT_SECONDS`, and `LITELLM_MAX_RETRIES`.
- [`apps/api/src/tajrobe_api/services/match_engine.py`](../../apps/api/src/tajrobe_api/services/match_engine.py#L14-L68): guided match reasoning relies purely on hardcoded strings without calling an LLM.

**Description:**
**SAI-01 (see shared-ai-architecture.md §8):** Tajrobe lacks an OpenAI-compatible client library and configuration to connect to the shared LiteLLM gateway. While Tajrobe defines prompts for `match_explain`, `session_notes`, and other tasks, the application source code does not instantiate an OpenAI-compatible client (such as the standard `openai` Python SDK or `httpx` client), nor does it read the standard `LITELLM_BASE_URL` or `LITELLM_API_KEY` environment variables.

**Impact:**
Tajrobe cannot invoke AI model backends through the shared LiteLLM gateway, leaving AI features (such as dynamic match explanation synthesis and session notes extraction) disconnected or reliant solely on manual entry and basic heuristics.

**Remediation:**
1. Add `openai>=1.50.0` to `apps/api/pyproject.toml`.
2. Add `litellm_base_url: str = Field(default="http://localhost:4000/v1")`, `litellm_api_key: str = Field(default="sk-resana-tajrobe-dev")`, `litellm_timeout_seconds: int = Field(default=8)`, and `litellm_max_retries: int = Field(default=2)` to `apps/api/src/tajrobe_api/config.py`.
3. Instantiate an OpenAI-compatible client with `LITELLM_BASE_URL` / `LITELLM_API_KEY` and call the canonical LiteLLM aliases `chat-default` (for session notes and profile assist) and `chat-fast` (for match explanations and action item extraction).

**Resolution:**
Closed in `feat(ai): integrate OpenAI-compatible client for LiteLLM gateway`:
- Created unified `config/ai.json` in `apps/api`, `apps/worker`, and `apps/web` referencing `${LITELLM_BASE_URL}` and `${LITELLM_API_KEY}` with alias mappings.
- Declared `openai>=1.50.0` in `apps/api/pyproject.toml` and wired settings into `apps/api/src/tajrobe_api/config.py`.
- Created `tajrobe_api.ai` module with `LiteLLMClient` sending `X-Resana-Product: tajrobe` and restricting models strictly to canonical aliases (`chat-default`, `chat-fast`, `embed-default`, `rerank-default`, `classify`, `parse`), rejecting direct third-party model names (SAI-02).

**Related:**
- [docs/rules/shared-ai-architecture.md §4](../../docs/rules/shared-ai-architecture.md#4-client-conventions-every-service-must-follow)
- [docs/rules/shared-ai-architecture.md §5](../../docs/rules/shared-ai-architecture.md#5-environment-variables-every-service)
- [AI-002-missing-simple-mode-fallback.md](AI-002-missing-simple-mode-fallback.md)
