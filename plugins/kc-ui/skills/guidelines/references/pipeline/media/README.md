# Media Utilities Pipeline

Image generation and optimization tools for the site pipeline. Unified Node/TypeScript runtime compatible with Astro workflows.

## Features

- **Multi-provider image generation**: Gemini (Imagen), FAL.ai (FLUX), Ideogram (text-in-image), Draw Things (local)
- **Smart provider routing**: Premium quality (FAL) for hero images, Ideogram for text rendering (menus/signage/labels), bulk/prototype (Gemini/Draw Things) for content
- **Batch generation**: Generate all assets from a media plan (JSON or DESIGN.md)
- **Modern optimization**: WebP + AVIF conversion with responsive sizes (1x, 2x)

## Installation

kc-ui's SessionStart hook installs a copy of this package with `npm ci` in kc-ui's plugin data directory; the `kc-ui:guidelines` skill's table (the `pipeline/media/` row) names that copy's full path. Run every command below from that copy; never install here.

## Environment Setup

The keys live in `~/.config/kc/kc-ui/.env`, which `gen.ts`, `batch.ts` and `upscale.ts` load by default. Run the commands in the copy with `node_modules` that the `kc-ui:guidelines` skill names.

```env
GEMINI_API_KEY=your_gemini_api_key_here
FAL_KEY=your_fal_api_key_here  # Also used for Ideogram (via fal.ai)
DRAWTHINGS_URL=http://localhost:7860  # optional, defaults to this
```

## Usage

### 1. Generate Single Image

```bash
# Generate with FAL (FLUX) - premium quality for hero images
npx tsx src/gen.ts --provider fal \
  --prompt "luxury spa interior with soft lighting and modern design" \
  --out ./hero.png

# Generate with Gemini - bulk content (when API is available)
npx tsx src/gen.ts --provider gemini \
  --prompt "beauty cream jar on marble surface" \
  --out ./product.png \
  --size 800x800

# Generate with Draw Things - local generation
npx tsx src/gen.ts --provider drawthings \
  --prompt "minimalist beauty salon background" \
  --out ./background.png \
  --size 1920x1080

# Generate with Ideogram - text rendering (menus, signage)
npx tsx src/gen.ts --provider ideogram \
  --prompt "elegant restaurant menu board with 'Daily Specials' title and price list" \
  --out ./menu.png \
  --size 1024x1536
```

Options:
- `--provider, -p`: `gemini` | `fal` | `drawthings` | `ideogram` (required)
- `--prompt`: Text prompt for generation (required)
- `--out, -o`: Output file path (required)
- `--size, -s`: Image dimensions, e.g., `1024x1024` (default: 1024x1024)
- `--model, -m`: Model override (provider-specific)
- `--env`: Path to `.env` file (default: `~/.config/kc/kc-ui/.env`)

### 2. Batch Generation

Create a media plan JSON file:

```json
{
  "outputDir": "./public/generated",
  "assets": [
    {
      "id": "hero-main",
      "prompt": "luxury spa interior, soft golden lighting, modern minimalist design",
      "type": "hero",
      "size": "1920x1080",
      "provider": "fal"
    },
    {
      "id": "product-cream",
      "prompt": "luxury beauty cream jar on white marble, studio lighting",
      "type": "content",
      "size": "800x800"
    },
    {
      "id": "background-texture",
      "prompt": "soft beige fabric texture, subtle lighting",
      "type": "background",
      "size": "1600x900"
    },
    {
      "id": "menu-board",
      "prompt": "beauty salon services menu with 'Our Services' heading and price list",
      "type": "text",
      "size": "1024x1536"
    }
  ]
}
```

Or embed in `DESIGN.md`:

````markdown
## Media Assets

```json:media
{
  "outputDir": "./public/generated",
  "assets": [...]
}
```
````

Run batch generation:

```bash
# Generate all assets
npx tsx src/batch.ts --plan media-plan.json

# Dry run to preview
npx tsx src/batch.ts --plan media-plan.json --dry-run

# Override output directory
npx tsx src/batch.ts --plan DESIGN.md --out-dir ./dist/images
```

**Provider Routing Logic:**
- `type: "hero"` → FAL (premium quality)
- `type: "text"` → Ideogram (text rendering in images: menus, signage, labels)
- `type: "content" | "background" | "icon"` → Gemini (with fallback to Draw Things)
- Explicit `provider` field overrides default routing

### 3. Optimize Images

Convert PNG/JPG to modern formats (WebP, AVIF) with responsive sizes:

```bash
# Standard optimization: WebP + AVIF at 1x and 2x
npx tsx src/optimize.ts --input hero.png --out-dir ./public/generated

# WebP only, high quality
npx tsx src/optimize.ts -i product.jpg -f webp -q 90 -o ./public/images

# Custom size multipliers (1x, 1.5x, 2x)
npx tsx src/optimize.ts -i background.png -s 1,1.5,2
```

Options:
- `--input, -i`: Input image file (required)
- `--out-dir, -o`: Output directory (default: `./public/generated`)
- `--formats, -f`: Formats to generate, comma-separated (default: `webp,avif`)
- `--sizes, -s`: Size multipliers, comma-separated (default: `1,2`)
- `--quality, -q`: Quality 1-100 (default: 80)

**Output Example:**
```
public/generated/
  hero.webp       # 1x WebP
  hero@2x.webp    # 2x WebP
  hero.avif       # 1x AVIF
  hero@2x.avif    # 2x AVIF
```

### 4. Upscale Real Photographs

For photos we did **not** generate — images a site owner supplies, which often arrive
as web derivatives (a CMS may cap them around 1080 px) and are too small for a
hero slot.

```bash
# One file
npx tsx src/upscale.ts -i photo.jpg -o ./media-src/photos-2x

# A whole directory (non-recursive); already-upscaled files are skipped
npx tsx src/upscale.ts -i ./media-src/photos -o ./media-src/photos-2x
```

Options:
- `--input, -i`: image file or directory of images (required)
- `--out-dir, -o`: output directory, created if missing (required)
- `--model, -m`: `fal-ai/esrgan` (default), `fal-ai/aura-sr`, or `fal-ai/seedvr/upscale/image`
- `--purpose, -P`: `work` (default) or `portrait` — which models and `--face` are allowed, see below
- `--scale, -s`: factor, default `2`; ignored where the endpoint fixes it
- `--face`: allow a GFPGAN-style face-restoration pass on ESRGAN; only valid with `--purpose portrait`
- `--force`: re-run for outputs that already exist — **each run is billed**

**Which upscalers are allowed depends on `--purpose`.** `--purpose work` (finished-work
shots, before/after pairs) only allows non-generative upscalers: the diffusion ones
(`clarity-upscaler`, `supir`, `ccsr`, `creative-upscaler`, `flux-vision-upscaler`, and
`seedvr` for this purpose) take `prompt` / `creativity`-like conditioning and invent skin
texture, lashes and eye detail that were never photographed. On a portfolio of
real work that is not an artefact but a false claim about the result of a
treatment — `--face` is rejected outright for the same reason. `--purpose portrait`
(portraits, atmosphere) allows `fal-ai/seedvr/upscale/image` too: when the photo
owner has authorised AI processing and nothing here is a claim about a
treatment's result, a diffusion upscaler is fine, and ESRGAN's `--face` restoration
becomes an option rather than a hard-coded `false`.

Output is PNG at exactly ×2 (2160 px from a 1080 px source), left for
`optimize.ts` to crop and resize to the slot's real geometry — the checkpoint is
trained at ×2, so a fractional scale aimed straight at 2100 px would run it
outside its training.

Adding a model to `MODELS` in `src/upscale.ts` means having checked its input
schema for prompt-like fields first:
`https://fal.ai/api/openapi/queue/openapi.json?endpoint_id=<id>`

## Type Checking

```bash
npm run typecheck
```

## Provider Details

### Gemini (Imagen)

**Status**: Placeholder implementation - requires verification of actual Gemini image generation API.

As of January 2025, the `@google/generative-ai` library primarily supports text/multimodal input. Image generation may require:
- Specific model version (e.g., `gemini-2.5-flash-image` or "Nano Banana")
- Imagen-specific API endpoint
- Different SDK or REST API

**Action Required**: Verify actual API for Gemini/Imagen image generation capabilities.

### FAL.ai (FLUX)

- Model: `fal-ai/flux-pro` (default)
- Best for: Hero images, premium quality
- Streaming support with progress logs
- Returns image URL, downloaded as buffer
- `generate()` also takes `imageInputs?: string[]` (local file paths or URLs) for the
  registered edit endpoints (`fal-ai/flux-2-pro/edit`, `fal-ai/nano-banana-pro/edit`) —
  one or more reference images sent as `image_urls`, the same field used to hold a
  consistent style across several generated frames. Local paths are uploaded via
  `fal.storage.upload` first; fal's API takes URLs, not filesystem paths.
- A separate `inpaint(prompt, image, mask, opts)` covers mask-based fill
  (`fal-ai/flux-pro/v1/fill`), which needs `mask_url` alongside `image_url` and has no
  `image_size`/`aspect_ratio` field — a different shape from the edit endpoints above, so
  it is not folded into `generate()`.

### Ideogram (Text-in-Image)

- Model: `fal-ai/ideogram/v3-turbo` (default, via FAL.ai)
- Best for: Assets with text (menus, signage, price tags, text in logos)
- Flux/Gemini fail at text rendering; Ideogram specializes in legible text
- Uses existing FAL_KEY (no separate API key needed)
- Streaming support with progress logs

### Draw Things (Local)

- API: A1111-compatible HTTP endpoint
- Default: `http://localhost:7860/sdapi/v1/txt2img`
- Best for: Prototyping, bulk generation without API costs
- Graceful error handling when server is unavailable

## Integration with Site Build

```typescript
// In Astro component or site builder
import { generate as generateFAL } from '@site-pipeline/media/providers/fal';
import { optimize } from '@site-pipeline/media/optimize';

// Generate hero
const heroBuffer = await generateFAL('luxury spa interior', { size: '1920x1080' });
await writeFile('./hero.png', heroBuffer);

// Optimize for web
await optimize('./hero.png', './public/generated', ['webp', 'avif'], [1, 2], 80);
```

## Troubleshooting

### Gemini Provider Error
```
Error: Gemini image generation not yet implemented
```
→ Verify Gemini/Imagen API documentation and update `src/providers/gemini.ts` with correct implementation.

### Draw Things Connection Failed
```
Error: Cannot connect to Draw Things server at http://localhost:7860
```
→ Ensure Draw Things app is running and the API server is enabled. Update `DRAWTHINGS_URL` if using a different endpoint.

### FAL API Error
```
Error: FAL_KEY not found in environment
```
→ Set `FAL_KEY` in your `.env` file.

## Development

```bash
# Run a single CLI directly
npx tsx src/gen.ts --help
npx tsx src/batch.ts --help
npx tsx src/optimize.ts --help

# Type checking
npm run typecheck

# Install dependencies
npm install
```

## Future Enhancements

- [ ] Verify and implement Gemini/Imagen image generation API
- [ ] Add caching layer for generated images (hash-based)
- [ ] Support for image-to-image workflows
- [ ] Automatic prompt enhancement/refinement
- [ ] Cost tracking and quota management
- [ ] Integration with vector databases for prompt embeddings
- [ ] Support for additional providers (Midjourney, DALL-E, Stable Diffusion)

## License

MIT
