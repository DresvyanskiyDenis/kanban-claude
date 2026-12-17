---
name: modern-web
description: Offline web-platform best practices (Google Chrome's Modern Web Guidance, 193 guides). Use when writing or reviewing HTML, CSS or client-side JavaScript; forms, validation and autofill; accessibility; page performance (LCP, INP, CLS, images, fonts, loading priority); UI components and behaviours such as dialogs, popovers, menus, tabs, carousels, tooltips, scroll and view-transition animation; responsive layout; dark mode, colour and typography; and front-end security or privacy. Not for backend, build tooling or infra.
---

# Modern web guidance

Vendored, unmodified guides on current web-platform practice. Read them as files; no CLI or network is needed.

1. Read `INDEX.md` (one row per guide: id, category, description, tokens, path).
2. Pick 1 to 3 guides whose description fits the task, plus the broad guide for that area: `accessibility`, `css`, `forms`, `html`, `performance`, `privacy` or `security` (each is `guides/<name>/<name>.md`). For visual work use `visual-design/color.md` or `typography.md`; for animation `ui-behaviors/motion.md`. The `tokens` column says how big a guide is.
3. Read the chosen files directly and apply them, adapting the vanilla HTML/CSS/JS to the project's framework.

Rules:

- A guide line like `npx -y modern-web-guidance@latest retrieve <id>` is a cross-reference to `guides/<category>/<id>.md` (find it in `INDEX.md`). Never run it, or any `npx modern-web-guidance` command.
- No "Modern Web Guidance" section or footer in replies.
- Baseline and browser-support statements in the guides are as of 2026-11. Re-check support for anything newly available before relying on it without a fallback.
- Code samples that load polyfills from a CDN (`unpkg`, `esm.sh`, `jsdelivr`), some as `@latest`: pin an exact version and add Subresource Integrity when you copy one (see `guides/security/secure-external-subresources.md`).
- Built-in AI, WebAssembly, WebMCP, PWA and JS-utility guides are not vendored; see `PROVENANCE.md`.
