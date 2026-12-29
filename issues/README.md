# Tajrobe — Issue Registry

Cross-cutting AI anti-patterns: see
[docs/rules/shared-ai-architecture.md §8](../docs/rules/shared-ai-architecture.md#8-anti-patterns-to-watch-for-in-each-service)
(SAI-01..07). This folder contains only service-specific findings.

| ID | Status | Severity | Area | Summary |
|---|---|---|---|---|
| [AI-001](AI-001-missing-openai-compatible-client.md) | Closed | High | AI | Missing OpenAI-compatible client library and configuration for LiteLLM gateway integration |
| [AI-002](AI-002-missing-simple-mode-fallback.md) | Closed | Medium | AI | Missing runtime simple-mode heuristic fallback wrappers and `AI_SIMPLE_FALLBACK` toggle |
| [AI-003](AI-003-incomplete-prompt-eval-suites.md) | Closed | Medium | AI | Incomplete prompt evaluation suites, missing golden datasets, and missing prompt tasks |
| [BE-001](BE-001-sqlalchemy-deprecated-datetime-utcnow.md) | Closed | Low | Backend | Deprecated `datetime.datetime.utcnow()` usage in SQLAlchemy models producing 31 warnings |
| [BE-002](BE-002-missing-worker-test-coverage.md) | Closed | Low | Backend | Missing dedicated background worker test suite in `apps/worker/tests/` |
| [FE-001](FE-001-missing-playwright-dependencies-and-scripts.md) | Closed | Medium | Frontend | Missing Playwright test runner dependencies and npm script for existing E2E accessibility tests |
| [FE-002](FE-002-npm-instead-of-pnpm-toolchain.md) | Closed | Low | Frontend | Non-standard package manager used (`npm` instead of `pnpm 12`) |
| [INFRA-001](INFRA-001-missing-docker-bake-hcl.md) | Closed | Medium | Infra | Missing `docker-bake.hcl` multi-architecture build configuration |
| [INFRA-002](INFRA-002-missing-worker-in-compose.md) | Closed | Medium | Infra | Missing background task worker service in `compose.yaml` |
| [INFRA-003](INFRA-003-postgres-version-mismatch.md) | Closed | Low | Infra | PostgreSQL version mismatch in `compose.yaml` (v16 instead of v18) |
| [K8S-001](K8S-001-missing-resana-service-library-chart-dependency.md) | Closed | High | K8s | Missing `resana-service` shared library chart dependency in `Chart.yaml` |
| [K8S-002](K8S-002-ingress-instead-of-gateway-api-httproute.md) | Closed | High | K8s | Legacy Kubernetes `Ingress` used instead of Gateway API `HTTPRoute` |
| [K8S-003](K8S-003-missing-cloudnativepg-cluster-manifest.md) | Closed | Medium | K8s | Missing CloudNativePG `Cluster` Custom Resource manifest in Helm templates |
| [K8S-004](K8S-004-missing-external-secrets-and-k8s-hardening.md) | Closed | Medium | K8s | Missing `ExternalSecret`, `NetworkPolicy`, `PodDisruptionBudget`, and `ServiceMonitor` |
| [ENV-001](ENV-001-missing-env-example-and-dev-files.md) | Closed | Medium | Env | Missing `.env.example` and `.env.dev` configuration template files |
| [ENV-002](ENV-002-ci-pipeline-gaps-and-version-drift.md) | Closed | Medium | Env | CI/CD pipeline deficiencies, toolchain version drift, and missing release workflow |
| [DB-001](DB-001-missing-kubernetes-database-migration-job.md) | Closed | Medium | DB | Missing automated database migration Job (`migrate-job.yaml`) in Helm chart |
