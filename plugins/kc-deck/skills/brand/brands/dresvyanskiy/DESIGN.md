---
version: 1
name: Dresvyanskiy design
description: >-
  Slides for technical talks on a fixed 1920x1080 stage. A white sheet hung from fixed rules, one
  off-centre spine with a margin of mono evidence notes, bold two-line claims whose second line is
  ultramarine, and a mono face for everything measured.
colors:
  canvas: "#FFFFFF"
  plate: "#F3F5F8"
  brand-tint: "#E9ECFD"
  ink: "#000000"
  ink-2: "#333B49"
  ink-note: "#586174"
  rule: "#D7DBE3"
  rule-strong: "#868E9C"
  brand: "#2740EA"
  brand-deep: "#1A2BB0"
  on-brand: "{colors.canvas}"
  on-brand-soft: "#D9DEFC"
  rule-on-brand: "#6F81F2"
  data-1: "{colors.brand}"
  data-2: "#D9591A"
  data-3: "#0F9E8A"
  data-4: "#A23B8F"
  data-context: "#7C8594"
typography:
  heading: {fontFamily: Onest, fontWeight: 700}
  body: {fontFamily: Onest, fontWeight: 400}
  mono: {fontFamily: JetBrains Mono, fontWeight: 400}
  cover-title: {fontSize: 136px, lineHeight: 136px, fontWeight: 700, letterSpacing: -3px}
  statement: {fontSize: 112px, lineHeight: 120px, fontWeight: 700, letterSpacing: -2px}
  claim: {fontSize: 88px, lineHeight: 96px, fontWeight: 700, letterSpacing: -2px}
  slide-title: {fontSize: 64px, lineHeight: 72px, fontWeight: 700, letterSpacing: -1px}
  big-number: {fontSize: 240px, lineHeight: 240px, fontWeight: 700, letterSpacing: -6px}
  quote: {fontSize: 56px, lineHeight: 72px, fontWeight: 400, letterSpacing: -1px}
  lead: {fontSize: 40px, lineHeight: 56px, fontWeight: 400}
  body-size: {fontSize: 28px, lineHeight: 40px, fontWeight: 400}
  code: {fontFamily: JetBrains Mono, fontSize: 28px, lineHeight: 40px, fontWeight: 400}
  note: {fontFamily: JetBrains Mono, fontSize: 24px, lineHeight: 32px, fontWeight: 400}
rounded:
  none: 0px
  sm: 2px
  md: 4px
spacing:
  unit: 8px
  margin: 88px
  gutter: 32px
  column: 116px
  rule: 2px
  marker: 8px
---

# Dresvyanskiy design

Derived from analyses of three public design systems on getdesign.md; the accent, both
typefaces, the headline treatment and the rule structure are this system's own.

## Idea

A slide is a drawing sheet whose job is to put a claim beside the measurement behind it. Rules
stand at the same heights on every slide, so the skeleton holds still while the content changes.
One vertical line, the spine, runs at the left third. Claims and evidence sit right of it; left
of it a narrow margin answers the sceptic: where the number came from, how many runs, which date,
which commit.

The headline is the loudest thing on the sheet: bold, sentence case, two lines. The first line
says what was observed, in black. The second says what follows, in ultramarine. That second line
is the only place a content slide spends the accent on words.

Everything measured is mono: sample sizes, sources, table figures, code. Nothing decorates: no
gradient, no shadow, no rounded card, no illustration. Corners are square.

## Colour

Plain sRGB hex only; a tint is its own token, never an opacity or a colour function.

| Role | Hex | Where |
| --- | --- | --- |
| canvas | #FFFFFF | every slide but the section opener; text on ultramarine |
| plate | #F3F5F8 | code plates, table header row |
| brand-tint | #E9ECFD | the one focused table cell or code line |
| ink | #000000 | headlines, body, figures; pure black so text typed later in an office tool matches |
| ink-2 | #333B49 | supporting paragraphs under a lead |
| ink-note | #586174 | witness notes, title block, axis ticks |
| rule | #D7DBE3 | station rules, spine, table grid, gridlines |
| rule-strong | #868E9C | chart axes, plate and screenshot outlines |
| brand | #2740EA | the consequence line, the focus series, the marker, the opener ground |
| on-brand-soft | #D9DEFC | notes and title block on the opener |
| rule-on-brand | #6F81F2 | rules and spine on the opener; a line, never text |
| brand-deep | #1A2BB0 | a panel on an ultramarine surface (derived, not in the source draft) |

Contrast, WCAG 2, held at 4.5:1 for every text pair at any size: ink-note on canvas 6.22, on
plate 5.69, on brand-tint 5.30; brand on canvas 6.98, on brand-tint 5.95; canvas on brand 6.98;
on-brand-soft on brand 5.25; canvas on brand-deep 10.41. Lines for the record: rule on canvas
1.39, rule-strong on canvas 3.30, rule-on-brand on brand 2.03. Never ink-note or brand as text on
the opener, never a chart colour as text.

### Chart palette

Fixed order, never cycled: slot 1 #2740EA (the focus), slot 2 #D9591A, slot 3 #0F9E8A, slot 4
#A23B8F, context #7C8594. Slots 1 to 4 pass a categorical validator on white (worst colour-blind
pair 11.1, worst normal-vision pair 26.8, every mark at least 3:1). The context grey is the
baseline or the previous version, and it only ever stands next to slot 1: beside slot 3 it is the
same colour to a deuteranope. A chart is slot 1 plus grey (the default) or slots 1 to 4 without
grey. Five or more named series is small multiples or a table. Labels and values wear text inks.

### Derived values

The source draft names no status colours and no dark scheme. Status borrows the chart slots
(success slot 3, warning slot 2, error slot 4) with ink-2 as the text partner, and always comes
with a word. The dark scheme (the D key) is a black sheet: canvas text, rule and rule-strong as
muted and subtle text, ink-2 for panels and rules, rule-on-brand as the accent text (6.10 on
black), ultramarine kept for fills and openers.

## Type

Onest for all prose, JetBrains Mono for notes, figures and code; both SIL OFL 1.1, Latin and
Cyrillic, shipped as static TTFs in `fonts/` with their licences. Stacks: `"Onest", Arial,
sans-serif` and `"JetBrains Mono", "Courier New", monospace`; both fallbacks are metric neighbours,
so a substituted file keeps its line breaks or gets shorter.

Weights 400 and 700 only. The PPTX exporter writes 600 and up as bold and the rest as regular, so
a third weight changes width on export.

| Token | px size / line | Weight | Tracking | Use, budget per line |
| --- | --- | --- | --- | --- |
| cover-title | 136 / 136 | 700 | -3px | the cover claim, about 20 characters |
| statement | 112 / 120 | 700 | -2px | statement slide, section title, about 24 |
| claim | 88 / 96 | 700 | -2px | two-line claim, about 32 |
| slide-title | 64 / 72 | 700 | -1px | one-line title of a table or code slide, about 43 |
| big-number | 240 / 240 | 700 | -6px | one measured figure |
| quote | 56 / 72 | 400 | -1px | quotation, about 49 |
| lead | 40 / 56 | 400 | 0 | one explaining paragraph |
| body | 28 / 40 | 400 or 700 | 0 | body, table text, chart labels |
| code, figure | 28 / 40 mono | 400 | 0 | code, compared numbers |
| note | 24 / 32 mono | 400 or 700 | 0 | witness notes, title block, ticks, table header (700) |

Budgets are for the 1300px content column in English; Russian runs about an eighth longer. A line
over budget is rewritten or moved one step down the scale, never shrunk. Nothing is under 24px.
Sentence case everywhere, mono included: no capitals for labels, no letterspaced labels. Tracking
tightens only on bold display sizes. Mono ligatures are off.

## Grid and stations

Twelve 116px columns, 32px gutters, 88px side margins. The margin is x 88 to 500, the spine
x 515 to 517, the content x 532 to 1832, body paragraphs stop at 1536.

| Station | y | What hangs from it |
| --- | --- | --- |
| head rule | 96 | the headline, from y 128 |
| evidence rule, claim slide | 344 | chart, table or body, y 376 to 952 |
| evidence rule, title slide | 232 | table or code, y 264 to 952 |
| foot rule | 984 | the title block, y 1016 to 1048 |

A slide may leave a station out; it never moves one. Text starts 32px under its rule and ends at
least 24px above the next. Content is left-aligned on 532, margin notes right-aligned on 500, so
both hug the spine. Nothing is centred; unused sheet stays empty. Above the head rule only the
running section name, in the margin. The wide variant (a table or screenshot that needs all twelve
columns, at most one slide in five) drops the spine and moves the witness notes into one row above
the foot rule.

## Devices

Each is a real element with a solid fill or a full four-sided border, so it exports as an
editable shape.

- **Rules and spine**: 2px divs in rule colour; the rules full width at their station, the spine
  from the head rule to the bottom edge. Two pixels stay visible when the stage is scaled down and
  stay inside the gate's 2px overlap allowance; never thicker.
- **Witness notes**: note type, ink-note, right-aligned in the margin, top level with the block
  they testify for. One fact a line, 28 characters a line, six lines a block. A note with no fact
  in it is deleted.
- **Claim**: one heading of two block lines, the setup in ink and the consequence in brand. The
  consequence is a whole clause ending in a full stop; one per slide at most, none on a slide that
  makes no claim.
- **Title block**: slide number (`07 / 24`) right-aligned in the margin, deck title at 532, date
  right-aligned at 1832, all note type in ink-note. No logo, no author.
- **Marker**: an 8px brand bar as the first child of a flex row, 32px before the text: beside a
  quote, or beside the one list row the claim is about.
- **Plate**: plate fill, a 2px rule-strong border on all four sides, square, 32px padding. For
  code and anything that is not prose.

## Slides

- **Cover**: the talk's claim in cover-title from y 128, its last line the consequence; a lead
  sentence in ink-2 48px below; speaker, venue and date as witness notes. No title block.
- **Section opener**: the only filled slide, ultramarine. Rules and spine in rule-on-brand, the
  section title in statement type in white, the section number (`02 / 05`) in the margin and the
  title block in on-brand-soft.
- **Statement**: two to four lines of statement type, the last as consequence; the source as a
  witness note, or the word opinion when there is none.
- **Data**: a claim, the evidence rule at 344, the chart from 376 to 952. Bars are divs, square,
  from zero; axes 2px rule-strong, gridlines 2px rule; ticks in note type; series named at the
  mark. The margin block (dataset, n, date, method, unit) is mandatory. The big-number variant
  sets one figure at 240px with its unit in lead type and its comparison in body type below.
- **Table**: a real table, every cell bordered 2px rule on all four sides, collapsed. Header row on
  plate in bold note type; numbers in mono, right-aligned, unit in the header; one focus cell or
  row in brand-tint. Rows are 72px: six under a claim, eight under a title. Direction of change in
  words and a sign, never red and green.
- **Quote**: marker plus quote type from y 128, at most six lines; who, role, where and when in the
  margin. A quote without a checkable source is not shown.
- **Code**: slide-title, the evidence rule at 232, a plate holding a `<pre>` of at most 14 lines of
  73 characters. Ink for code, ink-note for comments, brand for the tokens the slide is about; one
  focused line as a block span on brand-tint. Inline code: mono on plate, 2px radius, 0 8px.
- **Images**: `<img>`, square, a full 2px rule-strong border. A screenshot of the real system beats
  any picture.
- **Notes**: what to say, the source of every number on the slide, the likely question and its
  answer.

## Do and don't

- Write headlines as observation, then consequence. Put provenance beside every number.
- Keep the rules and spine at their coordinates. Split a slide before shrinking anything.
- No accent on a single word, an icon, a bullet or a box outline; no second accent outside charts.
- No cream or warm grounds, no tinted greys in place of plate, no capitals or tracked labels.
- No gradient, shadow, colour function, pseudo-element marker, one-sided border, unequal radius,
  background image, pill or radius over 4px.
- No closing slide that only says thanks: close on the claim and where to check it.
