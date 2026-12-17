# Quality gates for pages

Researched 2026-11-16 (versions from registry.npmjs.org; re-check before pinning in a lockfile). All run headless on Linux, no account, no paid service.

| Job | Tool | Pin | How |
|---|---|---|---|
| Look at it (screenshot loop, breakpoints, console) | Playwright MCP (user-level) | - | Screenshot 375 / 768 / 1280 / 1920, compare with the reference, fix, repeat. The loop is the anti-slop mechanism, not the number of skills. |
| Performance trace, CWV insights | `chrome-devtools` MCP (`.mcp.json`) | `chrome-devtools-mcp@1.13.0` | Use `performance_start_trace` only; its screenshot/navigation tools duplicate Playwright. Flags `--no-usage-statistics --no-performance-crux` keep it off Google telemetry/CrUX. |
| Lab perf score (LCP, CLS, TBT) | `lighthouse` CLI | `13.6.0` devDependency | `lighthouse URL --quiet --chrome-flags="--headless=new" --no-enable-error-reporting --output=json`; threshold with jq. |
| Accessibility (WCAG 2.2 AA, BFSG) | `@axe-core/playwright` | `4.14.x` | Tags `wcag2a wcag2aa wcag21aa wcag22aa`. Gradient/image backgrounds come back "incomplete": check by eye. A manual keyboard + screen-reader pass is still required for BFSG. |
| Visual regression | `@playwright/test` `toHaveScreenshot` | `1.65.1` | No extra dependency. |
| HTML validity | `html-validate` | `11.21.1` | `vnu-jar` is more authoritative but needs Java. |
| Design slop / UX critique | `impeccable` skill (`critique`, `audit`, `polish`) | vendored v3.8.0 | After the build, never as the builder. |

Rejected: `vercel-labs/agent-browser` (second browser stack duplicating Playwright MCP; its skill is a stub that defers to the binary), `@lhci/cli` (adds only median-of-N until CI exists), pa11y and `@axe-core/cli` (heavier, no extra coverage), BackstopJS (no release since 2024-09), 21st.dev Magic MCP (paid cloud, overlaps shadcn), third-party Iconify/Google Fonts MCPs (unknown provenance; use `lucide-react`/`@iconify/react` and self-hosted `@fontsource/*` — Google Fonts CDN is a GDPR issue in Germany).

Wrap the CLI gates in one `npm run gate` per project, and run the gate on every path that ships (build, deploy, export), not only on a verify command.
