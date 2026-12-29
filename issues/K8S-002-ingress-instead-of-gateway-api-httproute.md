# Legacy Kubernetes Ingress Used Instead of Gateway API HTTPRoute

**Status:** Closed
**Severity:** High
**Area:** K8s
**Evidence:** 
- [`deploy/helm/tajrobe/templates/ingress.yaml`](../../deploy/helm/tajrobe/templates/ingress.yaml#L1-L35): defines `kind: Ingress` (`apiVersion: networking.k8s.io/v1`) with `className: envoy`.
- Engineering Handbook §11.1 specifies: "Gateway API with Envoy Gateway for ingress; each product has its own HTTPRoute."

**Description:**
The Helm chart defines a traditional Kubernetes `Ingress` object instead of using the Kubernetes Gateway API standard `HTTPRoute` (`gateway.networking.k8s.io/v1`).

**Impact:**
Cannot leverage Envoy Gateway's advanced routing features, path prefix rewrites, traffic splitting, or canary rollouts prescribed in the Resana platform reference architecture.

**Remediation:**
1. Replace `deploy/helm/tajrobe/templates/ingress.yaml` with an `HTTPRoute` resource targeting Envoy Gateway:
   ```yaml
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: tajrobe-route
   spec:
     parentRefs:
       - name: public-gateway
         namespace: envoy-gateway-system
     hostnames:
       - "tajrobe.resana.ai"
     rules:
       - matches:
           - path: { type: PathPrefix, value: /api }
         backendRefs:
           - { name: tajrobe-api, port: 8000 }
       - matches:
           - path: { type: PathPrefix, value: /mcp }
         backendRefs:
           - { name: tajrobe-api, port: 8000 }
       - matches:
           - path: { type: PathPrefix, value: / }
         backendRefs:
           - { name: tajrobe-web, port: 3000 }
   ```

**Resolution:**
Closed in `feat(k8s): replace legacy Ingress with Gateway API HTTPRoute (K8S-002)`:
- Removed legacy `deploy/helm/tajrobe/templates/ingress.yaml`.
- Created `deploy/helm/tajrobe/templates/httproute.yaml` (`gateway.networking.k8s.io/v1`) with parentRefs targeting Envoy Gateway (`public` in `envoy-gateway-system`), hostnames `tajrobe.resana.ai`, and prefix routing with URL rewriting for `/api`, `/mcp`, and `/`.
- Updated `values.yaml` with `gateway:` and `host:` settings.

**Related:**
- [docs/rules/engineering-handbook.md §11.1](../../docs/rules/engineering-handbook.md)
- [K8S-001-missing-resana-service-library-chart-dependency.md](K8S-001-missing-resana-service-library-chart-dependency.md)
