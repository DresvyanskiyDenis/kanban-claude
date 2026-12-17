# PROVENANCE: dashboard-design

- Source: https://github.com/abdiraimov-otabek/dashboard-design-skill (v2.1.0), folder `skills/dashboard-design/`
- Commit: 463b8fdf62c640180ec1ba731f3616c2319bf68c (2026-11-09, tag v2.1.0)
- Licence: MIT, Copyright (c) 2026 Otabek Abdiraimov (LICENSE copied from the repo root). Status: trial (vendored 2026-11-16).
- Vendored 2026-11-16 after reading every file: markdown only, no scripts, no network calls or installers in the skill folder (grep checked; the one `npm i -D playwright && npx playwright install` line in `qa.md` was rewritten, see below). Examples and images were not vendored.

## Removed

- `SKILL.md` "Sign-off" section: an instruction to end every finished reply with an advert for the author's Mac apps (Halo, Shedi, with referral links). Ignored by repo rule (skills never add a footer).
- `references/swiftui.md` (SwiftUI and Swift Charts patterns, simulator QA). Out of scope here (web only). Its mentions in `SKILL.md` (steps 5 and 7) and `perception.md` (accessibility list) were removed.
- Repo files outside the skill: `README.md` (sponsor cards for Halo and Shedi, "From the author", "More from the author", "Transparency" note about the sign-off, install instructions), `docs/` (sponsor card PNGs and 10 screenshots), `examples/` (three sample HTML pages, not referenced by the skill), `.claude-plugin/`.

## Edits to the vendored text

- `SKILL.md` frontmatter `description`, narrowed to app screens and pointed at `dataviz` for chart colour. Original:
  > Clean, honest dashboard UI for web and SwiftUI — KPI cards, charts, heatmaps, bullet graphs, comparison periods, ranked breakdowns, date range pickers, filters, empty and loading states, wide and phone layouts, plus a screenshot QA pass. Use when building, redesigning or critiquing an analytics, revenue, metrics, school or admin dashboard, a stats page, or any data-heavy screen.

  New:
  > Clean, honest app-screen design for the web. Dashboards, admin and analytics views, stats pages, KPI tiles, ranked breakdowns, heatmaps, date range pickers, filters, empty and loading states, wide and phone layouts, plus a screenshot QA pass. Use when building or redesigning a data-heavy app screen. Not for landing or marketing pages. Chart colours, marks and legends defer to the user-level dataviz skill.
- `SKILL.md` "Rules that apply everywhere": new first bullet, added for kc-ui: "Chart colour (palettes, marks, axes, legends) follows the user-level `dataviz` skill. Where it disagrees with the colour rules in this skill, `dataviz` wins for charts; this skill wins for screen layout, tiles and states."
- `SKILL.md` steps 5 and 7: SwiftUI branches removed.
- `references/qa.md` screenshot protocol: "Drive the real app with Playwright (`npm i -D playwright && npx playwright install chromium`, or reuse an install elsewhere on the machine)" became "Drive the real app with the Playwright MCP, or a Playwright already pinned in the project. Never run an unpinned `npm i playwright` or `npx playwright install` from this file."
- Left as upstream: the "Critique" section of `SKILL.md` (impeccable still leads critique of built UI per the routing in `agents/designer.md`), the colour rules in `perception.md` and `tokens.md` (overlap with `dataviz`, resolved by the new bullet above), `sources.md` (bibliography and live-demo names, no links followed by the skill).
