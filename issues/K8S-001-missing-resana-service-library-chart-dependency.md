# Missing resana-service Shared Library Chart Dependency

**Status:** Closed
**Severity:** High
**Area:** K8s
**Evidence:** 
- [`deploy/helm/tajrobe/Chart.yaml`](../../deploy/helm/tajrobe/Chart.yaml#L1-L15): lacks a `dependencies:` block.
- [`deploy/helm/tajrobe/templates/`](../../deploy/helm/tajrobe/templates/): contains custom handwritten deployment and service templates.
- Engineering Handbook §11.1 & §11.2 mandates that every product chart must depend on library chart `resana-service` (`oci://ghcr.io/resana-ai/charts/resana-service`, version `~3.0.0`).

**Description:**
The Tajrobe Helm chart is implemented as a standalone chart duplicating deployment manifests rather than consuming the canonical `resana-service` library chart.

**Impact:**
Diverges from organization-wide Kubernetes security policies, telemetry sidecar injection, unified labeling, and common probe behaviors maintained centrally in `resana-service`.

**Remediation:**
1. Add `dependencies:` in `deploy/helm/tajrobe/Chart.yaml`:
   ```yaml
   dependencies:
     - name: resana-service
       version: "~3.0.0"
       repository: oci://ghcr.io/resana-ai/charts
   ```
2. Refactor `templates/deployment-api.yaml`, `templates/deployment-web.yaml`, and `templates/deployment-worker.yaml` to utilize `resana-service` helper templates.

**Resolution:**
Closed in `feat(k8s): add resana-service library chart dependency and helper templates (K8S-001)`:
- Added `resana-service` (~3.0.0 from `oci://ghcr.io/resana-ai/charts`) dependency to `deploy/helm/tajrobe/Chart.yaml`.
- Defined helper template bridges in `_helpers.tpl` (`resana-service.labels` and `resana-service.selectorLabels`).
- Updated `deployment-api.yaml`, `deployment-web.yaml`, `deployment-worker.yaml`, and `service.yaml` to reference canonical `resana-service` helpers.

**Related:**
- [docs/rules/engineering-handbook.md §11.1](../../docs/rules/engineering-handbook.md)
- [K8S-002-ingress-instead-of-gateway-api-httproute.md](K8S-002-ingress-instead-of-gateway-api-httproute.md)
