# Provenance

Source repository: https://github.com/GoogleChrome/modern-web-guidance
Release: v1.0.1, commit 64a6d708f5a43f2cd3fde5d4d7db3905ba1bdf65 (committed 2026-11-16)
Vendored on: 2026-11-16
Original location of the guides in the source: `skills/modern-web-guidance/guides/`

## Licence

- The guide text is licensed under Creative Commons Attribution 4.0 International (CC-BY 4.0), as stated in the upstream README: "Documentation and guide content under `guides/` are licensed under CC-BY 4.0". Upstream states that portions are derived from MDN Web Docs (Mozilla Contributors) and W3C, WHATWG and IETF specifications.
- Upstream code is licensed under Apache-2.0. The `LICENSE` file in this folder is upstream's root licence file, copied as shipped (Apache-2.0). Upstream ships no separate CC-BY file, so none is included here; the licence terms are at https://creativecommons.org/licenses/by/4.0/.

Attribution: The guides in this folder are copied from "Modern Web Guidance" by Google Chrome and the Modern Web Guidance contributors (https://github.com/GoogleChrome/modern-web-guidance), licensed under CC-BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Portions of the upstream content derive from MDN Web Docs by Mozilla Contributors and from W3C, WHATWG and IETF specifications. No changes were made to the guides.

## What is here

- `guides/<category>/<id>.md`: 193 guides (1.84 MB), byte-identical to the files at the commit above (checked by SHA-256 against the source tree), in their original category folders: accessibility 4, css 18, forms 19, html 8, performance 26, privacy 1, security 17, ui-atoms 13, ui-behaviors 40, ui-components 22, user-experience 3, visual-design 22.
- `LICENSE`: upstream, unmodified.
- `SKILL.md`, `INDEX.md` and this file are written here. Upstream's `SKILL.md` is not used: it requires running `npx -y modern-web-guidance@latest` before every web task and appending a "Modern Web Guidance" section to replies.

## Left out

Upstream has 210 guide files in 17 categories. Five categories (17 guides) are left out because kc-ui does not build them:

- `built-in-ai` (5): on-device AI APIs in Chrome.
- `wasm` (1): WebAssembly.
- `webmcp` (3): exposing a page to AI agents.
- `pwa` (2): installable and offline apps.
- `js` (6): JavaScript utility guides (dates, time zones and similar), not UI.

All 101 guide ids that the vendored guides cross-reference are themselves vendored. Upstream's separate `chrome-extensions` skill (`skills/chrome-extensions/`) is not vendored either.

## Scan

Every vendored file was scanned by pattern for instruction-like or hostile text: prompt-injection phrases ("ignore previous", "system prompt", "you are an AI"), references to agents or assistants, MANDATORY or MUST directives, reply-footer or disclosure demands, `curl`, `wget`, `npx`, `npm install`, `eval(`, telemetry and analytics hosts, long base64 blobs, invisible or bidi Unicode, and HTML comments. Each hit was reviewed in context.

Result: no text addressed to an agent and no injection. The hits are ordinary web-development content:

- "MANDATORY" (about 440 hits) marks coding rules inside guides, such as feature-detect before loading a polyfill or provide a fallback, plus the CSS value `scroll-snap-type: x mandatory`.
- `npx` (199 hits) appears only as the cross-reference `npx -y modern-web-guidance@latest retrieve "<id>"`. `SKILL.md` tells agents to read `guides/<category>/<id>.md` instead and never run it.
- `npm install <polyfill>`, "telemetry" and "analytics" appear as topics and code samples (analytics batching, `fetchLater`); "footer" means the HTML element.
- 27 guides load polyfills from public CDNs in code samples (unpkg, esm.sh, esm.run, jsdelivr); five URLs are unpinned (`@latest` or no version). `SKILL.md` says to pin a version and add SRI when copying them.

## How INDEX.md was generated

By a small Python script run with `python3 -I`, not kept in this repo. For each vendored guide file it writes one row `| id | category | description | tokens | path |`. The description and token count come from `skills/modern-web-guidance/gen/guides.json` in the npm package `modern-web-guidance@1.0.1` (read as JSON; no package code was run). If an id were missing there, the description would come from the guide list in the upstream `README.md`; none was missing. Regenerate the same way after updating the guides.

## Official plugin not installed

The official plugin (`/plugin marketplace add GoogleChrome/modern-web-guidance`) was deliberately not installed. It runs an unpinned `npx -y modern-web-guidance@latest` on every web task and sends telemetry to play.googleapis.com; per the upstream README ("Telemetry & Privacy") this covers installation counts, the calling agent's name, retrieved guide ids and the agent's search queries. The opt-out is `DISABLE_TELEMETRY=1`.
