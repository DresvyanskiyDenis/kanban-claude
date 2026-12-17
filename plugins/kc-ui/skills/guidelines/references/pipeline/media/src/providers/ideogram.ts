import { fal } from '@fal-ai/client';

export interface GenerateOptions {
  size?: string; // e.g., "1024x1024"
  model?: string; // default: "fal-ai/ideogram/v3"
  renderingSpeed?: 'TURBO' | 'BALANCED' | 'QUALITY'; // cost/quality tradeoff ($0.03/$0.06/$0.09)
  expandPrompt?: boolean; // Ideogram MagicPrompt enhancement
  style?: 'AUTO' | 'GENERAL' | 'REALISTIC' | 'DESIGN'; // style type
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
 * Generate image with text rendering using Ideogram V3 via FAL.ai.
 * Ideogram excels at rendering legible text in images (menus, signage, labels, wordmarks).
 * Endpoint: fal-ai/ideogram/v3 — "TURBO" is a rendering_speed value, NOT a separate model path.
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
  const model = opts.model || 'fal-ai/ideogram/v3';

  try {
    const result = await fal.subscribe(model, {
      input: {
        prompt,
        image_size: {
          width,
          height,
        },
        rendering_speed: opts.renderingSpeed || 'TURBO',
        expand_prompt: opts.expandPrompt ?? true,
        style: opts.style || 'AUTO',
      },
      logs: true,
      onQueueUpdate: (update: FalQueueUpdate) => {
        if (update.status === 'IN_PROGRESS') {
          console.log('Ideogram progress:', update.logs?.map(log => log.message).join('\n'));
        }
      },
    }) as FalResult;

    // Extract image URL from result
    const imageUrl = result.data?.images?.[0]?.url;
    if (!imageUrl) {
      throw new Error('No image URL in Ideogram response');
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
      `Ideogram generation failed: ${error instanceof Error ? error.message : String(error)}`
    );
  }
}

function parseSize(size: string): [number, number] {
  const match = size.match(/^(\d+)x(\d+)$/);
  if (!match) {
    throw new Error(`Invalid size format: ${size}. Expected WxH (e.g., 1024x1024)`);
  }
  return [parseInt(match[1], 10), parseInt(match[2], 10)];
}
