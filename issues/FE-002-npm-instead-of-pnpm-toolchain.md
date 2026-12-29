# Non-Standard Package Manager (NPM Instead of PNPM 12)

**Status:** Closed  
**Severity:** Low  
**Area:** Frontend  
**Evidence:** 
- [`package.json`](../../package.json#L9-L17): root scripts invoke `npm --workspace=apps/web`.
- [`package-lock.json`](../../package-lock.json): present at root.
- Missing `pnpm-lock.yaml` and `pnpm-workspace.yaml`.

**Description:**
Resana Engineering Handbook §3 and §7 specify `pnpm 12` as the mandatory monorepo package manager for all Resana frontend workspaces. The repository currently uses `npm` with `package-lock.json`.

**Impact:**
Increases CI installation times, consumes unnecessary disk cache, diverges from the standardized Resana developer experience, and prevents using pnpm-specific workspace filtering.

**Remediation:**
1. Create `pnpm-workspace.yaml` defining `apps/*` and `packages/*`.
2. Generate `pnpm-lock.yaml` using `pnpm import` or `pnpm install`, and delete `package-lock.json`.
3. Update root `package.json` scripts to use `pnpm --filter tajrobe-web ...`.
4. Update CI workflow (`.github/workflows/ci.yml`) to use `pnpm/action-setup@v4`.

**Related:**
- [docs/rules/engineering-handbook.md §3](../../docs/rules/engineering-handbook.md)
- [docs/rules/engineering-handbook.md §7](../../docs/rules/engineering-handbook.md)

**Resolution:**
Migrated repository package manager to `pnpm 12`: created `pnpm-workspace.yaml` with build script whitelist (`allowBuilds`), generated `pnpm-lock.yaml`, deleted `package-lock.json`, updated root `package.json` workspace glob and scripts to `pnpm --filter tajrobe-web`, and updated `deploy/docker/next.Dockerfile` to use `pnpm@12` with `--frozen-lockfile`. All frontend unit tests pass under pnpm.
