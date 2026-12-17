# Deck contract

What a deck must be so that the gate, the PDF and the PPTX all see the deck the presenter sees.
`assets/starter.html` meets every rule; `scripts/deck-gate.js` and `scripts/deck-export.mjs`
enforce them. Every rule refuses; nothing here is a warning.

Source: the starter's own comments and the author's notes from the earlier presentation plugin.
The original contract document was lost; this is a reconstruction. Where the starter and the
reconstruction disagreed, the starter won. Gaps are marked **GAP**.

| § | Rule | Enforced by (issue kind) |
| --- | --- | --- |
| 1 | Fixed 1920×1080 stage, inlined styles | `deck-0x0`, `deck-ratio`, `deck-size`, `stage`, `external-css` |
| 2 | `section.slide` is a direct child of `#deck` | `slide-not-child`, `no-slides` |
| 3 | `window.__deck` drives the deck | `deck-api` |
| 4 | Notes are a real hidden element | `notes-visible` |
| 5 | One real face per role, loaded before measuring; embedded in the PPTX | `font-missing`, `load-error`; `font-embed` in `pptx` |
| 6 | Print through zoom, one A4 page per slide | page count in `pdf` |
| 7 | Only constructions the PPTX export carries | `pptx-*` |
| 8 | The brand pack sets tokens only | `pack-markers`, `pack-geometry`, `pack-property`, `pack-rule`, `pack-shadowed` |
| – | Starter placeholders replaced | `placeholder` |
| – | Nothing leaves the slide, nothing is cut, nothing under 24px | `outside-slide`, `clipped`, `overlap`, `small-text` |

## §1 Stage

- `#deck` is a fixed 1920×1080 CSS px box (`--design-w`, `--design-h`, declared once in the
  structural `:root`). It is scaled to the window by `zoom:var(--k)`, set by `fit()`, never by
  `transform:scale()`: Chrome lays SVG text out against a transform's scale and can keep a stale
  value; zoom forces a real relayout.
- `main#stage` sits outside `#deck`. Its viewport units are invisible to the export; at the
  1920×1080 export viewport `--k` is exactly 1.
- Inside `#deck` every size is an absolute px in design space: no `vw`, `vh`, `clamp()`.
- Everything is inlined: no `<link rel=stylesheet>`, no `@import`, no CDN script (vendor it).
  Fonts and photos are sibling files (`fonts/`, `photos/`), never base64 in the HTML.
- A deck that renders 0×0 is refused. One once exported "green" because every check passed
  vacuously on an empty box.

## §2 Slides

`section.slide` elements are direct children of `#deck`. The engine, the gate and the exporter
all select `#deck > section.slide`; a slide inside a wrapper is invisible to all three, so the
gate refuses any `section.slide` that is not a direct child. The safe area is padding on the slide,
not a wrapper.

## §3 Navigation API

`window.__deck = { steps, slides, go, at, jump }`. The gate, the screenshot loop and the exporter
drive the deck through it, never by synthesising key events.

- `go(step)` shows a step, `at(slide)` is the first step of a slide, `jump(key)` goes to the
  slide with that `data-key` (speaker notes name slides by key, never by number).
- Reveals: `[data-r="n"]` gets `.sh` at step n. A slide with reveals opens on step 1, never on an
  empty reveal state. `?all` opens every reveal; the export loads the deck with it.

## §4 Speaker notes

`<div class="notes">` inside each slide: a real element, `display:none` on screen, read through
`textContent`. A `data-*` attribute yields empty notes pages. The PPTX export copies it into the
slide's notes; the PDF handout prints it under the slide. `N` shows it on screen.

## §5 Fonts

- One real face per role: `--deck-font-heading`, `--deck-font-body` and `--deck-font-mono`. The
  gate loads the first family of each at 400 and 700 and compares its advance width against two
  different fallbacks (monospace, serif). If the width equals both, the face did not resolve:
  refused (one difference is enough, since a mono face can match the monospace fallback). A
  generic family (`sans-serif`, `system-ui`) as the first name is refused.
- Computed `font-family` is not the resolved face, and `document.fonts.check()` returns true for
  a family that resolved to nothing. Neither is used.
- Any `@font-face` whose status is `error`, and any failed request, is refused.
- No silent Arial: a fallback at measure time moves every box, and the PPTX inherits the wrong
  geometry.
- The PPTX carries the faces. `pptx` embeds every `@font-face` of the deck (not only the
  families a slide happens to use) as PowerPoint's EOT `.fntdata` and refuses (`font-embed`, no
  file written) when a face cannot go in:
  - no `.ttf`/`.otf` `url()` in its `src` (WOFF, WOFF2 or `local()` only);
  - a variable font (an `fvar` table): one static TTF per weight;
  - OS/2 `fsType` restricted (`0x0002`) or bitmap-only (`0x0200`);
  - a CSS family the file's name table (IDs 1/16) does not carry: PowerPoint finds the embedded
    face by that name;
  - two rules in one of PowerPoint's four slots (regular, bold, italic, bold italic);
  - a heading, body or mono role family without a rule at 400 and at 700: an
    installed face or a synthetic bold is not embedded.
  After the export it reads the package back and refuses when a declared family and slot is not
  in `presentation.xml`'s `embeddedFontLst` with a non-empty `ppt/fonts/*.fntdata` behind it.
- So the pack's faces are static TTFs in `fonts/`: `src:url("fonts/<file>.ttf") format("truetype")`.
  A family named only by `local()` or WOFF2 cannot export a PPTX: where it is not installed the
  gate refuses it (`font-missing`), where it is `pptx` does (`font-embed`).
- PowerPoint uses embedded fonts; LibreOffice ignores them and substitutes. Say so when handing
  a PPTX over.

## §6 Print

- `@page { size: A4 landscape; margin: 8mm 10mm }`. Each slide is one page, scaled with
  `zoom: var(--print-zoom)` on a slide fixed at 1920×1080 (.545 = ~1047 px printable width /
  1920, with room for the notes under it). Change the margins and the
  number is recomputed, never nudged.
- `page.pdf()` fires no `beforeprint`. The exporter dispatches it, waits until the
  `.print-page` count equals the slide count, prints, and counts the pages from the PDF's page
  tree (`max /Count`). A page count different from the slide count writes nothing.
- Reveals are all open in print; chrome is `display:none`.

## §7 PPTX export (dom-to-pptx 2.1.2)

The PPTX is editable: text boxes, shapes and tables, not a picture per slide. Constructions that
dom-to-pptx cannot carry are refused by the gate on every slide element outside tables and SVG:

| Refused (issue kind) | Build it instead |
| --- | --- |
| Any gradient (`pptx-gradient`) | a solid fill |
| `background-image` on an element (`pptx-bg-image`) | a real `<img>` (sibling file) |
| Asymmetric `border-radius` (`pptx-radius`) | one radius on all corners |
| Border on two or three sides (`pptx-border`) | the rule as its own sized block (`.hr`, `.vbar`), or a one-sided border on the list, not the row |
| A one-sided border with a nonzero radius (`pptx-border`) | radius 0, or a bar child |
| `::before` / `::after` content (`pptx-pseudo`) | a real element |
| A colour that does not compute to `rgb()`/`rgba()`: `color-mix()`, `oklch()`, `lab()` (`pptx-color`) | a named token with a hex value |
| `position:absolute` on an `<svg>` (`pptx-svg-absolute`) | position a wrapper, keep the svg in flow |

Measured on the starter with dom-to-pptx 2.1.2:

- A one-sided border at radius 0 (`.rows` hairlines, the cover's meta strip) exports as a small
  picture of the line; the text beside it stays editable text. Allowed.
- Inline `<svg>` becomes one picture (vector with a PNG fallback). An `<img>` stays a picture.
- `display:none`, `visibility:hidden` and `opacity:0` nodes are dropped. Chrome carries
  `data-export="skip"` and is set to `display:none` before export; chrome that must keep its box
  uses `visibility:hidden`.

Fix a refusal by a different construction, not a different look.

**GAP.** The original §7 had a fuller table of measured constructions (per element type, with the
exported result of each). It was lost and is not reconstructed here; only the rows above were
re-measured or recorded elsewhere.

## §8 Brand pack block

- The block between `BRAND PACK · BEGIN` and `BRAND PACK · END` is `tokens.css` of one pack
  (`skills/brand/brands/<name>/`), pasted byte for byte. Exactly one pair of markers.
- It sets only custom properties, `color-scheme` and `@font-face` (by convention in `:root`
  rules and `@media` wrappers of them; any other property or at-rule is refused). Structural variables (`--design-w/h`, `--print-zoom`, `--bar`, `--e`,
  `--t-*`, `--k`, `--r-accent-*`) live outside it; a pack that sets them is refused.
- A property declared inside the block and again outside it (in the stylesheet or an inline
  `style`) is refused: the later declaration silently wins and the pack value becomes a no-op.
- The mapping block after END turns `--deck-*` names into component names (`--paper`, `--ink`,
  `--brand`, `--k1..6`). It holds only `var()`s; no literal colour, no `color-mix()`.
- Text on an accent fill uses `--on-brand` (`--deck-color-text-on-accent`), never the accent ink.

## Gate behaviour

- `check`, `verify`, `pdf` and `pptx` run the same gate. The export context pins
  `colorScheme: 'light'` and `reducedMotion: 'reduce'`, injects `transition:none; animation:none`,
  and refuses on any page error, console error or failed request.
- Presence checks match elements (`[data-placeholder]`, `section.slide`), not strings.
- `small-text` floor: 24px at 1920×1080 (the brand's note size: witness notes, title block, table
  heads). Body copy is 28px. 1px is 0.5pt in the PPTX.
- `clipped`: a box with visible overflow may overflow by the half-leading of the type in it,
  half of (the font's ascent + descent − line-height), read from the font in use (Onest at
  line-height .9 sticks out about .17em); sideways .15em. A spilled line or a cut box is refused.
- `overlap` skips `[data-overlap-ok]` subtrees. Notes and chrome are not checked.
- The gate does not replace looking. Open every `export/verify/slide-NN.png`.
