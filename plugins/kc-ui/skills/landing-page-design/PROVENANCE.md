# Provenance

- Source: https://github.com/elayadesign/ai-design-skills (path `skills/landing-page-design/`)
- Commit: 456d9e0d3e2d84c748bb143c6ca3d90c45e16213
- Installed: 2026-11-13, by hand (not `npx skills add`), after a manual read of every line
- Licence: MIT, Copyright (c) 2026 Elaya (see `LICENSE`). SKILL.md also embeds the MIT notice for Leonxlnx/taste-skill, from which parts were adapted.
- Runtime dependencies: none. Single markdown file, no scripts, no hooks, no `allowed-tools`. It only tells the agent to output Tailwind-based pages (Geist/Manrope/Poppins fonts, Phosphor/Solar/Iconamoon icons, optional Framer Motion) in whatever stack the project uses.
- Removed: nothing. `SKILL.md` is identical to upstream except the frontmatter `description` (see "One edit" below). The sibling skill `figma-designer` was not installed (not wanted). Upstream repo files (README, validator script, CI workflow, banner image) were not copied.
- Known conflicts with other skills: `taste` (gradients, fonts, nav glass, hairline/mono, numbering, tagline section); `taste` leads visual decisions.

## One edit: frontmatter `description` narrowed (2026-11-13)

Reason: the upstream description triggers on "ANY ... web UI, page section, component, or prototype" and on every font, spacing, radius, colour, icon or transition choice. In this repo the skill leads only landing pages and marketing sites (intake, structure, copy, FAQ, on-page SEO), and `taste` owns visual decisions (see `agents/designer.md`, skill routing). The body of `SKILL.md`, including its "Scope" section, is unchanged.

Original description, verbatim:

```
Complete system for building high converting landing pages: intake questions, page structure, layout selection, conversion copywriting, SEO, plus strict visual rules for typography, spacing, corner radius, backgrounds, hero layout, icons, and motion. Use this skill whenever building, editing, styling, reviewing, or writing copy for ANY landing page, marketing site, web UI, page section, component, or prototype, even when the user does not mention design, conversion, tokens, or a design system. Always consult it before choosing page sections, headlines, CTAs, fonts, font sizes, spacing values, border radii, background colors, icons, or transitions.
```

## Local changes 2026-11-16 (routing; re-apply after an update)

Where this file says `design-taste-frontend`, read `taste` (vendored tasteskill 2.5.1, the visual lead in kc-ui).

- Local change: frontmatter `description` narrowed again (504 → 522 chars): front-loads structure, copy, FAQ and on-page SEO (Part A), drops the "strict visual rules" clause, ends "Not for: visual decisions … (use taste; Part B is superseded in this repo), dashboards or app screens (use dashboard-design), other web UI or components." The 2026-11-13 description is not kept in this repo.
- Local change: body "Scope" line. Was: "Apply to all web UI work: landing pages, marketing sites, components, dashboards, prototypes, and design reviews. When a rule here conflicts with a framework default, this file wins. When the user's explicit prompt conflicts with a rule, the user wins." Now limited to landing-page structure and copy, with Part B superseded by `taste`.
- Local change: one blockquote under the "PART B — Visual system" heading marks Part B as superseded by `taste`. Part B's rules are otherwise untouched.
