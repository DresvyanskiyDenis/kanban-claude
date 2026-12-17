# Provenance: presentation skill

## Sources

| What | From |
| --- | --- |
| `assets/starter.html` | the author's earlier presentation plugin: its starter deck, read from the owner's notes (`src/starter.html` of one finished deck). Engine, structural variables, mapping block, generic archetypes, print and notes kept; brand-specific material removed (below). |
| `scripts/deck-export.mjs`, `scripts/deck-gate.js`, `tests/` | written for this repo (kc-ui's deck skill, then reworked here for the starter's contract) |
| `references/deck-contract.md` | reconstructed from the starter's comments and the author's notes; the original document was lost (its full §7 table is marked GAP) |
| `scripts/extract-pptx.py`, `LICENSE` | https://github.com/zarazhangrui/frontend-slides at `9906a34d640d2111f724544cbc50f7f130569ae1`, MIT, Copyright (c) 2025 Zara Zhang; both verbatim |

## What changed from the starter

Removed:

- The corporate brand pack (palette, tokens, two embedded base64 font files) and every brand
  name. The BRAND PACK block now holds `skills/brand/brands/dresvyanskiy/tokens.css`, verbatim.
- The brand's banner cover, its slide grammar (about 400 lines of CSS), the 25 slide-library
  examples built on it (agenda, timelines, org charts, picture layouts, world map, native charts),
  the per-slide footer with a base64 logo, and the footer slide-number loop.
- The chart drawer (`data-chart`): it existed to feed native PPTX charts to the earlier
  plugin's own exporter, which is gone. dom-to-pptx exports an `<svg>` chart as a picture.
- Every `color-mix()` fallback in the mapping block: `color-mix()` computes to a colour
  dom-to-pptx cannot read (§7), so the pack now names every token the mapping reads
  (`text-subtle`, `text-inverse-muted/-subtle`, `border-inverse(-strong)`, `bg-inverse-muted`,
  `accent-ink`, `accent-on-dark`, `tone-N-ink`, status inks), and tinted panels use
  `--panel-bg`. `--font-export-safe` (read only by the old exporter) dropped.

Changed: the cover rewritten as a plain claim cover with `data-placeholder` on the claim and the
`<title>`; comments describing the old exporter rewritten for dom-to-pptx. Later the slide layer
was rewritten for the owner's brand (`skills/brand/brands/dresvyanskiy/DESIGN.md`): stations,
spine, witness-note margin, two-tone claims, a generated title block, the running section name
in the top band; `SEGS`, the segment rail, `data-tone`, and the `diagram`, `cards` and `full`
archetypes removed; `table`, `code` and `picture` added; the engine is unchanged.

## What changed from kc-ui's deck skill

Removed, with the multi-style workflow they served (one brand pack per deck replaces style
presets): `bold-template-pack/` (34 templates), `STYLE_PRESETS.md`, `html-template.md`,
`animation-patterns.md`, `viewport-base.css`, the old `SKILL.md` and its unified diff against
upstream, `tests/gate-fixture.html`, `tests/export-deck/deck.html` (`photos/bars.png` kept, now
`tests/photos/`). The upstream deploy and raster-PDF scripts had already been dropped there.

Changed:

- `deck-gate.js` moved to `scripts/`, drives slides through `window.__deck`, skips chrome and
  notes, adds `contract()` (§1-§5, §8, placeholders) and the §7 per-element refusals; type floor
  24px as upstream (the brand's note size); `clipped` tolerates the half-leading of the font in
  use on a visible-overflow box; `font-missing` also checks the mono role.
- `deck-export.mjs`: new `check` command; pinned light scheme, reduced motion, transitions off;
  refuses on page errors, console errors and failed requests; PDF through `beforeprint` on A4
  landscape with `max /Count` page counting; PPTX hides `data-export="skip"` and shows every
  slide with `.on`; PPTX embeds every `@font-face` from an explicit list (auto-detection is off:
  it embeds only families a slide uses and takes a src's first `url()`, often a WOFF2), refuses
  faces it cannot embed and reads the written package back.
- Tests: `tests/variants.mjs` derives a passing deck and ten broken ones from the starter (one a missing mono face);
  `run.sh` asserts each refusal on `check`, `verify`, `pdf` and `pptx`, and four font decks
  (WOFF2-only, `fsType` restricted, aliased family, no bold face) refused by `pptx` alone.
- `tests/fonts/`: Onest Regular and Bold, static TTF, from the Onest project
  (github.com/googlefonts/onest), SIL OFL 1.1, licence in `tests/fonts/OFL.txt`; the font-refusal
  decks are built from it. The passing deck embeds the brand pack's own `fonts/` (Onest and
  JetBrains Mono).

## Export tooling

Unchanged from kc-ui: `playwright` 1.65.1 (Apache-2.0) and `dom-to-pptx` 2.1.2 (MIT), pinned in
`package-lock.json`, installed with `ignore-scripts`. Only `dist/dom-to-pptx.bundle.js` is used.
`npm audit` as recorded there: one high advisory chain via `image-size` in `pptxgenjs`; exposure
is a crafted image hanging an export on the author's machine.

## Not verified

- No PPTX was opened in PowerPoint or LibreOffice here; correctness is from python-pptx.
- That PowerPoint resolves an embedded face by the file's family name, not the CSS alias, is
  why `font-embed` demands they match; not confirmed in PowerPoint here.
