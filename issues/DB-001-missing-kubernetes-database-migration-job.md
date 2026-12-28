# Missing Automated Database Migration Job in Helm Chart

**Status:** Closed
**Severity:** Medium
**Area:** DB
**Evidence:** 
- [`deploy/helm/tajrobe/templates/`](../../deploy/helm/tajrobe/templates/): lacks `migrate-job.yaml`.
- Engineering Handbook §11.2 & §18 requires each product chart to include a `migrate-job.yaml` hook.

**Description:**
The Helm chart lacks a Kubernetes `Job` template configured with Helm pre-install and pre-upgrade hooks to execute `alembic upgrade head` before rolling out new application pod versions.

**Impact:**
When new database revisions are committed, deploying through Argo CD does not automatically migrate the PostgreSQL schema, risking API runtime crashes due to column or relation mismatches with the running database.

**Remediation:**
Add `deploy/helm/tajrobe/templates/migrate-job.yaml` defining a Kubernetes Job annotated with `"helm.sh/hook": pre-install,pre-upgrade` that executes `alembic upgrade head` using `tajrobe-api` container image.

**Resolution:**
Closed in `feat(db): add migrate-job.yaml as Argo CD PreSync hook (DB-001)`:
- Created `deploy/helm/tajrobe/templates/migrate-job.yaml` configured with `argocd.argoproj.io/hook: PreSync` and Helm `pre-install,pre-upgrade` hooks.
- Invokes `alembic upgrade head` using `tajrobe-api` container image under non-root security context prior to pod rollout.

**Related:**
- [docs/rules/engineering-handbook.md §11.2](../../docs/rules/engineering-handbook.md)
- [docs/rules/engineering-handbook.md §18](../../docs/rules/engineering-handbook.md)
- [K8S-003-missing-cloudnativepg-cluster-manifest.md](K8S-003-missing-cloudnativepg-cluster-manifest.md)
