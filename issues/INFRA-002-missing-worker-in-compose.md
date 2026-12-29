# Missing Background Worker Service in compose.yaml

**Status:** Closed
**Severity:** Medium
**Area:** Infra
**Evidence:** 
- [`compose.yaml`](../../compose.yaml#L1-L65): declares `postgres`, `valkey`, `api`, and `web` services; `worker` is completely absent.
- [`apps/worker/src/tajrobe_worker/main.py`](../../apps/worker/src/tajrobe_worker/main.py): entry point for critical lifecycle jobs (auto-close, escrow release, purge).

**Description:**
The background task worker (`apps/worker`) is omitted from `compose.yaml`. While the README instructs running `docker compose up` for local full-stack development, the background worker responsible for handling session timeouts, automated escrow payout releases after 24 hours, and 7-day ephemeral file purging does not run in containerized environments.

**Impact:**
Running the local stack via Docker Compose leaves the platform incomplete; time-sensitive lifecycle transitions, question SLAs, and escrow releases never trigger unless manually run outside the container environment.

**Remediation:**
1. Add a `worker` service to `compose.yaml`:
   ```yaml
   worker:
     build:
       context: .
       dockerfile: deploy/docker/python.Dockerfile
     container_name: tajrobe-worker
     command: ["python", "-m", "tajrobe_worker.main"]
     restart: unless-stopped
     environment:
       DATABASE_URL: postgresql+asyncpg://tajrobe:tajrobe_secret@postgres:5432/tajrobe_db
       VALKEY_URL: redis://valkey:6379/0
     depends_on:
       postgres:
         condition: service_healthy
       valkey:
         condition: service_healthy
   ```

**Resolution:**
Closed in `feat(infra): add worker service and bump postgres to v18 in compose.yaml (INFRA-002, INFRA-003)`:
- Added `worker` service to `compose.yaml` running `python -m tajrobe_worker.main` dependent on healthy `postgres` and `valkey`.
- Implemented `apps/worker/src/tajrobe_worker/main.py` scheduling periodic execution of escrow payout releases, question SLA sweeps, and 7-day attachment purging.
- Updated `deploy/docker/python.Dockerfile` to install and package both API and Worker packages into the shared Python container image.

**Related:**
- [docs/rules/engineering-handbook.md §10.2](../../docs/rules/engineering-handbook.md)
- [BE-002-missing-worker-test-coverage.md](BE-002-missing-worker-test-coverage.md)
