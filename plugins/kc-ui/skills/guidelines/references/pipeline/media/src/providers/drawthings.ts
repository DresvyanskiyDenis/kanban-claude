export interface GenerateOptions {
  size?: string; // e.g., "1024x1024"
  steps?: number;
  cfgScale?: number;
  sampler?: string;
  seed?: number;
}

interface A1111Response {
  images: string[];
}

/**
 * Generate image using Draw Things local server (A1111-compatible API)
 */
export async function generate(
  prompt: string,
  opts: GenerateOptions = {}
): Promise<Buffer> {
  const baseUrl = process.env.DRAWTHINGS_URL || 'http://localhost:7860';
  const endpoint = `${baseUrl}/sdapi/v1/txt2img`;

  const [width, height] = parseSize(opts.size || '1024x1024');

  const payload = {
    prompt,
    negative_prompt: 'blurry, low quality, distorted',
    width,
    height,
    steps: opts.steps || 20,
    cfg_scale: opts.cfgScale || 7.0,
    sampler_name: opts.sampler || 'Euler a',
    seed: opts.seed || -1,
  };

  try {
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      if (response.status === 404 || response.status >= 500) {
        throw new Error(
          `Draw Things server not available at ${baseUrl}. ` +
          `Is the server running? Status: ${response.status}`
        );
      }
      throw new Error(`Draw Things API error: ${response.status} ${response.statusText}`);
    }

    const result = await response.json() as A1111Response;

    // A1111 API returns base64-encoded images in the 'images' array
    if (!result.images || result.images.length === 0) {
      throw new Error('No images in Draw Things response');
    }

    const base64Image = result.images[0];
    return Buffer.from(base64Image, 'base64');
  } catch (error) {
    if (error instanceof TypeError && error.message.includes('fetch')) {
      throw new Error(
        `Cannot connect to Draw Things server at ${baseUrl}. ` +
        `Ensure the server is running or set DRAWTHINGS_URL to the correct endpoint.`
      );
    }
    throw new Error(
      `Draw Things generation failed: ${error instanceof Error ? error.message : String(error)}`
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
