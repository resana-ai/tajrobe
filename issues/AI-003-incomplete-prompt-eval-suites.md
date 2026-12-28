# Incomplete Prompt Evaluation Suites and Datasets

**Status:** Closed
**Severity:** Medium
**Area:** AI
**SAI reference:** SAI-05
**Evidence:** 
- [`prompts/tajrobe/action_items/`](../../prompts/tajrobe/action_items/): contains only `prompt.md`; missing `golden.jsonl` and `eval.py`.
- [`prompts/tajrobe/profile_assist/`](../../prompts/tajrobe/profile_assist/): contains only `prompt.md`; missing `golden.jsonl` and `eval.py`.
- [`prompts/tajrobe/report_triage/`](../../prompts/tajrobe/report_triage/): contains only `prompt.md`; missing `golden.jsonl` and `eval.py`.
- [`specs/spec.md`](../../specs/spec.md#L7-ai-in-the-product): defines `prompts/tajrobe/claims_lint` and `prompts/tajrobe/transcript_cleanup`, but neither directory exists under `prompts/`.

**Description:**
**SAI-05 (see shared-ai-architecture.md §8):** The prompt evaluation suite is incomplete across the repository. While `match_explain` and `session_notes` have working `eval.py` scripts and `golden.jsonl` benchmark datasets, three existing prompt tasks (`action_items`, `profile_assist`, `report_triage`) lack test datasets and evaluation runners. Furthermore, two prompt tasks specified in `specs/spec.md` §7 (`claims_lint` and `transcript_cleanup`) are completely absent from the `prompts/` directory.

**Impact:**
Changes to prompts, model versions, or LiteLLM alias mappings cannot be objectively evaluated in CI for faithfulness, hallucination prevention, or schema compliance for these unmonitored tasks.

**Remediation:**
1. Author `golden.jsonl` datasets and `eval.py` evaluation scripts for `prompts/tajrobe/action_items/`, `prompts/tajrobe/profile_assist/`, and `prompts/tajrobe/report_triage/`.
2. Create directories, prompt templates, golden datasets, and eval scripts for `prompts/tajrobe/claims_lint/` and `prompts/tajrobe/transcript_cleanup/`.
3. Ensure all eval scripts expose pytest entrypoints that run during `uv run pytest prompts/`.
4. When executing live evaluation or prompt synthesis in the app, instantiate an OpenAI-compatible client with `LITELLM_BASE_URL` / `LITELLM_API_KEY` and call `chat-default` or `chat-fast`.

**Resolution:**
Closed in `feat(prompts): complete prompt evaluation suites and golden datasets`:
- Preserved existing `prompts/tajrobe/match_explain` and `prompts/tajrobe/session_notes` completely untouched.
- Completed missing `golden.jsonl` datasets and `eval.py` runners for `action_items`, `profile_assist`, and `report_triage`.
- Scaffolded new prompt task directories `claims_lint` and `transcript_cleanup` with `prompt.md`, `golden.jsonl`, and `eval.py`.
- Added test harness in `apps/api/tests/unit/test_ai_prompts.py` verifying all 7 prompt evaluation suites pass their thresholds (accuracy, schema validation, token preservation) during pytest execution.

**Related:**
- [docs/rules/shared-ai-architecture.md §8](../../docs/rules/shared-ai-architecture.md#8-anti-patterns-to-watch-for-in-each-service)
- [docs/rules/engineering-handbook.md §9.8](../../docs/rules/engineering-handbook.md)
