#!/usr/bin/env node
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { resolve, join, dirname } from 'node:path';
import { homedir } from 'node:os';
import { config } from 'dotenv';
import * as gemini from './providers/gemini.js';
import * as fal from './providers/fal.js';
import * as drawthings from './providers/drawthings.js';
import * as ideogram from './providers/ideogram.js';

type Provider = 'gemini' | 'fal' | 'drawthings' | 'ideogram';

const PROVIDERS: Provider[] = ['gemini', 'fal', 'drawthings', 'ideogram'];

interface MediaPlanItem {
  id: string;
  prompt: string;
  type: 'hero' | 'content' | 'background' | 'icon' | 'text';
  size?: string;
  provider?: Provider;
  /** Endpoint id, e.g. "fal-ai/nano-banana". Forwarded to the provider verbatim. */
  model?: string;
  /** Only for endpoints whose schema takes aspect_ratio instead of image_size. */
  aspectRatio?: string;
  /** Ideogram cost/quality tier. */
  renderingSpeed?: 'TURBO' | 'BALANCED' | 'QUALITY';
  /** Asset intentionally not generated (client photo, real archive, …). */
  skip?: boolean;
}

interface MediaPlan {
  assets: MediaPlanItem[];
  outputDir: string;
}

interface CliArgs {
  plan: string;
  outDir?: string;
  env?: string;
  only?: string[];
  dryRun?: boolean;
  fallbackDrawthings?: boolean;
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
      case '--plan':
        if (!next) throw new Error('--plan requires a path to JSON file or DESIGN.md');
        parsed.plan = next;
        i++;
        break;
      case '--out-dir':
      case '-o':
        if (!next) throw new Error('--out-dir requires a directory path');
        parsed.outDir = next;
        i++;
        break;
      case '--env':
        if (!next) throw new Error('--env requires a path to .env file');
        parsed.env = next;
        i++;
        break;
      case '--only':
        if (!next) throw new Error('--only requires a comma-separated list of asset ids');
        parsed.only = next.split(',').map(id => id.trim()).filter(Boolean);
        i++;
        break;
      case '--dry-run':
        parsed.dryRun = true;
        break;
      case '--fallback-drawthings':
        parsed.fallbackDrawthings = true;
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

  if (!parsed.plan) {
    throw new Error('Missing required argument: --plan');
  }

  return parsed as CliArgs;
}

function printHelp() {
  console.log(`
Batch Image Generation CLI

USAGE:
  npx tsx src/batch.ts --plan <path> [options]

REQUIRED:
  --plan            Path to media plan (JSON file or DESIGN.md)

OPTIONS:
  --out-dir, -o     Output directory override
  --env             Path to .env file (default: ~/.config/kc/kc-ui/.env)
  --only            Comma-separated asset ids to generate (subset of the plan)
  --dry-run         Parse plan and show what would be generated, without actual generation
  --fallback-drawthings
                    Allow falling back to the local Draw Things server when gemini fails
                    (off by default: a silent fallback changes provider, licence and look)
  --help, -h        Show this help

MEDIA PLAN FORMAT (JSON):
  {
    "outputDir": "./public/generated",
    "assets": [
      {
        "id": "hero-main",
        "prompt": "luxury spa interior, soft lighting",
        "type": "hero",
        "size": "1920x1080",
        "provider": "fal",
        "model": "fal-ai/nano-banana",
        "aspectRatio": "16:9"
      },
      {
        "id": "product-1",
        "prompt": "beauty cream jar on marble",
        "type": "content",
        "size": "800x800"
      }
    ]
  }

PROVIDER ROUTING:
  - an explicit "provider" on the asset always wins
  - hero -> fal (premium quality)
  - text -> ideogram (text rendering in images: menus, signage, labels)
  - content/background/icon -> gemini (bulk); Draw Things only with --fallback-drawthings

EXAMPLES:
  # Generate all assets from plan
  npx tsx src/batch.ts --plan media-plan.json

  # Dry run to preview
  npx tsx src/batch.ts --plan media-plan.json --dry-run
`);
}

async function loadMediaPlan(planPath: string): Promise<MediaPlan> {
  const content = await readFile(planPath, 'utf-8');
  
  // Try to parse as JSON first
  if (planPath.endsWith('.json')) {
    return JSON.parse(content);
  }

  // Try to extract media section from DESIGN.md
  if (planPath.endsWith('.md')) {
    const mediaMatch = content.match(/```json:media\n([\s\S]+?)\n```/);
    if (mediaMatch) {
      return JSON.parse(mediaMatch[1]);
    }
    throw new Error('No ```json:media section found in DESIGN.md');
  }

  // Fallback: try to parse as JSON anyway
  return JSON.parse(content);
}

function selectProvider(item: MediaPlanItem): Provider {
  // An explicit provider always wins: plans pin it deliberately (licence,
  // GDPR, look), so type-based routing must never override it.
  if (item.provider) {
    if (!PROVIDERS.includes(item.provider)) {
      throw new Error(
        `Asset "${item.id}": unknown provider "${item.provider}". Known: ${PROVIDERS.join(', ')}`
      );
    }
    return item.provider;
  }

  // Default routing based on type
  if (item.type === 'hero') return 'fal';
  if (item.type === 'text') return 'ideogram';
  return 'gemini'; // fallback to drawthings only with --fallback-drawthings
}

async function generateAsset(
  item: MediaPlanItem,
  outDir: string,
  dryRun: boolean,
  fallbackDrawthings: boolean
): Promise<{ success: boolean; error?: string }> {
  const provider = selectProvider(item);
  const fileName = `${item.id}.png`;
  const outPath = join(outDir, fileName);

  console.log(`\n[${item.id}]`);
  console.log(`  Type: ${item.type}`);
  console.log(`  Provider: ${provider}${item.model ? ` (${item.model})` : ''}`);
  console.log(`  Size: ${item.size ?? 'provider default'}${item.aspectRatio ? ` · aspect ${item.aspectRatio}` : ''}`);
  console.log(`  Prompt: "${item.prompt}"`);
  console.log(`  Output: ${outPath}`);

  if (dryRun) {
    console.log(`  [DRY RUN - skipping actual generation]`);
    return { success: true };
  }

  // model/aspectRatio come straight from the plan: without them a hero silently
  // lands on the provider's default endpoint and default geometry.
  const opts = { size: item.size, model: item.model, aspectRatio: item.aspectRatio };

  try {
    let buffer: Buffer;

    switch (provider) {
      case 'fal':
        buffer = await fal.generate(item.prompt, opts);
        break;
      case 'gemini':
        try {
          buffer = await gemini.generate(item.prompt, { size: item.size, model: item.model });
        } catch (error) {
          const geminiError = error instanceof Error ? error.message : String(error);
          if (!fallbackDrawthings) {
            throw new Error(
              `Gemini failed (${geminiError}). Not falling back to Draw Things: it is a different ` +
                `model and licence. Re-run with --fallback-drawthings if that is what you want, ` +
                `or pin "provider" in the plan.`
            );
          }
          console.log(`  Gemini failed (${geminiError}), falling back to drawthings...`);
          buffer = await drawthings.generate(item.prompt, { size: item.size });
        }
        break;
      case 'drawthings':
        buffer = await drawthings.generate(item.prompt, { size: item.size });
        break;
      case 'ideogram':
        buffer = await ideogram.generate(item.prompt, {
          size: item.size,
          model: item.model,
          renderingSpeed: item.renderingSpeed,
        });
        break;
    }

    await mkdir(dirname(outPath), { recursive: true });
    await writeFile(outPath, buffer);
    console.log(`  ✓ Generated (${(buffer.length / 1024).toFixed(2)} KB)`);
    return { success: true };
  } catch (error) {
    const errorMsg = error instanceof Error ? error.message : String(error);
    console.error(`  ✗ Failed: ${errorMsg}`);
    console.log(`  → Skipping and continuing with next asset...`);
    return { success: false, error: errorMsg };
  }
}

async function main() {
  try {
    const args = parseArgs();

    if (args.help) {
      printHelp();
      process.exit(0);
    }

    // Load environment
    const envPath = args.env || resolve(homedir(), '.config/kc/kc-ui/.env');
    config({ path: envPath });

    // Load media plan
    console.log(`Loading media plan from: ${args.plan}`);
    const plan = await loadMediaPlan(resolve(args.plan));
    const outDir = args.outDir || plan.outputDir;

    // `skip: true` marks assets a human decided not to generate (client photos,
    // real before/after archives). They must never be produced by accident.
    let queue = plan.assets.filter(a => !a.skip);

    if (args.only) {
      const known = new Set(plan.assets.map(a => a.id));
      const unknown = args.only.filter(id => !known.has(id));
      if (unknown.length) {
        throw new Error(`--only lists ids that are not in the plan: ${unknown.join(', ')}`);
      }
      const wanted = new Set(args.only);
      queue = queue.filter(a => wanted.has(a.id));
    }

    console.log(`Output directory: ${outDir}`);
    console.log(`Assets to generate: ${queue.length}${queue.length !== plan.assets.length ? ` (of ${plan.assets.length} in plan)` : ''}`);

    if (args.dryRun) {
      console.log('\n=== DRY RUN MODE ===\n');
    }

    // Generate each asset
    const results: Array<{ id: string; success: boolean; error?: string }> = [];
    for (const asset of queue) {
      const result = await generateAsset(asset, outDir, args.dryRun || false, args.fallbackDrawthings || false);
      results.push({ id: asset.id, ...result });
    }

    // Report summary
    const successes = results.filter(r => r.success);
    const failures = results.filter(r => !r.success);

    console.log('\n=== BATCH GENERATION SUMMARY ===');
    console.log(`✓ Generated: ${successes.length}/${queue.length}`);
    if (failures.length > 0) {
      console.log(`✗ Failed: ${failures.length}`);
      console.log('\nFailed assets:');
      failures.forEach(f => console.log(`  - ${f.id}: ${f.error}`));
    }

    if (queue.length > 0 && failures.length === queue.length) {
      throw new Error('All assets failed to generate');
    }
  } catch (error) {
    console.error('\nError:', error instanceof Error ? error.message : String(error));
    if (!process.argv.includes('--help')) {
      console.log('\nRun with --help for usage information');
    }
    process.exit(1);
  }
}

main();
