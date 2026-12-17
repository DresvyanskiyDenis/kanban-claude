# PROVENANCE: unslop

- Source: https://github.com/heydamir/unslop, folder `skills/unslop/`
- Commit: 620163eedb3529d9cd23a3994ed8d287d06f760d (2026-11-15)
- Licence: CC BY 4.0 (LICENSE copied from the repo root). Status: trial (vendored 2026-11-16).
- Attribution (CC BY 4.0 s3(a)): "unslop" by Damir Sokolovsky (@heydamir, https://x.com/heydamir), https://github.com/heydamir/unslop, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Modified: yes, for kc-ui; the changes are listed below. The credit line in SKILL.md and the footers of the reference files are kept as the licence asks.
- Vendored 2026-11-16 after reading every file. Markdown, four reference images and nothing executable.

## Scripts: removed (not vendored)

`scripts/snapshot.mjs`, `scripts/story.mjs`, `scripts/story-path.mjs` and the upstream `test/` were dropped. Findings:

- `snapshot.mjs`: drives Chromium through Playwright against any URL (or local file) the agent is given. Network: only that URL and the stylesheets, images and fonts it references (fetched in-page and inlined as data URIs). Writes `<out>.html` and `<out>.live.png`. No telemetry. Not run here because it needs Playwright, which neither the script nor the skill pins: it `import`s whatever `playwright` is in the project and, when missing, tells the agent to run `npm install -D playwright` and `npx playwright install chromium` (unpinned).
- `story.mjs` (+ `story-path.mjs`): renders the "story video". Local HTTP server on 127.0.0.1 (random port, path-traversal guarded), Playwright screenshots at 60 fps, then `ffmpeg` to mp4, and stamps an "unslop by @heydamir" badge on every video. Same unpinned Playwright, plus a system ffmpeg. No external network, no telemetry. `hyperframes` is the video lead in this repo, so the feature is not wanted either.
- None of the three does a runtime `npm install` or `npx`; the problem is the unpinned install they ask for. The live-URL step in SKILL.md now uses the Playwright or lightpanda MCP instead.

## Removed

- `scripts/`, `test/`, `examples/` (three vibecoded sample pages and `blob.webp`), `agents/openai.yaml` (Codex metadata), `.claude-plugin/`, `CITATION.cff`, `.gitignore`.
- `README.md`: install instructions (plugin, Codex, Antigravity, unpinned `npm install -D playwright`, `npx playwright install chromium`) and the "Hire the unslopper" paid-service ad.
- `references/refs/story-dashboard-frames.webp` (only used by the story video). The other four reference images are kept and were viewed: none carries metadata (VP8 chunk only).

## Edits to the vendored text

- `SKILL.md` frontmatter `description`, narrowed so it does not steal greenfield builds or critique. Original:
  > Turns vibecoded, AI-looking UI into a designed interface with its own character. Finds a direction from the product itself, then fixes spacing, color, icons, copy, type, layout, details, visuals and motion in that order, and can generate a real hero visual with an image tool when one is available. Use when the user asks to unslop, polish, clean up or redesign a screen so it stops looking AI-generated, or when a UI shows the usual tells like purple gradients, glows, gradient text, emoji labels, "New ✨" badges, glossy blobs, uppercase tracked labels, pulsing elements or uneven spacing. Works on React, Tailwind, HTML and CSS, for dashboards, apps and landing pages.

  New:
  > Fix or redesign an existing, vibecoded screen that already looks AI-generated (purple gradients, glows, gradient text, emoji labels, "New ✨" badges, glossy blobs, uppercase tracked labels, pulsing elements, uneven spacing). Audits the slop, sets a direction from the product, then redlines the screen in nine ordered passes (spacing, color, icons, copy, type, layout, details, visuals, motion). Use only when the user hands over an existing screen, file or URL to clean up or redesign. Not for greenfield builds (design-taste-frontend leads those) and not for critique or polish of a finished build (impeccable leads that).
- Local change 2026-11-16 (routing): in the new description, "design-taste-frontend leads those" now reads "taste leads those" (623 → 607 chars); `taste` leads new builds.
- `SKILL.md` frontmatter: removed `metadata.site` (the author's paid-service page).
- `SKILL.md` credit line: now links the repo and points to LICENSE and this file.
- `SKILL.md` step 1: the `node scripts/snapshot.mjs ...` instruction replaced by "open it with the Playwright MCP or lightpanda, rebuild the screen as one static HTML file".
- `SKILL.md`: removed run step 8 (record) and the whole "Story video" section (needs the dropped scripts).
- `references/visuals.md`: "ask before running" became "get their OK before every run" (repo rule: paid generation needs the owner's OK per action); "offer to connect an MCP server for fal, Replicate, ..." became "never install or connect a service yourself".
- `references/refs.md`: dropped the story-frames row; noted that `examples/dashboard.html` is upstream only.
- Reference footers ("Part of unslop by ... CC BY 4.0") untouched.
