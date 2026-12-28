# Missing Playwright Test Runner Dependencies and NPM Script

**Status:** Closed  
**Severity:** Medium  
**Area:** Frontend  
**Evidence:** 
- [`apps/web/tests/e2e/a11y.spec.ts`](../../apps/web/tests/e2e/a11y.spec.ts#L1-L2): imports `@playwright/test` and `@axe-core/playwright`.
- [`apps/web/tests/e2e/theme.spec.ts`](../../apps/web/tests/e2e/theme.spec.ts#L1): imports `@playwright/test`.
- [`apps/web/package.json`](../../apps/web/package.json#L21-L30): neither `@playwright/test` nor `@axe-core/playwright` is listed in `devDependencies`.
- [`apps/web/package.json`](../../apps/web/package.json#L5-L11): `scripts` does not define `test:e2e`.

**Description:**
End-to-end tests for automated accessibility verification (WCAG 2.2 AA) and theme switching exist in `apps/web/tests/e2e/`, but the required testing frameworks (`@playwright/test`, `@axe-core/playwright`) are missing from `package.json`, and no package script or configuration file (`playwright.config.ts`) exists to run them.

**Impact:**
E2E accessibility tests and browser-level checks cannot be run by developers or in CI, creating blind spots in WCAG compliance and RTL/LTR layout verification.

**Remediation:**
1. Add `@playwright/test` and `@axe-core/playwright` to `devDependencies` in `apps/web/package.json`.
2. Add a `playwright.config.ts` configuration file at `apps/web/`.
3. Add a `"test:e2e": "playwright test"` script in `apps/web/package.json` and a corresponding root script `"test:e2e": "npm --workspace=apps/web run test:e2e"`.

**Related:**
- [docs/rules/engineering-handbook.md §9.4](../../docs/rules/engineering-handbook.md)
- [ENV-002-ci-pipeline-gaps-and-version-drift.md](ENV-002-ci-pipeline-gaps-and-version-drift.md)

**Resolution:**
Added `@playwright/test` and `@axe-core/playwright` to `apps/web/package.json` `devDependencies`, created `apps/web/playwright.config.ts` supporting Persian RTL and mobile viewport projects per handbook §9.6, and added `"e2e"` and `"test:e2e"` scripts to `apps/web/package.json` and root `package.json`.
