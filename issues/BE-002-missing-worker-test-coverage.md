# Missing Dedicated Worker Test Suite

**Status:** Closed  
**Severity:** Low  
**Area:** Backend  
**Evidence:** 
- [`pyproject.toml`](../../pyproject.toml#L44): `testpaths` includes `apps/worker/tests`.
- Directory `apps/worker/tests` does not exist on disk.
- Worker jobs are only tested indirectly via `apps/api/tests/unit/test_worker_escrow.py`.

**Description:**
The background worker package (`apps/worker`) has no dedicated test directory under `apps/worker/tests` despite being configured as a primary test path in the root `pyproject.toml`.

**Impact:**
Background lifecycle tasks (such as 2-hour session auto-closure, 24-hour dispute escrow auto-release, 72-hour SLA question refunds, and 7-day ephemeral file purges) lack dedicated unit and mock lifecycle tests.

**Remediation:**
1. Create `apps/worker/tests/` with unit tests for `tajrobe_worker.jobs.escrow_release`, `tajrobe_worker.jobs.auto_close`, and `tajrobe_worker.jobs.purge`.
2. Ensure `apps/worker/tests` is included in test commands and CI workflows.

**Related:**
- [docs/rules/engineering-handbook.md §9](../../docs/rules/engineering-handbook.md)
- [INFRA-002-missing-worker-in-compose.md](INFRA-002-missing-worker-in-compose.md)

**Resolution:**
Created `apps/worker/tests/` with `conftest.py` SQLite async test fixture and `test_worker_jobs.py` containing comprehensive unit and smoke tests for all 3 worker job entrypoints (`expire_questions`, `release_escrow`, `purge_attachments`) and the worker daemon lifecycle (`run_once`, `start`/`stop`). All 5 tests pass cleanly.
