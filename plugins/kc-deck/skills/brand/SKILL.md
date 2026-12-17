---
name: brand
description: "How a deck's brand pack is structured, checked and swapped: brands/<name>/DESIGN.md as the single source, tokens.css as its deck form pasted into the starter's BRAND PACK block, font files as siblings, and brand-lint for hex drift and WCAG contrast. Use when a deck needs a different look, a pack is added or changed, or a colour or font question comes up while building a deck."
---

# Brand pack

A deck's whole look comes from one pack. The starter's engine, archetypes and mapping never change
per brand; the pack does.

```
brands/<name>/
  DESIGN.md      the single source: palette, type, radius, do's and don'ts (DESIGN.md spec)
  tokens.css     the same values as --deck-* custom properties, the deck's form of DESIGN.md
  fonts/         static TTF per face and weight, with their licence (OFL or equivalent)
```

The only pack today is `brands/dresvyanskiy/`, the owner's own: white canvas, black ink, one
ultramarine accent (`#2740EA`), Onest 400/700 for headings and body, JetBrains Mono 400/700 for
witness notes, figures and code, both with Cyrillic. Its `DESIGN.md` also describes the layout
devices (stations, spine, witness notes, two-tone claim); those are geometry, so they live in the
starter, not in `tokens.css`.

## DESIGN.md is the source, tokens.css is hand-kept

`tokens.css` is written by hand from DESIGN.md, not generated. A pack is about 20 colours and two
faces, the mapping from a design system's roles to the deck's `--deck-*` names needs judgment
(which grey carries muted text, what goes on the accent), and a generator would be more code than
the file it writes. Drift is caught instead: `scripts/brand-lint.mjs` fails when the two files
name different hex values.

## What tokens.css may contain (contract §8)

- Only custom properties, `color-scheme` and `@font-face`, in `:root` rules: the light `:root`,
  a dark block under `@media (prefers-color-scheme:dark)` and the same values under
  `:root[data-theme="dark"]` (the D key).
- Every name the starter's mapping block reads: surfaces (`bg`, `bg-subtle`, `bg-muted`,
  `bg-panel`, `bg-focus`, `bg-inverse`, `bg-inverse-muted`, `scrim`), text (`text`, `text-muted`,
  `text-subtle`, `text-inverse`, `-inverse-muted`, `-inverse-subtle`), lines, the accent with
  `accent-ink`, `accent-on-dark` and `text-on-accent`, `tone-1..6` with their `-ink`, status
  colours with their `-ink`, `radius`, `radius-sm`, `font-heading`, `font-body`, `font-mono`.
  Copy the list from `brands/dresvyanskiy/tokens.css`; a missing name is a broken colour, not a
  fallback.
- Hex values only. No `color-mix()`, `oklch()` or gradients: they do not survive the PPTX (§7).
- No geometry (`--design-w`, `--bar`, `--t-*`...). The gate refuses it.
- Fonts by family name, `src:url("fonts/<file>.ttf") format("truetype")` relative to the deck
  folder (a `local()` before it is fine). The PPTX export embeds every face, so each is a static
  TTF (no `fvar`), its OS/2 `fsType` allows embedding, and the CSS family is the file's own family
  name; one rule per weight, at most regular, bold, italic, bold italic per family. WOFF2 only
  is refused by `pptx`. Never base64. One family per role.

## Swapping a pack

1. Create `brands/<name>/DESIGN.md` (from a design system the owner chose, for example one of
   getdesign.md's) and write `tokens.css` from it with every name above.
2. Run the lint, then paste: replace everything between `BRAND PACK · BEGIN` and
   `BRAND PACK · END` in the deck with `tokens.css`, byte for byte.
3. Copy `fonts/` into the deck folder: the PPTX export embeds the faces from there.
4. Run the deck gate (`kc-deck:presentation`) and look at every slide: a new pack changes text
   widths, so slides that passed may now overflow.

Never edit token values inside a deck, and never redeclare a `--deck-*` name outside the block:
the later declaration wins silently and the gate refuses it as `pack-shadowed`.

## Lint

```bash
node "${CLAUDE_SKILL_DIR}/scripts/brand-lint.mjs" "${CLAUDE_SKILL_DIR}/brands/<name>" <deck>/deck.html
```

Fails (exit 1) when DESIGN.md and tokens.css name different hex values, when any text and surface
pair the starter uses is below 4.5:1 in light or dark, when the two dark blocks differ, or when a
deck's BRAND PACK block is not tokens.css byte for byte. No dependencies.
