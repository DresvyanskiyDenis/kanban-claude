# PROVENANCE: motion

- Source: https://github.com/motiondivision/ai-kit, folder `plugins/motion/skills/motion/`
- Commit: 1e424943582cbbdb6e3f410687e39f96451447bb (2026-10-26, "Route add, build and insert requests to the insert panel (#11)")
- Licence: **unclear.** The ai-kit repo has no LICENSE file at this commit. MIT is claimed only in `packages/motion-ai/package.json` (`"license": "MIT"`, author Matt Perry) and on motion.dev's docs. Nothing is copied from `packages/`. Re-check if a LICENSE file is added upstream.
- Vendored 2026-11-16: markdown only. Every file under the source folder was read. **Installer bypassed:** `npx motion-ai` was not run, and no script from the repo was run. No telemetry, no paid features.
- Replaces the third-party `motion-dev-animations` skill of an earlier private project, which is stale: it uses `easing:` instead of `ease`, the old `scroll(({y}))` callback signature, and targets Motion v11.

## Files

| File | Status | Reason |
| --- | --- | --- |
| `SKILL.md` | kept, edited | See edits below |
| `best-practices/index.md` | kept verbatim | |
| `best-practices/css-or-motion.md` | kept verbatim | |
| `best-practices/base-ui.md` | kept verbatim | |
| `best-practices/motion.md` | kept, edited | "API guidance" line pointed at the Motion MCP |
| `best-practices/react.md` | kept, edited | Same, plus a v14 note |
| `best-practices/vue.md` | kept, edited | Same "API guidance" line |
| `codex/index.md` | kept, rewritten | "Codex" is Motion's name for its docs search, not OpenAI Codex. The original is entirely MCP tool usage (`search-motion-docs`, `search-motion-source`, `motion://` resources) |
| `css-spring/index.md` | kept, rewritten | The original calls the MCP tool `generate-css-easing` |
| `insert/index.md` | removed (whole file) | Motion+ half needs the paid Motion+ MCP; the free half needs `insert-motion-component` on the hosted MCP, which kc-ui does not configure, and its panel renders only in MCP Apps hosts, not the terminal. Nothing usable remains |
| `performance-audit/index.md` | removed | Needs the paid Motion+ MCP (`motion://skills/performance-audit`, `open-performance-report`) and runs unpinned `npx motionscore <url> --agent` |
| `transition-preview/index.md` | removed | Needs the paid Motion+ `open-transition-editor`. Its named-easing cubic-bezier table moved into `css-spring/index.md` |
| `../../agents/motion-reviewer.md` | not copied | MotionScore audit subagent, needs the Motion+ MCP |
| `../../rules/motion.mdc` | not copied | Cursor rule |
| `../../mcp.json`, `.cursor-plugin/`, `assets/`, `README.md` | not copied | Plugin packaging, MCP config, images |

## Edits

### `SKILL.md`

- Frontmatter `description`: removed "MotionScore code and runtime performance audits with Performance Doctor fixes, and the visual transition editor", "CSS spring and bounce generation" → "CSS spring generation", "documentation and example search" → "documentation lookup", removed the "auditing or fixing slow animations, performance, jank or layout thrash via code or runtime, searching Motion docs or examples, adding, inserting or building a Motion component or Motion UI section" triggers.
- `argument-hint`: was `"[subcommand or question, e.g. 'make accordion', 'insert', 'fix animation performance on the homepage', 'audit src/Modal.tsx', 'spring bounce 0.3', 'upgrade', 'how do I animate a list']"`, now `"[question, e.g. 'animate this accordion', 'spring bounce 0.3', 'upgrade', 'how do I animate a list']"`.
- Added a `## kc-ui note` section: Motion v14.14 is current (2026-11); pin `motion` at the installed version; never install `framer-motion` alongside `motion`; do not suggest `motion-plus` unless asked; honour `prefers-reduced-motion` via `<MotionConfig reducedMotion="user">` (and `@media (prefers-reduced-motion: reduce)` in CSS).
- Routing list: removed the Insert panel, Performance Doctor and Transition preview bullets; renamed "Documentation, examples and Motion UI search" to "Documentation and example lookup"; removed "and bounce" / "Give me a bounce easing" from the CSS spring bullet.
- Added `## Docs lookup`: "The Motion MCP server is not configured in kc-ui. For API lookups use context7 with library `/websites/motion_dev`, or fetch the page as Markdown from `https://motion.dev/docs/<page>.md`".
- `## Upgrading Motion`: "resolve through documentation search" → "documentation lookup"; step 2 "Search the codex for `upgrade` on the project's platform. For React that resolves to `react/react-upgrade-guide` … for vanilla JS it is `js/upgrade-guide`. Coming from GSAP, search `migrate from gsap`." → direct `.md` URLs for `react-upgrade-guide` and `upgrade-guide`, GSAP via context7.
- `## Tiers` removed entirely (Motion account, Motion+ MCP, MotionScore, `search-motion-source`, `insert-motion-plus-component`, pricing plans, "mention https://motion.dev/plus once").
- Motion+ component list kept under `## Motion+ (paid)`. Bullet "Do not mention Motion+ for effects that the free `motion` package already covers. When a free build would be much more work, you may tell the user that a ready-made component exists. The choice is the user's." → "Do not mention Motion+ unless the user asks. Build the effect with the free `motion` package."
- `## If the Motion MCP server is unavailable` removed (superseded by Docs lookup).

### `codex/index.md` (rewritten)

- Removed: "Two servers", `search-motion-docs` signature and return type, `motion://` resource links, "2a. Fetching source" (`search-motion-source`), Motion+ sign-in instructions, `motion-plus` private-registry/token instructions, Motion UI multi-file paste rules, shadcn note, saved transitions.
- Added: lookup via context7 `/websites/motion_dev` or `https://motion.dev/docs/<page>.md` (`react-` / `vue-` prefixes, verified 200 `text/markdown` on 2026-11-16).
- Kept: "look it up before implementing", "search by concept, not the word animation", "do not reconstruct gated source from its description", and the Implement rules (adapt styling, never `framer-motion`); "Install any referenced packages" dropped; `motion-plus` rule → "Do not add `motion-plus` (paid) unless the user asks for it."; added "Preserve reduced-motion behaviour."

### `css-spring/index.md` (rewritten)

- `generate-css-easing({ kind, duration, bounce })` replaced with `spring(visualDuration, bounce)` from the free `motion` package, which returns the same `<duration> linear(...)` string (confirmed in context7 `/websites/motion_dev` and `https://motion.dev/docs/css.md`: "A `spring(visualDuration, bounce)` shorthand").
- Removed the `kind: "bounce"` (bouncing-ball) easing: no free equivalent outside the MCP tool, and the related "bounces read better long" guidance and the "drop like it hits the floor" example.
- Example output values marked "illustrative" (they came from the MCP tool, not from `spring()`).
- Added the named-easing cubic-bezier table from the removed `transition-preview/index.md`.
- Kept: settle-duration warning, choosing values, "Only for CSS".

### `best-practices/motion.md`, `react.md`, `vue.md`

- "The latest docs are available via the Motion MCP. Check the [Codex](../codex/index.md) documentation." → "Look up the latest docs with context7 `/websites/motion_dev` or `https://motion.dev/docs/<page>.md`. See the [Codex](../codex/index.md) documentation."
- `react.md` "Versions": appended "v14 has no breaking changes from v13 (it deprecates some internal APIs only)." (source: `https://motion.dev/docs/react-upgrade-guide`, 14.0 section, via context7).

## Network endpoints mentioned

- `https://motion.dev/docs/<page>.md` (docs as Markdown)
- `https://examples.motion.dev` (public demos)
- context7 library `/websites/motion_dev`

Removed from the source: `https://mcp.motion.dev`, `https://mcp.motion.dev/plus`, `https://motion.dev/plus`, `https://motion.dev/dashboard/tokens`, `https://motion.dev/docs/react-motion-plus-installation`, `https://motion.dev/docs/ai-kit`, `npx motionscore`.
