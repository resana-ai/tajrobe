# Missing CloudNativePG Cluster Manifest

**Status:** Closed
**Severity:** Medium
**Area:** K8s
**Evidence:** 
- [`deploy/helm/tajrobe/templates/`](../../deploy/helm/tajrobe/templates/): lacks `postgres-cluster.yaml`.
- [`deploy/helm/tajrobe/values.yaml`](../../deploy/helm/tajrobe/values.yaml#L143): hardcodes connection URL pointing to an unmanaged host `postgres-cluster-rw:5432`.
- Engineering Handbook §11.2 & §18 requires each product chart to include `postgres-cluster.yaml` using CloudNativePG.

**Description:**
The Helm chart does not provide a CloudNativePG `Cluster` Custom Resource definition to provision and manage the HA PostgreSQL cluster, automated WAL archiving, and failover in production.

**Impact:**
Automated database cluster provisioning, continuous archiving to object storage, and automated point-in-time recovery (PITR) are unmanaged within the product's GitOps lifecycle.

**Remediation:**
1. Add `deploy/helm/tajrobe/templates/postgres-cluster.yaml` defining a 3-instance `Cluster` (CloudNativePG `postgresql.cnpg.io/v1`).
2. Configure Barman object store backups in the cluster manifest per Engineering Handbook §18.

**Resolution:**
Closed in `feat(k8s): add CloudNativePG Cluster and Pooler manifests for PostgreSQL 18 HA (K8S-003)`:
- Added `deploy/helm/tajrobe/templates/postgres-cluster.yaml` defining 3-instance HA `Cluster` (`postgresql.cnpg.io/v1`) running PostgreSQL 18 with 50Gi storage and Barman cloud WAL archiver and backups to S3 (`tajrobe-backups` objectStore placeholder).
- Added PgBouncer connection pooler (`Pooler` resource) with 2 instances in transaction mode.
- Added configurable `postgres:` section in `values.yaml`.

**Related:**
- [docs/rules/engineering-handbook.md §11.2](../../docs/rules/engineering-handbook.md)
- [docs/rules/engineering-handbook.md §18](../../docs/rules/engineering-handbook.md)
- [DB-001-missing-kubernetes-database-migration-job.md](DB-001-missing-kubernetes-database-migration-job.md)
