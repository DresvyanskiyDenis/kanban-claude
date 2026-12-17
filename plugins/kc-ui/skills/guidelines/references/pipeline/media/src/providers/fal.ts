import { readFile } from 'node:fs/promises';
import { extname } from 'node:path';
import { fal } from '@fal-ai/client';

export interface GenerateOptions {
  size?: string; // e.g., "1024x1024"
  model?: string; // e.g., "fal-ai/flux-pro"
  aspectRatio?: string; // e.g., "21:9" — only for models whose schema takes aspect_ratio
  numInferenceSteps?: number;
  guidanceScale?: number;
  /**
   * Reference/source images for an edit endpoint (see EDIT_MODELS below) —
   * either fal-hosted URLs or local file paths. A local path is uploaded via
   * fal.storage.upload before the call, since fal's API takes URLs, not
   * filesystem paths. An array, not a single url, because multi-reference
   * generation (holding one style across several frames) is exactly what the
   * edit endpoints' `image_urls` field is for — flux-2-pro/edit takes up to
   * 10 references, nano-banana-pro/edit up to 14 (fal's own limit; the
   * OpenAPI schema itself has no maxItems, so it is not enforced here).
   */
  imageInputs?: string[];
}

export { fal };

/**
 * How a given endpoint expects the output geometry. The schemas are NOT
 * interchangeable: flux takes `image_size: {width, height}`, Google's
 * nano-banana takes `aspect_ratio` from a fixed enum and rejects image_size.
 * Sending the wrong one either 422s or (worse) gets silently ignored, so an
 * unregistered model is a hard error rather than a guess.
 */
type SizeMode = 'image_size' | 'aspect_ratio';

const MODEL_SIZE_MODE: Record<string, SizeMode> = {
  'fal-ai/flux/schnell': 'image_size',
  'fal-ai/flux/dev': 'image_size',
  'fal-ai/flux-pro': 'image_size',
  'fal-ai/flux-pro/v1.1': 'image_size',
  'fal-ai/flux-pro/v1.1-ultra': 'aspect_ratio',
  // Gemini 2.5 Flash Image. Superseded by nano-banana-pro/nano-banana-2 below
  // for new plan items, but kept registered: existing plan items still name
  // it, and it is still a live fal endpoint, not a 404.
  'fal-ai/nano-banana': 'aspect_ratio',
  'fal-ai/nano-banana-pro': 'aspect_ratio', // Gemini 3 Pro Image
  'fal-ai/nano-banana-2': 'aspect_ratio', // Gemini 3.1 Flash Image
  // Edit endpoints (see EDIT_MODELS below): same geometry fields as their
  // text-to-image siblings, plus a required image_urls array.
  'fal-ai/flux-2-pro/edit': 'image_size',
  'fal-ai/nano-banana-pro/edit': 'aspect_ratio',
};

/**
 * Edit endpoints that take reference images via a `image_urls` array — how
 * GenerateOptions.imageInputs gets sent. Checked against
 * https://fal.ai/api/openapi/queue/openapi.json?endpoint_id=<id> on
 * 2026-08-02. If a future edit endpoint takes a single `image_url` instead,
 * this needs to become a mode map like MODEL_SIZE_MODE — don't guess.
 */
const EDIT_MODELS = new Set(['fal-ai/flux-2-pro/edit', 'fal-ai/nano-banana-pro/edit']);

/** aspect_ratio enum shared by the aspect-ratio endpoints above. */
const ASPECT_RATIOS = ['21:9', '16:9', '3:2', '4:3', '5:4', '1:1', '4:5', '3:4', '2:3', '9:16'] as const;

const MIME_BY_EXT: Record<string, string> = {
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.png': 'image/png',
  '.webp': 'image/webp',
};

/**
 * fal's edit/inpaint endpoints take URLs, never filesystem paths. A `ref`
 * that already looks like one (http(s) or a data: URI) is passed through
 * unchanged; anything else is read from disk and uploaded through fal's
 * storage API — the only way to hand it a local file.
 */
/**
 * Anything handed to fal — the images we upload as references/masks and the
 * images it returns — is parked on its public CDN, by default for 30 days,
 * behind an unguessable but unauthenticated URL. Client photographs must not
 * sit there that long: a URL that leaks stays live for a month. One hour is
 * more than the whole generate-download cycle needs.
 *
 * Applies to both legs, so it goes to `fal.storage.upload` and to
 * `fal.subscribe` alike; the SDK ignores it on endpoints that don't support
 * storage settings, so there is no per-model registry to keep in sync.
 */
const CDN_TTL = '1h';

async function resolveImageUrl(ref: string): Promise<string> {
  if (/^(https?:|data:)/i.test(ref)) {
    return ref;
  }

  const ext = extname(ref).toLowerCase();
  const mime = MIME_BY_EXT[ext];
  if (!mime) {
    throw new Error(
      `Unsupported image type "${ext}" for "${ref}". Registered: ${Object.keys(MIME_BY_EXT).join(', ')}`
    );
  }

  const bytes = await readFile(ref);
  return fal.storage.upload(new Blob([bytes], { type: mime }), {
    lifecycle: { expiresIn: CDN_TTL },
  });
}

interface FalQueueUpdate {
  status: string;
  logs?: Array<{ message: string }>;
}

interface FalResult {
  data: {
    images?: Array<{ url: string }>;
  };
}

/**
 * Generate image using FAL.ai FLUX models
 */
export async function generate(
  prompt: string,
  opts: GenerateOptions = {}
): Promise<Buffer> {
  const apiKey = process.env.FAL_KEY;
  if (!apiKey) {
    throw new Error('FAL_KEY not found in environment');
  }

  fal.config({
    credentials: apiKey,
  });

  const [width, height] = parseSize(opts.size || '1024x1024');
  const model = opts.model || 'fal-ai/flux/schnell';
  const sizeMode = MODEL_SIZE_MODE[model];
  if (!sizeMode) {
    throw new Error(
      `Unknown fal model "${model}": its input schema is not registered in providers/fal.ts. ` +
        `Add it to MODEL_SIZE_MODE ('image_size' or 'aspect_ratio') after checking ` +
        `https://fal.ai/api/openapi/queue/openapi.json?endpoint_id=${model} — guessing the ` +
        `geometry field silently produces a wrong-sized or default-sized paid image. ` +
        `Registered: ${Object.keys(MODEL_SIZE_MODE).join(', ')}`
    );
  }

  // Sampling params differ per model — schnell caps num_inference_steps at 12 and
  // rejects the request outright otherwise. Send them only when explicitly asked for,
  // so each endpoint applies its own defaults.
  const input: Record<string, unknown> = {
    prompt,
    output_format: 'png',
  };

  if (sizeMode === 'image_size') {
    if (opts.aspectRatio) {
      throw new Error(
        `Model "${model}" takes image_size, not aspect_ratio — drop aspectRatio from the plan item or switch the model.`
      );
    }
    input.image_size = { width, height };
  } else {
    const ratio = opts.aspectRatio ?? nearestAspectRatio(width, height);
    if (!(ASPECT_RATIOS as readonly string[]).includes(ratio)) {
      throw new Error(
        `Model "${model}" only accepts aspect_ratio from [${ASPECT_RATIOS.join(', ')}], got "${ratio}" ` +
          `(requested size ${width}x${height}). Set an explicit aspectRatio in the plan, or use an image_size model.`
      );
    }
    input.aspect_ratio = ratio;
  }

  if (opts.imageInputs && opts.imageInputs.length > 0) {
    if (!EDIT_MODELS.has(model)) {
      throw new Error(
        `Model "${model}" is not registered in EDIT_MODELS in providers/fal.ts, so it is not known ` +
          `to accept imageInputs — check its input schema before adding it. Registered: ` +
          `${[...EDIT_MODELS].join(', ')}`
      );
    }
    input.image_urls = await Promise.all(opts.imageInputs.map(resolveImageUrl));
  }

  if (opts.numInferenceSteps !== undefined) {
    input.num_inference_steps = opts.numInferenceSteps;
  }
  if (opts.guidanceScale !== undefined) {
    input.guidance_scale = opts.guidanceScale;
  }

  try {
    const result = await fal.subscribe(model, {
      input,
      logs: true,
      storageSettings: { expiresIn: CDN_TTL },
      onQueueUpdate: (update: FalQueueUpdate) => {
        if (update.status === 'IN_PROGRESS') {
          console.log('FAL progress:', update.logs?.map(log => log.message).join('\n'));
        }
      },
    }) as FalResult;

    // Extract image URL from result
    const imageUrl = result.data?.images?.[0]?.url;
    if (!imageUrl) {
      throw new Error('No image URL in FAL response');
    }

    // Fetch image as buffer
    const response = await fetch(imageUrl);
    if (!response.ok) {
      throw new Error(`Failed to fetch image: ${response.statusText}`);
    }

    const arrayBuffer = await response.arrayBuffer();
    return Buffer.from(arrayBuffer);
  } catch (error) {
    throw new Error(
      `FAL generation failed: ${error instanceof Error ? error.message : String(error)}`
    );
  }
}

export interface InpaintOptions {
  model?: string; // default: 'fal-ai/flux-pro/v1/fill'
  numImages?: number;
  outputFormat?: 'png' | 'jpeg';
  seed?: number;
}

/**
 * Endpoints registered for inpaint() — image + mask + prompt. A different
 * shape from generate()'s edit path: fill has no image_size/aspect_ratio
 * field at all (the output inherits the input image's own dimensions), so
 * it does not fit MODEL_SIZE_MODE, and it needs mask_url alongside
 * image_url rather than a variable-length image_urls array.
 */
const INPAINT_MODELS = new Set(['fal-ai/flux-pro/v1/fill']);

/**
 * Inpaint the masked region of `image` per `prompt`, via fal's fill
 * endpoints. `image` and `mask` are each either a fal-hosted URL or a local
 * file path (uploaded via fal.storage.upload — see resolveImageUrl above).
 */
export async function inpaint(
  prompt: string,
  image: string,
  mask: string,
  opts: InpaintOptions = {}
): Promise<Buffer> {
  const apiKey = process.env.FAL_KEY;
  if (!apiKey) {
    throw new Error('FAL_KEY not found in environment');
  }

  fal.config({
    credentials: apiKey,
  });

  const model = opts.model ?? 'fal-ai/flux-pro/v1/fill';
  if (!INPAINT_MODELS.has(model)) {
    throw new Error(
      `Model "${model}" is not registered in INPAINT_MODELS in providers/fal.ts — check its input ` +
        `schema before adding it. Registered: ${[...INPAINT_MODELS].join(', ')}`
    );
  }

  const [imageUrl, maskUrl] = await Promise.all([resolveImageUrl(image), resolveImageUrl(mask)]);

  const input: Record<string, unknown> = {
    prompt,
    image_url: imageUrl,
    mask_url: maskUrl,
    output_format: opts.outputFormat ?? 'png',
  };
  if (opts.numImages !== undefined) {
    input.num_images = opts.numImages;
  }
  if (opts.seed !== undefined) {
    input.seed = opts.seed;
  }

  try {
    const result = (await fal.subscribe(model, {
      input,
      logs: true,
      storageSettings: { expiresIn: CDN_TTL },
    })) as FalResult;

    const imageUrlOut = result.data?.images?.[0]?.url;
    if (!imageUrlOut) {
      throw new Error('No image URL in FAL response');
    }

    const response = await fetch(imageUrlOut);
    if (!response.ok) {
      throw new Error(`Failed to fetch image: ${response.statusText}`);
    }

    return Buffer.from(await response.arrayBuffer());
  } catch (error) {
    throw new Error(
      `FAL inpaint failed: ${error instanceof Error ? error.message : String(error)}`
    );
  }
}

/**
 * Map a pixel size onto the closest enum aspect ratio. Deliberately strict:
 * more than 3% off and the caller has to say what it wants, because a quietly
 * "close enough" ratio means the frame gets cropped somewhere unplanned.
 */
function nearestAspectRatio(width: number, height: number): string {
  const target = width / height;
  let best = ASPECT_RATIOS[0] as string;
  let bestDelta = Infinity;

  for (const ratio of ASPECT_RATIOS) {
    const [w, h] = ratio.split(':').map(Number);
    const delta = Math.abs(w / h - target) / target;
    if (delta < bestDelta) {
      bestDelta = delta;
      best = ratio;
    }
  }

  if (bestDelta > 0.03) {
    throw new Error(
      `Size ${width}x${height} (ratio ${target.toFixed(3)}) has no aspect_ratio within 3% ` +
        `(closest is ${best}). Set aspectRatio explicitly in the plan item.`
    );
  }
  return best;
}

function parseSize(size: string): [number, number] {
  const match = size.match(/^(\d+)x(\d+)$/);
  if (!match) {
    throw new Error(`Invalid size format: ${size}. Expected WxH (e.g., 1024x1024)`);
  }
  return [parseInt(match[1], 10), parseInt(match[2], 10)];
}
