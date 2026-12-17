import { GoogleGenAI } from '@google/genai';

export interface GenerateOptions {
  size?: string; // e.g., "1024x1024" — mapped to nearest supported aspect ratio
  model?: string; // default "gemini-2.5-flash-image" (Nano Banana)
}

// Aspect ratios supported by gemini-2.5-flash-image / gemini-3-pro-image.
const SUPPORTED_RATIOS: Array<[string, number]> = [
  ['1:1', 1], ['2:3', 2 / 3], ['3:2', 3 / 2], ['3:4', 3 / 4], ['4:3', 4 / 3],
  ['4:5', 4 / 5], ['5:4', 5 / 4], ['9:16', 9 / 16], ['16:9', 16 / 9], ['21:9', 21 / 9],
];

function sizeToAspectRatio(size?: string): string {
  if (!size) return '1:1';
  const match = size.match(/^(\d+)x(\d+)$/);
  if (!match) return '1:1';
  const target = parseInt(match[1], 10) / parseInt(match[2], 10);
  let best = SUPPORTED_RATIOS[0];
  for (const r of SUPPORTED_RATIOS) {
    if (Math.abs(r[1] - target) < Math.abs(best[1] - target)) best = r;
  }
  return best[0];
}

/**
 * Generate an image with the Gemini image models via the @google/genai SDK.
 * Default model: gemini-2.5-flash-image (Nano Banana) — bulk/content tier.
 * Returns a PNG Buffer (downstream optimize.ts converts to WebP/AVIF).
 */
export async function generate(
  prompt: string,
  opts: GenerateOptions = {}
): Promise<Buffer> {
  const apiKey = process.env.GEMINI_API_KEY;
  if (!apiKey) {
    throw new Error('GEMINI_API_KEY not found in environment');
  }

  const ai = new GoogleGenAI({ apiKey });
  const model = opts.model || 'gemini-2.5-flash-image';

  const response = await ai.models.generateContent({
    model,
    contents: prompt,
    config: {
      responseModalities: ['IMAGE'],
      imageConfig: { aspectRatio: sizeToAspectRatio(opts.size) },
    },
  });

  const parts = response.candidates?.[0]?.content?.parts ?? [];
  for (const part of parts) {
    const data = part.inlineData?.data;
    if (data) {
      return Buffer.from(data, 'base64');
    }
  }

  throw new Error(
    `Gemini returned no image data for prompt "${prompt.slice(0, 60)}..." ` +
    `(model ${model}). Check API key tier and that the model supports image output.`
  );
}
