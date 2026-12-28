# CI/CD Pipeline Deficiencies, Version Drift, and Missing Release Workflow

**Status:** Closed  
**Severity:** Medium  
**Area:** Env  
**Evidence:** 
- [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml#L31): pins Python `3.12` (Handbook §3 & §15 requires `3.14`).
- [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml#L49): pins Node `22` with `npm` (Handbook §3 & §15 requires `Node 24` with `pnpm 12`).
- [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml#L141): Trivy scanner step uses `exit-code: "0"`, making vulnerability scanning non-blocking.
- [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml#L108-L155): only builds `tajrobe-api` and `tajrobe-web`; omits `tajrobe-worker`.
- Missing `.github/workflows/release.yml` with Release Please, cosign signing, and GHCR publishing.

**Description:**
The GitHub Actions continuous integration pipeline deviates from the Resana Engineering Handbook standards:
1. Toolchain versions lag behind platform specifications (Python 3.12 vs 3.14, Node 22/npm vs Node 24/pnpm 12).
2. The Trivy container scan does not fail the build when CRITICAL or HIGH vulnerabilities are detected (`exit-code: "0"`).
3. The background worker container image is not built or scanned in CI.
4. E2E browser tests (`apps/web/tests/e2e/`) are never executed.
5. There is no automated release workflow (`release.yml`) to generate GitHub releases, build multi-arch images via `docker-bake.hcl`, sign container images with `cosign`, generate Syft SBOMs, or publish Helm charts to GHCR.

**Impact:**
Unvetted container vulnerabilities can reach production; release artifacts are not automatically published or cryptographically verifiable by Kyverno in the cluster.

**Remediation:**
1. Upgrade `ci.yml` actions to Python `3.14` and Node `24` with `pnpm 12`.
2. Change Trivy `exit-code` to `"1"` on CRITICAL/HIGH severities.
3. Add a Playwright E2E testing job for web accessibility and theme verification.
4. Add building and scanning of the `tajrobe-worker` container image.
5. Create `.github/workflows/release.yml` implementing Release Please, cosign signing, and GHCR OCI chart/image publication per Handbook §15.3.

**Related:**
- [docs/rules/engineering-handbook.md §15](../../docs/rules/engineering-handbook.md)
- [INFRA-001-missing-docker-bake-hcl.md](INFRA-001-missing-docker-bake-hcl.md)
- [FE-001-missing-playwright-dependencies-and-scripts.md](FE-001-missing-playwright-dependencies-and-scripts.md)

**Resolution:**
Modernized `.github/workflows/ci.yml` to target Python 3.14 and Node 24 with pnpm 12, added dedicated `test-e2e` (Playwright) and `ai-eval` stages, added `tajrobe-worker` build and Trivy vulnerability scan, and updated Trivy `exit-code` to `"1"` for CRITICAL/HIGH severities. Created `.github/workflows/release.yml` for automated Release Please versioning, multi-architecture image publication, cosign signing, and Helm chart OCI pushing to GHCR.
