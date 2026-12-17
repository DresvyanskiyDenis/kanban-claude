#!/usr/bin/env node
// Super-resolution for photographs we did NOT generate: real photos supplied
// by a site owner, which often arrive as web derivatives (a CMS may cap them
// around 1080 px) and are too small for the hero slots.
//
// Why a separate entry point rather than a flag on gen.ts: an upscaler takes an
// image and no prompt, and its geometry is a *factor of the input*, not an
// output size. gen.ts's MODEL_SIZE_MODE (image_size vs aspect_ratio) has no
// third slot for that, and its response parser reads `images[0]` — while the
// upscale endpoints answer with a single `image`. Copying gen.ts would fail on
// undefined after paying for the call.
import { readFile, writeFile, mkdir, readdir, stat } from 'node:fs/promises';
import { resolve, join, parse } from 'node:path';
import { homedir } from 'node:os';
import { config } from 'dotenv';
import { fal } from './providers/fal.js';

/**
 * Registered per frame purpose, not as one flat list — the two purposes
 * forbid genuinely different things, and which one applies is the caller's
 * call (this CLI runs over arbitrary files, not site/src/data/images.ts ids).
 * Pick it with --purpose.
 *
 * `work` — finished-work shots and before/after pairs. Only non-generative
 * upscalers are registered here, and that is a deliberate restriction rather
 * than an oversight. These photographs go on the site as genuine work by the
 * practitioner. A diffusion upscaler (clarity, supir, ccsr, creative-upscaler,
 * flux-vision-upscaler, and — for this purpose — seedvr) takes
 * `prompt`/`creativity`/`resemblance`-like conditioning and invents skin
 * texture, lashes and eye detail that were never photographed — on a
 * portfolio of real work (e.g. cosmetic treatments) that is not an artefact, it is a false claim
 * about what the treatment produced. RealESRGAN and AuraSR have no text
 * conditioning at all: they synthesise high-frequency texture statistically,
 * but they do not add features that were absent and do not reshape a face.
 *
 * `portrait` — portraits and atmospheric shots (the practitioner, the studio,
 * tools laid out on a table). When the photo owner has authorised AI processing
 * of their photographs and nothing here is a claim about a treatment's result,
 * a diffusion upscaler is allowed: fal-ai/seedvr/upscale/image holds skin
 * texture better than ESRGAN's statistical fill and, unlike the models named
 * above, does not take a prompt at all — nothing to steer toward a different
 * face.
 *
 * Adding a model means having checked its input schema for prompt-like fields
 * — https://fal.ai/api/openapi/queue/openapi.json?endpoint_id=<id> — and
 * deciding which purpose(s) it belongs under.
 */
type FramePurpose = 'work' | 'portrait';

interface UpscaleModel {
  /** Frame purposes this endpoint is allowed to run against. */
  purposes: FramePurpose[];
  /**
   * Extra input fields this endpoint needs, beyond `image_url`. `face` is
   * only ever true when the caller passed --face, which main() only allows
   * together with --purpose portrait.
   */
  input: (scale: number, face: boolean) => Record<string, unknown>;
  /** Fixed factor, when the endpoint offers no choice. */
  fixedScale?: number;
}

const MODELS: Record<string, UpscaleModel> = {
  'fal-ai/esrgan': {
    purposes: ['work', 'portrait'],
    input: (scale, face) => ({
      // The x2plus checkpoint is trained at exactly ×2. Asking a fractional
      // scale (1.94 to land on 2100 px, 1.39 to land on 1500) runs the model
      // outside what it was trained on; the exact target belongs to Sharp,
      // which resizes afterwards anyway.
      model: scale === 2 ? 'RealESRGAN_x2plus' : 'RealESRGAN_x4plus',
      scale,
      // Forced false for --purpose work by main() before this ever runs:
      // `face: true` adds a GFPGAN-style face-restoration pass, reconstructing
      // facial features from a learned prior — on a portfolio of real
      // work that is exactly the invention this registry exists to avoid.
      // Allowed only for portraits, where there is no treatment result to
      // misrepresent.
      face,
      // PNG so the result does not carry a second generation of JPEG artefacts
      // into Sharp.
      output_format: 'png',
    }),
  },
  'fal-ai/aura-sr': {
    purposes: ['work', 'portrait'],
    // upscale_factor is a const in the schema: 4 or nothing.
    fixedScale: 4,
    input: () => ({ checkpoint: 'v2', upscale_factor: 4 }),
  },
  'fal-ai/seedvr/upscale/image': {
    // Portraits and atmosphere only — see the module comment above.
    purposes: ['portrait'],
    input: (scale) => ({ upscale_mode: 'factor', upscale_factor: scale }),
  },
};

const MIME_BY_EXT: Record<string, string> = {
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.png': 'image/png',
  '.webp': 'image/webp',
};

interface CliArgs {
  input: string;
  outDir: string;
  model: string;
  scale: number;
  purpose: FramePurpose;
  face: boolean;
  force: boolean;
  help?: boolean;
}

function printHelp(): void {
  console.log(`
Upscale real photographs through fal.ai.

  npx tsx src/upscale.ts -i <file-or-directory> -o <out-dir> [options]

  -i, --input     image file, or a directory of them (non-recursive)
  -o, --out-dir   where the PNGs land; created if missing
  -m, --model     ${Object.keys(MODELS).join(' | ')}   (default: fal-ai/esrgan)
  -P, --purpose   work | portrait   (default: work)
                  work     — finished-work shots, before/after pairs: only
                             non-generative upscalers; --face is rejected.
                  portrait — portraits, atmosphere: the diffusion upscaler
                             (seedvr) and --face become available.
  -s, --scale     factor, default 2. Ignored by endpoints with a fixed factor.
      --face      allow GFPGAN-style face restoration on fal-ai/esrgan.
                  Only valid together with --purpose portrait.
      --force     re-run for outputs that already exist (each run is billed)

Existing outputs are skipped by default: a re-run after a crash should not pay
for the frames that already came back.
`);
}

function parseArgs(): CliArgs {
  const argv = process.argv.slice(2);
  const parsed: Partial<CliArgs> = {};

  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    const next = argv[i + 1];

    switch (arg) {
      case '--help':
      case '-h':
        parsed.help = true;
        break;
      case '--input':
      case '-i':
        if (!next) throw new Error('--input requires a file or directory path');
        parsed.input = next;
        i++;
        break;
      case '--out-dir':
      case '-o':
        if (!next) throw new Error('--out-dir requires a directory path');
        parsed.outDir = next;
        i++;
        break;
      case '--model':
      case '-m':
        if (!next) throw new Error('--model requires an endpoint id');
        parsed.model = next;
        i++;
        break;
      case '--scale':
      case '-s':
        if (!next) throw new Error('--scale requires a number');
        parsed.scale = Number(next);
        if (!Number.isFinite(parsed.scale) || parsed.scale <= 1) {
          throw new Error(`--scale must be a number greater than 1, got "${next}"`);
        }
        i++;
        break;
      case '--purpose':
      case '-P':
        if (next !== 'work' && next !== 'portrait') {
          throw new Error('--purpose must be "work" or "portrait"');
        }
        parsed.purpose = next;
        i++;
        break;
      case '--face':
        parsed.face = true;
        break;
      case '--force':
        parsed.force = true;
        break;
      default:
        throw new Error(`Unknown argument: ${arg}`);
    }
  }

  if (!parsed.help) {
    if (!parsed.input) throw new Error('--input is required');
    if (!parsed.outDir) throw new Error('--out-dir is required');
  }

  return {
    input: parsed.input ?? '',
    outDir: parsed.outDir ?? '',
    model: parsed.model ?? 'fal-ai/esrgan',
    scale: parsed.scale ?? 2,
    purpose: parsed.purpose ?? 'work',
    face: parsed.face ?? false,
    force: parsed.force ?? false,
    help: parsed.help,
  };
}

/** Files this run should send, sorted so the log reads the same way twice. */
async function collectInputs(inputPath: string): Promise<string[]> {
  const info = await stat(inputPath);
  if (!info.isDirectory()) return [inputPath];

  const entries = await readdir(inputPath);
  const images = entries
    .filter((name) => parse(name).ext.toLowerCase() in MIME_BY_EXT)
    .sort()
    .map((name) => join(inputPath, name));

  if (images.length === 0) {
    throw new Error(
      `No images in ${inputPath} — expected one of ${Object.keys(MIME_BY_EXT).join(', ')}`
    );
  }
  return images;
}

interface FalUpscaleResult {
  data: { image?: { url: string; width?: number; height?: number } };
}

async function upscaleOne(path: string, model: string, scale: number, face: boolean): Promise<Buffer> {
  const ext = parse(path).ext.toLowerCase();
  const mime = MIME_BY_EXT[ext];
  if (!mime) {
    throw new Error(`Unsupported input type "${ext}" for ${path}`);
  }

  const bytes = await readFile(path);
  const spec = MODELS[model];

  const result = (await fal.subscribe(model, {
    input: {
      // A data URI rather than an upload: these files are ~80 KB, and a
      // temporary public URL for someone's photographs is a disclosure we do
      // not need to make in order to resize them.
      image_url: `data:${mime};base64,${bytes.toString('base64')}`,
      ...spec.input(spec.fixedScale ?? scale, face),
    },
    logs: false,
  })) as FalUpscaleResult;

  const url = result.data?.image?.url;
  if (!url) {
    // Note the singular: the generation endpoints answer with `images[]`, these
    // answer with `image`. Getting this wrong reads as "the model failed" when
    // in fact it succeeded and was paid for.
    throw new Error(`No image in ${model} response for ${path} (expected data.image.url)`);
  }

  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Fetching the result failed: HTTP ${response.status} ${response.statusText}`);
  }
  return Buffer.from(await response.arrayBuffer());
}

async function main(): Promise<void> {
  const args = parseArgs();
  if (args.help) {
    printHelp();
    return;
  }

  config({ path: resolve(homedir(), '.config/kc/kc-ui/.env') });
  if (!process.env.FAL_KEY) {
    throw new Error('FAL_KEY not found — put it in ~/.config/kc/kc-ui/.env.');
  }
  fal.config({ credentials: process.env.FAL_KEY });

  if (args.face && args.purpose !== 'portrait') {
    throw new Error(
      '--face only applies to --purpose portrait: work and before/after shots must never invent ' +
        'facial features (see the comment above MODELS).'
    );
  }

  const spec = MODELS[args.model];
  if (!spec) {
    throw new Error(
      `Model "${args.model}" is not registered in upscale.ts. Registered: ` +
        `${Object.keys(MODELS).join(', ')}.`
    );
  }
  if (!spec.purposes.includes(args.purpose)) {
    const allowed = Object.entries(MODELS)
      .filter(([, m]) => m.purposes.includes(args.purpose))
      .map(([id]) => id);
    throw new Error(
      `Model "${args.model}" is not registered for --purpose ${args.purpose}. Registered for ` +
        `${args.purpose}: ${allowed.join(', ')}.`
    );
  }
  if (spec.fixedScale && args.scale !== spec.fixedScale) {
    console.warn(
      `note: ${args.model} only offers ×${spec.fixedScale}; ignoring --scale ${args.scale}`
    );
  }

  const inputs = await collectInputs(resolve(args.input));
  const outDir = resolve(args.outDir);
  await mkdir(outDir, { recursive: true });

  let done = 0;
  let skipped = 0;
  const failures: string[] = [];

  for (const path of inputs) {
    const outPath = join(outDir, `${parse(path).name}.png`);

    if (!args.force) {
      const existing = await stat(outPath).catch(() => null);
      if (existing) {
        skipped++;
        console.log(`skip  ${parse(path).base} — already upscaled`);
        continue;
      }
    }

    try {
      const buffer = await upscaleOne(path, args.model, args.scale, args.face);
      await writeFile(outPath, buffer);
      done++;
      console.log(`ok    ${parse(path).base} → ${parse(outPath).base} (${Math.round(buffer.length / 1024)} KB)`);
    } catch (error) {
      // One bad frame must not abandon the twenty that would have worked; the
      // run is billed per call either way.
      failures.push(`${parse(path).base}: ${error instanceof Error ? error.message : String(error)}`);
      console.error(`FAIL  ${parse(path).base}: ${error instanceof Error ? error.message : error}`);
    }
  }

  console.log(`\n${done} upscaled, ${skipped} skipped, ${failures.length} failed`);
  if (failures.length > 0) {
    // Exit non-zero so a caller cannot read a partial run as a complete one.
    console.error(failures.map((f) => `  - ${f}`).join('\n'));
    process.exitCode = 1;
  }
}

main().catch((error) => {
  console.error(error instanceof Error ? error.message : error);
  process.exit(1);
});
