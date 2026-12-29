# Missing docker-bake.hcl Multi-Architecture Build Configuration

**Status:** Closed
**Severity:** Medium
**Area:** Infra
**Evidence:** 
- Root repository tree lacks `docker-bake.hcl`.
- Engineering Handbook §10.4 explicitly requires `docker-bake.hcl` defining build groups and multi-arch targets (`linux/amd64`, `linux/arm64`).

**Description:**
The repository lacks `docker-bake.hcl` for orchestrating unified container image builds across the `api`, `web`, and `worker` components. Container builds currently rely on disjointed `docker build` commands or separate GitHub Actions steps.

**Impact:**
Developers and CI pipelines cannot execute atomic multi-target, multi-architecture (`amd64`/`arm64`) image builds with synchronized cache and tag variables.

**Remediation:**
1. Create `docker-bake.hcl` in the repository root.
2. Define variable `TAG` (default `"dev"`) and `REGISTRY` (default `"ghcr.io/resana-ai/tajrobe"`).
3. Define group `"default"` targeting `["api", "web", "worker"]` with platforms `["linux/amd64", "linux/arm64"]` and respective Dockerfile paths.

**Resolution:**
Closed in `feat(infra): add docker-bake.hcl multi-architecture build configuration (INFRA-001)`:
- Created `docker-bake.hcl` declaring `api`, `worker`, and `web` targets.
- Configured multi-arch platforms (`linux/amd64`, `linux/arm64`) with max provenance and SBOM attestations per Engineering Handbook §10.4.

**Related:**
- [docs/rules/engineering-handbook.md §10.4](../../docs/rules/engineering-handbook.md)
