---
name: presentation
description: "Build, fix or export an HTML presentation: one self-contained deck folder built from assets/starter.html on one brand pack, a fixed 1920x1080 stage, a contract gate that refuses (never warns) before every export, and PDF (A4 handout) plus editable PPTX export. Use when the user wants slides, a deck or a talk, wants a deck restyled, fixed or exported, or brings a .pptx to convert."
---

# Presentation

A deck is a folder, not a file:

```
<deck>/
  deck.html      assets/starter.html, filled in
  fonts/         the brand pack's faces, when the machine does not have them installed
  photos/        every picture, as a sibling file (never base64)
  export/        verify/slide-NN.png, <name>.pdf, <name>.pptx (written by the exporter)
```

Copy the folder anywhere and it opens offline. `references/deck-contract.md` is the contract; the
gate enforces every rule in it and refuses on any one.

## 1. Format first

Before any slide, settle the output, because it decides what you may build:

| Asked for | Means |
| --- | --- |
| Live HTML, presented from the browser | everything in the contract; §7 matters only if a PPTX may follow |
| PDF handout | A4 landscape, one slide per page, notes printed under each slide |
| Editable PPTX | every §7 refusal applies; the faces go in embedded, so they must be static TTFs (§5) |

If the brief does not say, derive it (a card that names a meeting room means live HTML; "send it
round" means PDF; "they will edit it" means PPTX) and write the reading down. Ask only when a
wrong guess means rebuilding slides. Also settle: the audience, the one thing they should know or
decide by the last slide, and the time slot (about one slide per minute).

If the owner or the card asks for a storyline first, load `kc-deck:storyline` and build from it.
Otherwise do not impose one.

## 2. Build from the starter

1. Copy `assets/starter.html` to `<deck>/deck.html`. Never start from an empty file and never
   rewrite the engine (the `<script>` at the end, `fit()`, `window.__deck`, print handlers).
2. The BRAND PACK block is the pack's `tokens.css`, byte for byte (`kc-deck:brand` says how
   packs work). Change the look only by swapping the pack; never edit values inside the block or
   redeclare a `--deck-*` name outside it (the gate refuses `pack-shadowed`).
3. Pick archetypes per slide from the starter's examples: `cover`, `opener` (section divider on
   the accent), `rows` (the dense workhorse), `data` (bar chart), `split` (big number against a
   column), `table`, `code`, `statement` (quote), `picture` (a framed screenshot), `close` (the
   ask). Duplicate an example section and replace its content. Delete the examples you do not
   use. Keep each slide's stations: text hangs from the rules at y 96, 344 (232 on title slides)
   and 984; witness notes (source, n, date, commit) go in the margin left of the spine; a claim
   is a setup line and a consequence line in the accent.
4. Per slide: `data-key` (a stable name; notes refer to slides by key, never by number),
   `data-title`, `data-act` (the running section name), and a `<div class="notes">` with what
   to say. Set the deck's date on `#deck` as `data-date`; the title block at the foot of every
   slide is generated from it and the `<title>`.
5. Reveals: `data-r="1"`, `"2"`… on the elements that appear per click. Keep them few.
6. Replace every element carrying `data-placeholder` (the `<title>`, the cover claim, the
   picture slide's image) and drop the attribute. The gate refuses a deck that still has one.
7. Pictures go in `photos/` and in as `<img class="shot" src="photos/…">` (framed by a 2px rule)
   or a plain `<img>`; never `background-image`, never a data URI.

Content rules: evidence before abstraction. Every claim slide carries its evidence (a number, a
source, a quote with its speaker) on the same slide, and answers "so what?" for this audience.
No superlative without a figure, no slide that says nothing.

Overflow is never fixed by shrinking text below the starter's scale, `transform:scale`,
`overflow:hidden` or `line-clamp`. Cut words, re-lay out, or split the slide.

## 3. Gate

The plugin keeps the exporter installed in `${CLAUDE_PLUGIN_DATA}/presentation` (kc-deck's
SessionStart hook: `npm ci` from the pinned lockfile with install scripts off, then
`npm run setup` for Playwright's Chromium). Run it from there, never from the skill folder: ESM
finds `node_modules` only beside the script. A failed install is logged in
`${CLAUDE_PLUGIN_DATA}/presentation.install.log`.

```bash
node "${CLAUDE_PLUGIN_DATA}/presentation/scripts/deck-export.mjs" verify <deck>/deck.html
```

- `check` runs the gate and writes nothing; kc-deck's edit hook runs it after every Write or Edit
  of a deck and hands any refusal back to you.
- `verify` runs the same gate and writes `export/verify/slide-NN.png`.
- Each issue prints as `slide N kind: element detail` (`deck` for deck-level). The kinds and their
  fixes are in `references/deck-contract.md`. Fix the cause; there is no override.
- A deck on a machine without its face installed and without `fonts/` is refused
  (`font-missing`): ship the pack's TTF files in `fonts/`. An installed face passes the gate,
  but `pptx` refuses it (`font-embed`): only a declared `@font-face` gets embedded.

Then look. Open every `export/verify/slide-NN.png` with Read, fresh, one by one, after the last
change. The gate catches geometry; it does not see a cramped box, a weak hierarchy, low contrast
on a photo or a number split from its unit.

Without the installed exporter (a browser tool only): set the viewport to 1920x1080, load the deck
with `?all`, evaluate `scripts/deck-gate.js`, then `await deckGate.contract()` and
`deckGate.run()`; `deckGate.show(i)` before each screenshot.

## 4. Export

Export only the formats from step 1, after the gate passed and you looked at every slide.

```bash
node "${CLAUDE_PLUGIN_DATA}/presentation/scripts/deck-export.mjs" pdf  <deck>/deck.html
node "${CLAUDE_PLUGIN_DATA}/presentation/scripts/deck-export.mjs" pptx <deck>/deck.html
```

- Both run the full gate first and write nothing when it refuses.
- PDF: `export/<name>.pdf`, A4 landscape, one page per slide (§6), selectable text, reveals open,
  notes under each slide. The page count must equal the slide count or nothing is written.
- PPTX: `export/<name>.pptx`, 13.333x7.5 in, native text boxes, shapes and tables (1px = 0.5pt),
  notes in the notes pane, chrome left out. Pictures stay pictures; inline SVG becomes a vector
  picture; a one-sided rule becomes a small picture of the line. Every `@font-face` is embedded;
  a face that cannot be (WOFF2-only, variable, `fsType` restricted, CSS family not the file's
  name, a heading, body or mono family without a 400 and a 700 `@font-face`) is refused as `font-embed` before anything is written, and the written file is read back
  to prove each face is in it (§5).

Inspect what you exported, not what you meant to export: render the PDF pages (or open them) and
look at each; for the PPTX count shape types per slide and make sure no text you expected to edit
became a picture:

```bash
uv run --with python-pptx==1.0.2 python -c "from pptx import Presentation; from collections import Counter; [print(i, Counter(str(s.shape_type) for s in sl.shapes)) for i, sl in enumerate(Presentation('<deck>/export/deck.pptx').slides, 1)]"
```

Hand over the file paths and sizes, and say that PowerPoint shows the embedded faces while
LibreOffice ignores them and substitutes, which may reflow.

## 5. Converting a .pptx

`uv run --with python-pptx==1.0.2 python "${CLAUDE_SKILL_DIR}/scripts/extract-pptx.py" <input.pptx> <output_dir>`
writes `extracted-slides.json` and the images to `<output_dir>/assets/`. Move the images into
`photos/`, then build from the starter (step 2), keeping the text, order and speaker notes.

## Files

| File | What |
| --- | --- |
| `assets/starter.html` | the engine, the archetypes and the brand-pack slot; every deck starts here |
| `references/deck-contract.md` | §1-§8 and every issue kind the gate reports |
| `scripts/deck-export.mjs` | `check` / `verify` / `pdf` / `pptx`; the gate runs first on every one |
| `scripts/deck-gate.js` | the gate itself, injected into the page |
| `scripts/extract-pptx.py` | text, notes and images out of a .pptx |
| `tests/run.sh` | self-test (`npm test` in the installed copy, prints PASS) |
| `tests/fonts/` | Onest Regular and Bold (OFL, `OFL.txt`), the source of the font-refusal test decks; the passing test deck embeds the brand pack's own `fonts/` |
