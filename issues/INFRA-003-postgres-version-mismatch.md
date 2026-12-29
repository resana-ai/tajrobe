# PostgreSQL Version Mismatch in compose.yaml (v16 vs v18)

**Status:** Closed
**Severity:** Low
**Area:** Infra
**Evidence:** 
- [`compose.yaml`](../../compose.yaml#L3): uses `image: postgres:16-alpine`.
- [`README.md`](../../README.md#L17): specifies `PostgreSQL 18`.
- Engineering Handbook §3 specifies `PostgreSQL 18` as the standard cluster storage engine.

**Description:**
`compose.yaml` provisions PostgreSQL 16 Alpine, whereas the Engineering Handbook and README specify PostgreSQL 18. This creates an environment parity divergence between local development and production.

**Impact:**
Potential subtle differences in PostgreSQL collation behavior, query optimization plans, or SQL features between local development containers and production CloudNativePG clusters.

**Remediation:**
Update `compose.yaml` line 3 to use `postgres:18-alpine` or the official pinned Resana PostgreSQL 18 image.

**Resolution:**
Closed in `feat(infra): add worker service and bump postgres to v18 in compose.yaml (INFRA-002, INFRA-003)`:
- Bumped `postgres` container image in `compose.yaml` to `postgres:18-alpine` establishing environment parity with CloudNativePG 18.

**Related:**
- [docs/rules/engineering-handbook.md §3](../../docs/rules/engineering-handbook.md)
- [K8S-003-missing-cloudnativepg-cluster-manifest.md](K8S-003-missing-cloudnativepg-cluster-manifest.md)
