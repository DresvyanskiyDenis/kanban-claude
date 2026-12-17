#!/usr/bin/env node
import { writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { homedir } from 'node:os';
import { config } from 'dotenv';
import * as gemini from './providers/gemini.js';
import * as fal from './providers/fal.js';
import * as drawthings from './providers/drawthings.js';
import * as ideogram from './providers/ideogram.js';

type Provider = 'gemini' | 'fal' | 'drawthings' | 'ideogram';

interface CliArgs {
  provider: Provider;
  prompt: string;
  out: string;
  size?: string;
  model?: string;
  env?: string;
  help?: boolean;
}

function parseArgs(): CliArgs {
  const args = process.argv.slice(2);
  const parsed: Partial<CliArgs> = {};

  for (let i = 0; i < args.length; i++) {
    const arg = args[i];
    const next = args[i + 1];

    switch (arg) {
      case '--help':
      case '-h':
        parsed.help = true;
        break;
      case '--provider':
      case '-p':
        if (!next || !['gemini', 'fal', 'drawthings', 'ideogram'].includes(next)) {
          throw new Error('--provider must be one of: gemini, fal, drawthings, ideogram');
        }
        parsed.provider = next as Provider;
        i++;
        break;
      case '--prompt':
        if (!next) throw new Error('--prompt requires a value');
        parsed.prompt = next;
        i++;
        break;
      case '--out':
      case '-o':
        if (!next) throw new Error('--out requires a value');
        parsed.out = next;
        i++;
        break;
      case '--size':
      case '-s':
        if (!next) throw new Error('--size requires a value (e.g., 1024x1024)');
        parsed.size = next;
        i++;
        break;
      case '--model':
      case '-m':
        if (!next) throw new Error('--model requires a value');
        parsed.model = next;
        i++;
        break;
      case '--env':
        if (!next) throw new Error('--env requires a path to .env file');
        parsed.env = next;
        i++;
        break;
      default:
        if (arg.startsWith('-')) {
          throw new Error(`Unknown argument: ${arg}`);
        }
    }
  }

  if (parsed.help) {
    return parsed as CliArgs;
  }

  if (!parsed.provider || !parsed.prompt || !parsed.out) {
    throw new Error('Missing required arguments: --provider, --prompt, --out');
  }

  return parsed as CliArgs;
}

function printHelp() {
  console.log(`
Image Generation CLI

USAGE:
  npx tsx src/gen.ts --provider <provider> --prompt <text> --out <path> [options]

REQUIRED:
  --provider, -p    Provider: gemini | fal | drawthings | ideogram
  --prompt          Text prompt for image generation
  --out, -o         Output file path (e.g., ./image.png)

OPTIONS:
  --size, -s        Image size (default: 1024x1024)
  --model, -m       Model override (provider-specific)
  --env             Path to .env file (default: ~/.config/kc/kc-ui/.env)
  --help, -h        Show this help

EXAMPLES:
  # Generate with FAL (FLUX) for hero images
  npx tsx src/gen.ts -p fal --prompt "luxury spa interior" -o hero.png

  # Generate with Ideogram for text-in-image (menus, signage)
  npx tsx src/gen.ts -p ideogram --prompt "menu board with 'Daily Specials'" -o menu.png

  # Generate with Gemini for bulk content
  npx tsx src/gen.ts -p gemini --prompt "beauty product" -o product.png --size 512x512

  # Generate with local Draw Things
  npx tsx src/gen.ts -p drawthings --prompt "minimalist design" -o bg.png

ENVIRONMENT:
  GEMINI_API_KEY    Google Gemini/Imagen API key
  FAL_KEY           FAL.ai API key (also used for Ideogram)
  DRAWTHINGS_URL    Draw Things server URL (default: http://localhost:7860)
`);
}

async function main() {
  try {
    const args = parseArgs();

    if (args.help) {
      printHelp();
      process.exit(0);
    }

    // Load environment variables
    const envPath = args.env || resolve(homedir(), '.config/kc/kc-ui/.env');
    config({ path: envPath });

    console.log(`Generating image with ${args.provider}...`);
    console.log(`Prompt: "${args.prompt}"`);
    if (args.size) console.log(`Size: ${args.size}`);
    if (args.model) console.log(`Model: ${args.model}`);

    let imageBuffer: Buffer;

    const opts = {
      size: args.size,
      model: args.model,
    };

    switch (args.provider) {
      case 'gemini':
        imageBuffer = await gemini.generate(args.prompt, opts);
        break;
      case 'fal':
        imageBuffer = await fal.generate(args.prompt, opts);
        break;
      case 'drawthings':
        imageBuffer = await drawthings.generate(args.prompt, opts);
        break;
      case 'ideogram':
        imageBuffer = await ideogram.generate(args.prompt, opts);
        break;
    }

    const outPath = resolve(args.out);
    await writeFile(outPath, imageBuffer);

    console.log(`✓ Image saved to: ${outPath}`);
    console.log(`  Size: ${(imageBuffer.length / 1024).toFixed(2)} KB`);
  } catch (error) {
    console.error('Error:', error instanceof Error ? error.message : String(error));
    if (!process.argv.includes('--help')) {
      console.log('\nRun with --help for usage information');
    }
    process.exit(1);
  }
}

main();
