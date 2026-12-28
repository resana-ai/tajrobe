# Missing Runtime Simple-Mode Heuristic Fallback

**Status:** Closed
**Severity:** Medium
**Area:** AI
**SAI reference:** SAI-04
**Evidence:** 
- [`apps/api/src/tajrobe_api/config.py`](../../apps/api/src/tajrobe_api/config.py#L7-L36): does not declare `AI_SIMPLE_FALLBACK` configuration toggle.
- [`specs/spec.md`](../../specs/spec.md#L7-ai-in-the-product): specifies non-AI behavior for all AI tasks, but runtime wrappers and degradation toggles are missing from the backend services.

**Description:**
**SAI-04 (see shared-ai-architecture.md §8):** Tajrobe lacks runtime simple-mode heuristic fallback wrappers for its AI capabilities. Although `specs/spec.md` §7 outlines how features should behave when AI is down (e.g. falling back to deterministic mentor ranking, manual note drafting, and FIFO queue triage), the application code does not declare `AI_SIMPLE_FALLBACK` in settings, nor does it intercept LiteLLM gateway timeouts or 5xx exceptions to execute these heuristic fallbacks automatically.

**Impact:**
If the shared LiteLLM gateway experiences network partitioning or transient upstream failures, API requests calling AI features could raise unhandled 500 errors or fail abruptly rather than degrading smoothly to deterministic rules.

**Remediation:**
1. Add `ai_simple_fallback: bool = Field(default=True)` to `Settings` in `apps/api/src/tajrobe_api/config.py`.
2. Wrap all AI service call sites in fallback helpers that catch connection timeouts and gateway exceptions. When `AI_SIMPLE_FALLBACK` is enabled, return the deterministic heuristic output.
3. For AI generation, instantiate an OpenAI-compatible client with `LITELLM_BASE_URL` / `LITELLM_API_KEY` and call `chat-default` or `chat-fast`, with fallback to deterministic heuristic logic when LiteLLM is unavailable.

**Resolution:**
Closed in `feat(ai): add runtime simple fallback and in-service PII masking`:
- Added `ai_simple_fallback: bool = Field(default=True)` to `tajrobe_api.config.Settings`.
- Implemented `PIIMasker` in `tajrobe_api.ai.pii` with comprehensive masking for Iranian mobile numbers (including Persian/Arabic numeral normalization), Iranian National ID (10-digit checksum), Sheba IBANs, emails, and payment card numbers/links with Luhn validation.
- Wrapped `match_engine._explain_match_with_ai` (using `chat-fast`) and `completion_service` notes & action-item generation (using `chat-default` and `chat-fast`) with automatic fallbacks catching LiteLLM API/connection errors and respecting `AI_SIMPLE_FALLBACK` toggle.

**Related:**
- [docs/rules/shared-ai-architecture.md §4](../../docs/rules/shared-ai-architecture.md#4-client-conventions-every-service-must-follow)
- [docs/rules/shared-ai-architecture.md §8](../../docs/rules/shared-ai-architecture.md#8-anti-patterns-to-watch-for-in-each-service)
- [AI-001-missing-openai-compatible-client.md](AI-001-missing-openai-compatible-client.md)
