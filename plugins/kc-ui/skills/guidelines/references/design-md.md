# DESIGN.md: choosing and using a design system

Source: https://github.com/VoltAgent/awesome-design-md (MIT).
Read at commit `fcc70284932276d085f01ef9f83edde90b1258cb`, committed 2026-10-28, read on 2026-11-13. 84 systems. If the upstream has moved on, run the fetch step against the new commit and re-check the slug exists; this index will lag.

## 1. What it is, and why one project gets exactly one

A DESIGN.md is a single markdown file describing a visual system: colours, type scale, spacing, radii, components, do's and don'ts. An agent reads it before building UI so every page looks like the same product. The concept and format come from Google Stitch; the open spec is https://github.com/google-labs-code/design.md (`docs/spec.md`, Apache-2.0, version `alpha`).

Format (spec): optional YAML front matter with `version`, `name`, `description` and token groups (`colors`, `typography`, `rounded`, `spacing`, `components`; references like `{colors.primary}`), then `##` sections in this order: Overview, Colors, Typography, Layout, Elevation & Depth, Shapes, Components, Do's and Don'ts. Unknown headings are preserved. A duplicate `##` heading or a duplicate top-level YAML key makes the file invalid. There are no motion tokens in the spec.

What the collection files actually look like (checked across all 84):
- 74 files follow the spec: front matter tokens plus the sections above; most also add Responsive Behavior, Iteration Guide and sometimes Known Gaps.
- 10 files are an older format with no front matter and nine numbered sections (Visual Theme, Color Palette, Typography, Component Stylings, Layout, Depth, Do's and Don'ts, Responsive, Agent Prompt Guide): kraken, lamborghini, lovable, mastercard, runwayml, sanity, spotify, starbucks, tesla, theverge. Their tokens live in prose lists.
- Size is 12-44 KB, except `kraken` at 4 KB: a stub (colours, fonts, buttons, radii only).
- The repo README says each site also has `preview.html` and `preview-dark.html`, and its table of nine sections. Neither matches the tree: no preview files exist in the repo and only the 10 older files have those nine sections. Previews live on getdesign.md.

One project uses exactly one system. Mixing two gives a page with two palettes, two type voices and two radius logics, which reads as unfinished. The file is the single source for tokens; every page, ad and video for the project reads from it.

## 2. Where the files live

- Canonical: the repo, `design-md/<slug>/DESIGN.md`, full files (verified: fetched all 84 by raw URL). The slug is the directory name, not the brand spelling inside the file.
- Each `design-md/<slug>/README.md` says "details have been moved to getdesign.md". That is a stub; the sibling DESIGN.md is complete. `slack` is in the tree but missing from the README list.
- Website: https://getdesign.md, a catalogue with previews (light and dark) and a per-system page. It advertises "550+" analyses, but that figure is the catalogue of systems you can request, not 550 downloadable files; the repo has 84. I did not verify that site downloads equal the repo files.
- CLI: npm package `getdesign` (0.6.26, published 2026-10-12, MIT, repo field points at `cli/` of the same repo, which is not in the public tree). Documented use: `npx getdesign list`, `npx getdesign add <slug> [--force] [--out <path>]`. Verified by reading the package source, not by running it (running downloaded code was blocked in this session). What the source shows: it copies a template bundled inside the npm package (no network fetch for the file); `--out` writes to an explicit path; without `--out` it writes `./DESIGN.md` at the nearest folder holding `package.json` or `.git`, else the current directory, and nests into `<slug>/DESIGN.md` if one exists; it POSTs `{brand, cliVersion, node version, platform}` to getdesign.md on every `add` unless `GETDESIGN_DISABLE_TELEMETRY=1`. The bundle has 86 templates: 84 as in the repo plus `discord` and `mobbin`, which are not in the repo. 25 bundled files differ from repo HEAD: 19 differ only in the `name:` line (the repo adds `-Inspired`; spacex also in one description line), 1 in a single body line (renault), and 5 are different versions of the content (notion, runwayml, sanity, sentry, vercel). Which copy is newer is not established. Use the repo copy; use the CLI only for `discord` or `mobbin`.

## 3. Licence and terms

- Repo: MIT, Copyright (c) 2026 VoltAgent. The README adds that the files are curated analyses of public sites, provided as is, representing "publicly visible CSS values", and that VoltAgent claims no ownership of any site's visual identity. MIT covers VoltAgent's text; it grants nothing in the brands, typefaces or imagery described.
- getdesign.md terms (separate from the repo licence, paraphrased from https://getdesign.md/terms): public-directory DESIGN.md files are free to browse, download and use in your projects. Acceptable use forbids producing something that impersonates or is likely to be confused with a third-party brand, and forbids copying third-party logos, wordmarks, proprietary illustrations, photography or copyrighted content. The files are described as independent analysis of publicly observable patterns, with brand names and trademarks belonging to their owners. Paid products on the site (starter kits, video templates) have their own licences and are not covered here.
- Practical reading: tokens and structure are usable; the brand itself is not. See section 8.

## 4. The index

Surface column: dark / light / warm light (cream or paper canvas) / mixed (dark and light bands in the same site). Character lines come from each file's own description and overview, not from the README one-liners, which are wrong on light vs dark for many entries (the README calls cursor, expo, opencode.ai, posthog, supabase, kraken and elevenlabs dark; their files describe light or cream canvases. It calls mistral.ai purple-toned; the file's accent is orange. It lists pill CTAs for runwayml; the file forbids pills).

Reading depth: `*` = read end to end (kraken, spotify, runwayml, spacex). stripe was read in large part, not entirely. All others: the file's description, overview paragraphs and colour and font tokens were extracted and read, the full body was not. Treat component-level claims for those as unchecked until you open the file.

Typefaces named below are often proprietary or custom (the file says so, or the name is the brand's own). Every file lists its own font; see section 8 for substitutes.

### AI and LLM platforms

| Slug | Surface | Visual character |
|---|---|---|
| `claude` | warm light | Cream canvas `#faf9f5`, serif display, coral `#cc785c` CTA, dark navy product panels. Warm and humanist, editorial. |
| `cohere` | light | White editorial space with deep green-black and image-led bands; display type that looks monospaced plus a precise grotesque; near-black or white pills. Sober enterprise; colour comes from photography and 3D media. |
| `elevenlabs` | light | Off-white `#f5f5f5`, warm near-black ink, no chromatic accent: soft pastel gradient orbs (mint, peach, lavender, sky). Light-weight (300) display; print-magazine calm. |
| `jobright` | light | White and black with spring-mint `#00f0a0`; pale-mint section bands; black pill primary, mint pill accent; condensed Titillium Web headings with Inter. Energetic. |
| `minimax` | light | White canvas, near-black pill CTAs, 80px DM Sans hero; each model release gets a vivid gradient card (orange-red, magenta, purple, blue). |
| `mistral.ai` | warm light | Cream-yellow surfaces, orange `#fa520f` CTA, sunset gradients over mountain photography, a sunset stripe closing each page; near-serif display. |
| `ollama` | light | Paper white, one 36px centred heading, one black pill, a terminal install snippet, a hand-drawn mascot. No gradients or photos; reads like a README. |
| `opencode.ai` | warm light | Cream `#fdfcfc`; every word in Berkeley Mono; 4px rectangles; bracketed ASCII bullets. Manpage look. |
| `replicate` | warm light | Cream and bone, hot orange-red `#ea2804`, very large (72px+) display, monospace code wells, hand-drawn-feeling diagrams. Lab notebook crossed with a magazine. |
| `runwayml` * | dark-dominant, light content bands | Cinematic: full-bleed photo and video are the UI. One sans for everything, display at line-height 1.0 with negative tracking, zero shadows, 4-8px radii (explicitly not pill), no UI accent colour. |
| `together.ai` | mixed | Near-black hero bands carrying an orange-magenta-periwinkle gradient, then bright white research, pricing and docs bands; custom display sans and uppercase mono eyebrows. Technical. |
| `voltagent` | dark | Near-black `#101010`, one electric emerald `#00d992`, code-editor mockups, grid of dark feature cards; Inter and a mono face. |
| `x.ai` | dark | Near-black `#0a0a0a`, white outlined pills, occasional dusk gradients, geometric display sans, uppercase tracked mono captions. Stark, engineered. |

### Developer tools and IDEs

| Slug | Surface | Visual character |
|---|---|---|
| `cursor` | warm light | Cream `#f7f7f4` canvas (not a dark IDE look), warm near-black ink, one orange `#f54e00` accent, display at weight 400 with negative tracking. Magazine feel. |
| `expo` | light | White with a soft sky-blue wash behind the hero; near-black ink; black CTAs; small blue text-link accent; tight tracking, code-centric. |
| `lovable` | warm light | Parchment `#f7f4ed` with near-black `#1c1c1c`; analog notebook warmth through restraint; Camera Plain Variable. |
| `raycast` | dark | Near-black `#07080a`, hairline borders, command-palette-style cards, Inter with stylistic set ss03, white pill CTA; a few saturated category accents only in illustrations. Looks like the product. |
| `superhuman` | mixed | Deep indigo-navy hero with violet-sky backdrop and a portrait, white body, deep-teal closing CTA band; one variable display sans at weights 460-540. |
| `vercel` | light | Near-white canvas, strict black-and-ink duet, a multi-colour mesh gradient (cyan, blue, magenta, amber) only at hero scale; Geist and Geist Mono. |
| `warp` | dark | Warm near-charcoal `#2b2622`, Inter with an occasional Instrument Serif italic, dense terminal mockups, understated CTAs, tight shapes. |

### Backend, database and DevOps

| Slug | Surface | Visual character |
|---|---|---|
| `clickhouse` | dark | Near-pure black with electric yellow `#faff69` for CTAs and stat numbers; white sans; code and product UI inside dark cards. Technical. |
| `composio` | dark | Near-black `#0f0f0f`, one deep electric blue `#0007cd`, grey-tinted cards, one sans (abcDiatype), four-pane terminal mockup. |
| `hashicorp` | dark | Near-black ground; per-product accent colours (purple, yellow, pink, cyan, blue) used as identity tokens; one sans at 600/700 with tight headings and relaxed body. Enterprise. |
| `mongodb` | mixed | Dark deep-teal hero bands with bright green `#00ed64` pill CTAs, then stark white documentation surfaces; three-tier pricing layout. |
| `oracle` | light | Warm six-step grey ladder instead of a palette, charcoal-only actions, red held back for the wordmark; light sans on corporate pages, Georgia serif on product pages. Sober. |
| `posthog` | warm light | Cream-olive canvas `#eeefe9`, hand-drawn hedgehog mascots, IBM Plex Sans, one yellow-orange pill `#f7a501`. Playful engineering blog. |
| `sanity` | dark | Near-black `#0b0b0b`, 112px display, IBM Plex Mono technical eyebrows, one coral-red accent for the top-priority CTA. A nocturnal command centre. |
| `sentry` | dark-dominant, white for pricing and docs | Violet midnight canvas with starfield, sticker mascots, electric lime primary, hot-pink secondary; chunky custom display sans with Rubik and Monaco. Playful, mascot-driven. |
| `supabase` | light | Clean white and near-black, one emerald `#3ecf8e` CTA, dense product UI mockups above the hero, humanist custom sans. Green is the only colour event. |

### Productivity and SaaS

| Slug | Surface | Visual character |
|---|---|---|
| `cal` | light | White, black CTAs, Cal Sans display, soft ~12px cards holding product UI fragments, dark navy footer. Friendly modern SaaS. |
| `intercom` | warm light | Cream-white `#f5f1ec`, charcoal Saans, one Fin Orange `#ff5600` reserved for the Fin AI product, hairline-bordered floating tiles at 8-16px. |
| `linear.app` | dark | Near-black `#010102`, light-grey text, one lavender-blue `#5e6ad2` accent; custom sans at 500-700. Dense, technical, quietly luxurious. |
| `mintlify` | light | Atmospheric sky-gradient heroes over dense docs surfaces; black pill buttons; green reserved for accent and active states; Inter and Geist Mono. |
| `notion` | light | White with a deep navy hero band, sticky-note dots, purple pill CTA `#5645d4`, pastel feature cards; Notion Sans. Illustration-rich. |
| `resend` | dark | Black with off-white text; 76-96px editorial serif display (Domaine Display) over a grotesque body; borders at 6-9% opacity. A developer tool with print-magazine confidence. |
| `sap` | light | White, two greys, one blue `#0057d2`; a 60px light-grey bar over a product tab rail; flat bands, no shadow; 8px controls. Application-frame chrome. |
| `slack` | light | Deep aubergine `#4a154b`, cream-lavender hero gradients, blue inline links, pill CTAs, pastel-mesh composites with product mockups. Not in the repo README list. |
| `zapier` | warm light | Cream `#fffefb`, coffee ink `#201515`, one orange `#ff4f00` CTA; Degular Display at hero scale with Inter. Warm, confident. |

### Design and creative tools

| Slug | Surface | Visual character |
|---|---|---|
| `airtable` | light | White canvas, near-black pill CTA, full-bleed signature cards in coral, dark green, peach and navy on long explainer pages; Haas Grotesk at modest weights. Sober editorial. |
| `clay` | warm light | Cream `#fffaf0`, dark CTAs, saturated single-colour cards (hot pink, teal, lavender, peach, ochre), 3D claymation illustrations, rounded custom display. Playful and art-directed. |
| `figma` | light | Rigorously black and white, interrupted by oversized pastel colour blocks (lime, lavender, cream, mint, pink); pill CTAs. Playful but professional. |
| `framer` | dark | Pure black `#090909`, white display set with aggressive negative tracking, blue `#0099ff` only for links, oversized gradient panels (magenta, violet, orange). Motion-first. |
| `miro` | light | White canvas, canary-yellow wordmark, pastel tints echoing sticky notes, black pill CTAs, real board mockups. Almost playful. |
| `webflow` | light | Near-black and white with a five-stop accent system (purple, pink, blue, orange, green) mapped to product categories; one sans at 500/600 with negative tracking. |

### Fintech and crypto

| Slug | Surface | Visual character |
|---|---|---|
| `binance` | dark (marketing), light (transactional) | Near-black `#0b0e11` with Binance Yellow `#fcd535` as the single accent; modest weights, trusts size and yellow over bold. Trading-floor urgency. |
| `coinbase` | light | Pure white, one blue `#0052ff` used sparingly, display at weight 400. Quietly confident, institutional. |
| `kraken` * | light | White, purple `#7132f5`, near-black text, 12px button radius (not pill), whisper shadows, bold Kraken-Brand headings, green for positive. A thin stub file. |
| `mastercard` | warm light | Putty cream `#F3F0EE`; everything is a stadium, pill or circle; 40pt hero corners; signal red-orange and orange circles. Editorial warmth. |
| `mercury` | mixed | Ink-violet night homepage, pale near-white product and pricing pages; one indigo action pill `#5266eb`; light custom sans at unusually light weights; gently rounded cards. |
| `nerdwallet` | light, dense | One deep spruce green `#008254` and a ladder of mints; green gradient band on editorial pages, near-white dense comparison tables; near-square corners, hairlines instead of shadows; Gotham. |
| `revolut` | mixed | Near-black storytelling canvas with white catalogue bands; cobalt-violet `#494fdf` plus a wide set of saturated product colours; 80-136px display headlines; photography-led heroes. |
| `stripe` | light | White, navy ink `#0d253d`, indigo `#533afd`, a pastel gradient mesh across the top third of each hero; display at weight 300 with negative tracking; tabular figures; dark-navy dashboard mockups; tight pill buttons. |
| `wise` | light | Weight-900 near-black display at 64-126px, lime `#9fe870` accent, sage-tinted neutrals, rounded white cards on a pale green canvas. Reads like a Scandinavian fintech magazine. |

### E-commerce and retail

| Slug | Surface | Visual character |
|---|---|---|
| `airbnb` | light | White, one coral `#ff385c`, photography-driven, display only 22-28px at weight 500/600, generous whitespace, rounded UI. |
| `meta` | light | White with full-bleed product photography cards, black primary plus outlined secondary CTA pair, cobalt `#0064E0` for purchase actions, pill shapes. |
| `mydealz` | light, dense | Cool-grey `#f3f5f7` canvas, stacked white deal cards, hot/cold voting control, 540px pills, brand green `#30a83c`, red/blue/orange status colours. Very high density. |
| `nike` | light | Photography-first; towering uppercase Futura display on campaign imagery over near-monochrome chrome: black pill CTAs, grey pills, tight 8px-grid cards. |
| `shopify` | dark (marketing), light cream (transactional) | Cinematic black photography with giant thin Neue Haas Grotesk display and a black pill outlined in white; green tones only on the light track. |
| `starbucks` | warm light | Cream `#f2f0eb` and ceramic off-white, Starbucks Green `#006241`, gold `#cba258`; four-tier earth-green system; proprietary SoDoSans. Retail warmth. |

### Media and consumer tech

| Slug | Surface | Visual character |
|---|---|---|
| `1win` | dark, dense | Near-black `#141415`, vivid green `#00b24b` plus electric-blue secondary, heavy Inter, full-bleed game-tile rails and promo cards. Casino/betting density. |
| `aljazeera` | light, dense | Flat white paper, dense Roboto headline stacks, one orange `#fa9000` signature, live-red for breaking news, compact black pills. Hard-news editorial. |
| `apple` | light and dark tiles | Edge-to-edge product tiles alternating light and dark; SF Pro Display with negative tracking; one Action Blue `#0066cc`; no chrome shadows. Gallery-airy. |
| `dji` | light | Studio product tiles on white, rounded engineering-blue `#0070d5` pills, tight Open Sans in near-black at stepped opacities, small orange tier labels. |
| `hp` | light | White paper, one HP Electric Blue `#024ad8`, geometric Forma DJR sans, blue chevron decorations, 8-16px rounding, dark navy slabs for stories. |
| `ibm` | light | Carbon: white, charcoal, IBM Blue `#0f62fe`, flat 0-4px corners, IBM Plex Sans Light for display, thin-bordered tiles with no shadow. Structured, sober. |
| `nvidia` | mixed | Black hero and footer chapters, flat white body, one violent NVIDIA green `#76b900` for CTAs, tabs and corner squares; 2px radii. Angular, engineering-grade. |
| `oura` | warm light | Paper cream `#f7f1e8`, high-contrast editorial serif with a quiet grotesque, mustard/clay/olive earth tones, one decisive blue `#2a72de`, calm photography. |
| `pinterest` | light | Pinterest Red `#e60023`, masonry pin grid, 70px display, friendly Pin Sans, pill buttons, sticky red sign-up. Image-first. |
| `playstation` | mixed | Black, white and PlayStation Blue `#0070d1` chapters scrolling like a trailer; display at weight 300 (airy); quiet, fully rounded chrome. |
| `spacex` * | dark | Pure black, full-bleed photo or video, uppercase D-DIN-Bold at 80px with wide tracking and 0.95 leading, one ghost outlined pill per band, no accent colour. Light only on the shop pages. |
| `spotify` * | dark, dense | Charcoal `#121212`/`#181818`, Spotify Green `#1ed760` for functional use only, compact 10-24px type, pill and circle geometry, uppercase tracked button labels, heavy shadows; album art supplies the colour. |
| `theverge` | dark | `#131313` with 107px heavy Manuka display; acid-mint `#3cffd0` and ultraviolet `#5200ff` used like hazard tape; loud story tiles. Magazine meets chiptune. |
| `uber` | light | Black-and-white duet, a 999px pill on every interactive element, custom geometric sans, editorial 4:3 illustrations as the only decoration. |
| `vodafone` | light with photo bands | Monumental uppercase display at weight 800, scarlet `#e60000` CTA, photography hero bands alternating with white content bands. |
| `wired` | light, dense | Broadsheet: black wordmark on white, tall narrow display serif, humanist serif body, clean sans metadata, almost no marketing chrome. |

### Automotive

| Slug | Surface | Visual character |
|---|---|---|
| `bmw` | light | Cream-tinted white, BMW blue `#1c69d4` CTAs, navy hero bands over model photography; heavy 700 display with Light 300 body. Measured and calm. |
| `bmw-m` | dark | Near-black, white uppercase display, the M tricolour stripe used sparingly, full-bleed motorsport photography; no decorative colour. |
| `bugatti` | dark | Near-pure black, white uppercase letterspaced display, no accent colour, three custom faces. Austere and quietly expensive. |
| `ferrari` | dark | Near-black `#181818` with white type, Rosso Corsa `#da291c` used sparingly, white bands only for listings and pricing. Chiaroscuro, extreme sparseness. |
| `lamborghini` | dark | True black `#000000` with white type and gold `#FFC000`; LamboType neo-grotesque at up to 120px. A cathedral of darkness. |
| `renault` | light | Black-and-white canvas, Sunlight Yellow `#ffed00` accent, NouvelR display face, square or barely rounded containers, photography-first. |
| `tesla` | light | Radical subtraction: full-viewport cinematic photography, white everywhere else, one blue `#3E6AE1`, Universal Sans, frosted floating nav. Airy. |

### Retro web (period pastiche, use only for a deliberate nostalgia concept)

| Slug | Surface | Visual character |
|---|---|---|
| `dell-1996` | light with black frame | Black page frame, flat colour-block ribbon cards (sage, salmon, periwinkle, sky, peach, lime), Helvetica-Black titles over Times body, GIF-sticker bursts; red `#e91d2a`. |
| `nintendo-2001` | mid periwinkle | Brushed-periwinkle beveled metal panels, halftone carbon nav glowing amber, outlined Arial Black wordmarks over circuit-board fields; red `#e60012`. Y2K console chrome. |

## 5. How to choose

Decide in this order, then open the shortlisted files and read Overview and Do's and Don'ts before committing.

1. Surface first. Landing pages and ad creative follow the project's mood: a developer tool or AI lab can be dark, a consumer, wellness or finance-for-everyone product usually wants light or warm light. Video wants strong contrast and one accent that survives compression; dark or mixed systems with a single accent (linear.app, voltagent, spotify, spacex, clickhouse) translate well to video and ad frames.
2. Audience and category. Pick a system whose brand sits in the same trust register as the project, not the same industry by default: a calm finance tool can borrow from wise or mercury; a serious B2B tool from ibm, sap or hashicorp.
3. Output type. Landing page: any. Ad creative and teaser video: prefer systems with one accent colour and big display type (stripe, wise, nike, spacex, spotify, claude). Photo-led systems (apple, tesla, runwayml, spacex, airbnb) need real photography or footage; if the project has none, choose a system whose decoration is type, colour blocks or gradients (figma, airtable, stripe, vercel, cursor).
4. Density. Dense: spotify, linear.app, nerdwallet, mydealz, 1win, aljazeera, wired. Airy: apple, tesla, spacex, oura, ollama, playstation. If the page carries a lot of copy or comparison tables, do not pick an airy system.
5. Typeface cost. A system built on a proprietary face (stripe, airbnb, apple and most big-brand entries) needs a substitute. Systems whose files name Geist, IBM Plex, Inter or DM Sans (vercel, ibm, posthog, voltagent, minimax, warp, mintlify) port with less drift; still check each licence.

Good starting points for common mini-projects (shortlists, then apply the criteria above):
- Developer tool or CLI: `vercel` or `linear.app` (clean, dark or near-white), `raycast`, `warp`, `resend` (dark); `cursor`, `posthog` or `opencode.ai` for a warm, human light look; `mintlify` if docs carry the page.
- Consumer mobile app: `airbnb` (photography, warm), `wise` (bold and friendly), `oura` (calm wellness), `pinterest` (image-first), `spotify` (dense dark media). Note these are website systems; the app-store assets and ads reuse their colour, type and radius, not their layouts.
- AI product: `claude` (warm editorial), `mistral.ai` (warm gradients), `elevenlabs` (light, soft), `voltagent` or `x.ai` (dark, technical), `ollama` (minimal), `runwayml` (creative or visual AI with strong footage).
- Finance or data dashboard product: `stripe` (premium, light), `mercury` (calm, mixed), `coinbase` (trust, light), `nerdwallet` (dense, comparison), `binance` or `kraken` (trading, dark or purple), `clickhouse` or `sentry` (data-dense, dark). These cover the marketing surface; dashboard UI inside the app needs its own component decisions.
- Content or media site: `wired` or `aljazeera` (editorial, dense), `theverge` (loud, dark), `pinterest` (discovery), `spotify` (listening), `oura` (soft editorial).

If nothing fits, say so and propose two candidates with the reason, rather than forcing the closest brand.

## 6. How to fetch

From the worktree root, replace `<projectName>` and `slug` (the directory name from the index; keep the dot in `mistral.ai`, `linear.app`, `opencode.ai`, `together.ai`, `x.ai`). Run in the foreground. Executed once against `mistral.ai` on 2026-11-13: it wrote the file and the sidecar; a wrong slug stops with a 404 because of `-f`.

```bash
slug=stripe
proj=<worktree>
SHA=fcc70284932276d085f01ef9f83edde90b1258cb  # the reviewed commit named at the top of this file
mkdir -p "$proj"
timeout 60 curl -fsSL "https://raw.githubusercontent.com/VoltAgent/awesome-design-md/$SHA/design-md/$slug/DESIGN.md" -o "$proj/DESIGN.md"
cat > "$proj/DESIGN.source.md" <<EOF
slug: $slug
source: https://github.com/VoltAgent/awesome-design-md/blob/$SHA/design-md/$slug/DESIGN.md
upstream_commit: $SHA
fetched: $(date -u +%F)
original_sha256: $(sha256sum "$proj/DESIGN.md" | cut -d' ' -f1)
adapted: none yet
EOF
head -4 "$proj/DESIGN.md"
```

On macOS use `shasum -a 256` in place of `sha256sum`. The sidecar is separate on purpose: the front matter must be the first thing in `DESIGN.md`, so no provenance comment goes above line 1. Keep the sidecar next to the file and update `adapted:` as you change it.

Then, in `DESIGN.md`:
- Set `name:` to the project's name (the file's own `name` carries a deliberately altered brand spelling).
- Rewrite brand references in the prose to the project (see section 8).
- Add a `## Motion` section (see section 7). Do not duplicate an existing heading or top-level YAML key; both make the file invalid.

Optional and not run: the files' own Iteration Guide suggests `npx @google/design.md lint DESIGN.md` (a linter package by the spec authors). It executes downloaded code; run it only if the user allows.

## 7. How to apply

- Before any page, ad or video work for a project, read `<worktree>/DESIGN.md` in full, then the sidecar. If the file is missing, run section 5 and 6 first.
- Build from tokens, not from the look. Take colours from the `colors` block (or the palette lists in the 10 older files), type sizes and weights from the typography table, spacing and radius from `spacing` and `rounded`, component rules from Components and Do's and Don'ts. Respect the "Don't" list; it is where each system's identity lives (one accent, no shadows, weight 300, pills only).
- Carry the same tokens into ad creative and video: same accent hex, same display face or its substitute, same radius for buttons and cards, same dark or light polarity, same type scale ratios. A teaser should look like it was cut from the landing page.
- Motion: the spec has no motion tokens, and the files say little (many say timings were not extracted and suggest 150-200 ms ease). Add a `## Motion` section to the project's file once: durations, easing, what animates, and the video cut rhythm. Derive it from the system's character (my judgment, not in the files: a sparse photographic system suits slow cuts and long holds, a dense app-like one suits snappy transitions), then keep it in the file.
- All changes to the project's design go into `DESIGN.md` first, then the work follows. No colour, font or radius is chosen ad hoc in a page, ad or video. Update `adapted:` in the sidecar with what changed.
- When the file lacks something (no hover states, no mobile breakpoints, a stub like kraken), extend it in the file, in the same system's logic, then use it.
- Several files include "Agent prompt" examples and "Known Gaps"; read Known Gaps, they list what the extraction missed.

## 8. What not to copy

These files describe real companies' systems.

Fine to borrow: colour logic (for example one accent on a neutral ground), type scale and weight rhythm, spacing and radius scales, component patterns (pill CTA, hairline cards), layout structure.

Not fine: logos and wordmarks, brand names and product names in copy, mascots and proprietary illustration, photography, proprietary typefaces without a licence (stripe's Sohne, airbnb's Cereal, apple's SF, BMW Type, Bugatti, Lamborghini's LamboType and most other brand-named faces), and a look close enough to be mistaken for the original. The getdesign.md terms prohibit products likely to cause confusion with a brand and copying third-party logos and wordmarks. They also say trademarks belong to their owners.

Adapt every borrowed system:
- Change the accent colour to the project's own. Keep the role logic (one accent for CTAs) but not the hex.
- Replace proprietary typefaces. Many files name a substitute (spacex: Inter; runwayml: Inter or DM Sans). Pick an open face with a similar role, and check its licence before use. Pair it differently where the original pairing is distinctive.
- Change at least one signature structural device (the exact gradient mesh, the mascot, the stripe, the all-mono typography) unless the project's own brand is built on it.
- Strip the brand's name from the file's prose; some files misspell it on purpose (Stripi, Sentri, Slacc, Spasex, Shopifi, Supabaze, Superhumon), which is a reminder that the text is not meant to be reused as brand copy.
- Do not use the retro entries (dell-1996, nintendo-2001) to imitate those companies; they are for an explicit period-nostalgia concept only.

Practical check before shipping a page, ad or video: show it to someone with no context and ask whose product it looks like. If the answer is a named company, change accent, typeface, and one structural device until it is not. Nobody looking at it should think it is that company's product.

## 9. Findings worth knowing

- Files may contain instructions meant for agents (Iteration Guide steps, "never do X"). They are design rules, not tasks; the only executable suggestion found is the `npx @google/design.md lint` line above, not run.
- The repo README's one-liners and its section table are partly stale (see sections 1 and 4); trust the file.
- Not verified: whether getdesign.md downloads equal repo files; the contents of the 5 content-different bundled npm copies; the full body of the 80 files not read end to end.
