#!/usr/bin/env node
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { resolve, join, parse, basename } from 'node:path';
import sharp from 'sharp';

interface CliArgs {
  input: string;
  outDir?: string;
  formats?: ('webp' | 'avif')[];
  sizes?: number[]; // e.g., [1, 2] for 1x and 2x
  /** Absolute target size "WxH". Generators rarely honour the requested pixels
   *  (nano-banana returns its own resolution for an aspect ratio), so the plan
   *  size has to be applied here rather than as a multiple of what came back. */
  targetSize?: [number, number];
  quality?: number;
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
      case '--input':
      case '-i':
        if (!next) throw new Error('--input requires a file path');
        parsed.input = next;
        i++;
        break;
      case '--out-dir':
      case '-o':
        if (!next) throw new Error('--out-dir requires a directory path');
        parsed.outDir = next;
        i++;
        break;
      case '--formats':
      case '-f':
        if (!next) throw new Error('--formats requires comma-separated values (webp,avif)');
        parsed.formats = next.split(',').map(f => {
          const format = f.trim();
          if (!['webp', 'avif'].includes(format)) {
            throw new Error(`Invalid format: ${format}. Must be webp or avif`);
          }
          return format as 'webp' | 'avif';
        });
        i++;
        break;
      case '--sizes':
      case '-s':
        if (!next) throw new Error('--sizes requires comma-separated multipliers (1,2)');
        parsed.sizes = next.split(',').map(s => {
          const size = parseInt(s.trim(), 10);
          if (isNaN(size) || size < 1) {
            throw new Error(`Invalid size multiplier: ${s}`);
          }
          return size;
        });
        i++;
        break;
      case '--target-size':
      case '-t': {
        if (!next) throw new Error('--target-size requires WxH (e.g. 2100x900)');
        const match = next.match(/^(\d+)x(\d+)$/);
        if (!match) throw new Error(`Invalid --target-size: ${next}. Expected WxH (e.g. 2100x900)`);
        parsed.targetSize = [parseInt(match[1], 10), parseInt(match[2], 10)];
        i++;
        break;
      }
      case '--quality':
      case '-q':
        if (!next) throw new Error('--quality requires a number (1-100)');
        const quality = parseInt(next, 10);
        if (isNaN(quality) || quality < 1 || quality > 100) {
          throw new Error('--quality must be between 1 and 100');
        }
        parsed.quality = quality;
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

  if (!parsed.input) {
    throw new Error('Missing required argument: --input');
  }

  // Set defaults
  if (!parsed.formats) parsed.formats = ['webp', 'avif'];
  if (!parsed.sizes) parsed.sizes = [1, 2];
  if (!parsed.quality) parsed.quality = 80;

  return parsed as CliArgs;
}

function printHelp() {
  console.log(`
Image Optimization CLI

USAGE:
  npx tsx src/optimize.ts --input <path> [options]

REQUIRED:
  --input, -i       Input image file (png, jpg, jpeg)

OPTIONS:
  --out-dir, -o     Output directory (default: ./public/generated)
  --formats, -f     Formats to generate (default: webp,avif)
  --sizes, -s       Size multipliers (default: 1,2 for 1x and 2x)
  --target-size, -t Absolute 1x size WxH the multipliers apply to
                    (default: the source file's own dimensions)
  --quality, -q     Quality 1-100 (default: 80)
  --help, -h        Show this help

OUTPUT:
  Creates optimized variants in the output directory:
    <name>.webp       1x WebP
    <name>@2x.webp    2x WebP
    <name>.avif       1x AVIF
    <name>@2x.avif    2x AVIF

EXAMPLES:
  # Optimize to WebP and AVIF at 1x and 2x
  npx tsx src/optimize.ts -i hero.png -o ./public/generated

  # Only WebP, high quality
  npx tsx src/optimize.ts -i product.jpg -f webp -q 90

  # Custom sizes (1x, 1.5x, 2x)
  npx tsx src/optimize.ts -i bg.png -s 1,1.5,2
`);
}

async function optimizeImage(
  inputPath: string,
  outDir: string,
  formats: ('webp' | 'avif')[],
  sizes: number[],
  quality: number,
  targetSize?: [number, number]
): Promise<void> {
  const inputBuffer = await readFile(inputPath);
  const metadata = await sharp(inputBuffer).metadata();

  const { name } = parse(inputPath);
  const [originalWidth, originalHeight] = targetSize ?? [metadata.width || 0, metadata.height || 0];

  console.log(`\nInput: ${basename(inputPath)}`);
  console.log(`  Source: ${metadata.width}x${metadata.height}`);
  console.log(`  Base dimensions: ${originalWidth}x${originalHeight}${targetSize ? ' (target from plan)' : ''}`);
  console.log(`  Size: ${(inputBuffer.length / 1024).toFixed(2)} KB`);

  await mkdir(outDir, { recursive: true });

  for (const format of formats) {
    for (const multiplier of sizes) {
      const width = Math.round(originalWidth * multiplier);
      const height = Math.round(originalHeight * multiplier);
      const suffix = multiplier === 1 ? '' : `@${multiplier}x`;
      const fileName = `${name}${suffix}.${format}`;
      const outPath = join(outDir, fileName);

      const processor = sharp(inputBuffer)
        .resize(width, height, { fit: 'cover' });

      let outputBuffer: Buffer;
      
      if (format === 'webp') {
        outputBuffer = await processor.webp({ quality }).toBuffer();
      } else {
        outputBuffer = await processor.avif({ quality }).toBuffer();
      }

      await writeFile(outPath, outputBuffer);

      console.log(`  ✓ ${fileName}: ${width}x${height}, ${(outputBuffer.length / 1024).toFixed(2)} KB`);
    }
  }
}

async function main() {
  try {
    const args = parseArgs();

    if (args.help) {
      printHelp();
      process.exit(0);
    }

    const inputPath = resolve(args.input);
    const outDir = args.outDir || resolve('./public/generated');

    console.log('Image Optimization');
    console.log(`Output directory: ${outDir}`);
    console.log(`Formats: ${args.formats!.join(', ')}`);
    console.log(`Sizes: ${args.sizes!.map(s => `${s}x`).join(', ')}`);
    console.log(`Quality: ${args.quality}`);

    await optimizeImage(inputPath, outDir, args.formats!, args.sizes!, args.quality!, args.targetSize);

    console.log('\n✓ Optimization complete');
  } catch (error) {
    console.error('\nError:', error instanceof Error ? error.message : String(error));
    if (!process.argv.includes('--help')) {
      console.log('\nRun with --help for usage information');
    }
    process.exit(1);
  }
}

main();
