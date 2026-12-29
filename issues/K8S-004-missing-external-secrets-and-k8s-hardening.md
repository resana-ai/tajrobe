# Missing ExternalSecret, NetworkPolicy, PDB, and ServiceMonitor

**Status:** Closed
**Severity:** Medium
**Area:** K8s
**Evidence:** 
- [`deploy/helm/tajrobe/templates/configmap.yaml`](../../deploy/helm/tajrobe/templates/configmap.yaml#L1-L25): embeds environment configuration including database URLs in plaintext.
- [`deploy/helm/tajrobe/templates/`](../../deploy/helm/tajrobe/templates/): lacks `externalsecret.yaml`, `networkpolicy.yaml`, `pdb.yaml`, and `servicemonitor.yaml`.
- Engineering Handbook §11.1 requires: "Secrets never in Git: External Secrets Operator reads from Vault. Every workload has: requests and limits, three probes, PodDisruptionBudget, topologySpreadConstraints, NetworkPolicy with default deny, ServiceMonitor."

**Description:**
The Helm chart lacks essential Kubernetes operational and security manifests mandated by the Resana platform standard:
1. `externalsecret.yaml`: to sync credentials (`DATABASE_URL`, `LITELLM_API_KEY`, `JWT_SECRET`) from Vault.
2. `networkpolicy.yaml`: to enforce default-deny ingress and strict namespace egress.
3. `pdb.yaml`: PodDisruptionBudgets for high-availability during node upgrades.
4. `servicemonitor.yaml`: Prometheus Operator scrape definitions.

**Impact:**
Sensitive secrets risk exposure through Git or ConfigMaps; workloads lack protection against node draining disruption; ingress/egress network isolation is unenforced; Prometheus metrics are not auto-discovered.

**Remediation:**
1. Add `templates/externalsecret.yaml` (`external-secrets.io/v1beta1`) syncing secrets from the platform Vault store.
2. Add `templates/networkpolicy.yaml` establishing default-deny with explicit ingress/egress rules.
3. Add `templates/pdb.yaml` with `minAvailable: 1` for `api` and `web`.
4. Add `templates/servicemonitor.yaml` scraping `/metrics` on port 8000.

**Resolution:**
Closed in `feat(k8s): add ExternalSecret, NetworkPolicy, PDB, and ServiceMonitor manifests (K8S-004)`:
- Added `templates/externalsecret.yaml` (`external-secrets.io/v1`) syncing from Vault path `products/tajrobe` via `ClusterSecretStore`.
- Added `templates/networkpolicy.yaml` with default-deny baseline and explicit ingress/egress rules for `envoy-gateway-system`, PostgreSQL, Valkey, Kafka, Core, Kube-DNS, and LiteLLM gateway (`ai-gateway:4000`).
- Added `templates/pdb.yaml` enforcing `minAvailable: 1` on `api` and `web` deployments during cluster maintenance.
- Added `templates/servicemonitor.yaml` scraping `/metrics` on port 8000 for Prometheus Operator.
- Wired optional `secretRef` into `deployment-api.yaml` and `deployment-worker.yaml`.

**Related:**
- [docs/rules/engineering-handbook.md §11.1](../../docs/rules/engineering-handbook.md)
- [docs/rules/engineering-handbook.md §17](../../docs/rules/engineering-handbook.md)
