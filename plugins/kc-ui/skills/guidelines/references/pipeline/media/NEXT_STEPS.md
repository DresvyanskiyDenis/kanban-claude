# Next Steps

## Critical: Verify Gemini Image Generation API

The Gemini provider (`src/providers/gemini.ts`) is a **placeholder implementation** that requires verification and completion.

### Action Required

1. **Research Gemini/Imagen API** (use Context7 or web search):
   - Check if `@google/generative-ai` library supports image generation
   - Verify model names (e.g., `gemini-2.5-flash-image`, "Nano Banana", or Imagen)
   - Find correct API endpoint and request/response format
   - Determine how to receive image bytes (base64, URL, or binary)

2. **Update `src/providers/gemini.ts`**:
   - Replace the placeholder implementation with working code
   - Handle image generation response correctly
   - Convert response to Buffer
   - Add proper error handling

3. **Alternative Options** if Gemini image generation is not available:
   - Use DALL-E 3 via OpenAI API as alternative
   - Use Stability AI for Stable Diffusion
   - Default to Draw Things for all non-hero images

### Current Status

- **FAL (FLUX)**: Fully implemented, ready to use
- **Draw Things**: Fully implemented, ready to use (requires local server)
- **Gemini**: Placeholder only, throws error on use

## Testing Recommendations

### 1. Test FAL Provider (requires FAL_KEY)

```bash
# Set FAL_KEY in .env first
npx tsx src/gen.ts -p fal \
  --prompt "luxury spa interior, soft lighting" \
  --out test-fal.png \
  --size 1024x1024
```

### 2. Test Draw Things (requires local server)

```bash
# Start Draw Things app with API server enabled
# Then:
npx tsx src/gen.ts -p drawthings \
  --prompt "minimalist beauty product" \
  --out test-drawthings.png
```

### 3. Test Optimization

```bash
# Generate an image first, then optimize:
npx tsx src/optimize.ts -i test-fal.png -o ./public/generated
```

### 4. Test Batch Generation

```bash
# Update media-plan.example.json to use only 'fal' and 'drawthings' providers
# Then:
npx tsx src/batch.ts --plan media-plan.example.json --dry-run
```

## Integration with Site Build

Once Gemini provider is verified or replaced:

1. **Import into site builder**:
   ```typescript
   import { generate as genFAL } from '../pipeline/media/providers/fal';
   import { generate as genGemini } from '../pipeline/media/providers/gemini';
   ```

2. **Generate hero images**:
   ```typescript
   const heroBuffer = await genFAL('luxury spa', { size: '1920x1080' });
   await writeFile('./public/hero.png', heroBuffer);
   ```

3. **Optimize for web**:
   ```bash
   npx tsx ../pipeline/media/src/optimize.ts -i ./public/hero.png
   ```

4. **Use in Astro components**:
   ```astro
   <picture>
     <source srcset="/generated/hero.avif, /generated/hero@2x.avif 2x" type="image/avif">
     <source srcset="/generated/hero.webp, /generated/hero@2x.webp 2x" type="image/webp">
     <img src="/generated/hero.png" alt="Hero">
   </picture>
   ```

## Future Enhancements

- [ ] Cost tracking per provider (FAL, Gemini)
- [ ] Caching layer based on prompt hash
- [ ] Automatic prompt optimization/refinement
- [ ] Image-to-image workflows
- [ ] Upscaling support
- [ ] Background removal
- [ ] Style consistency enforcement across batch
- [ ] Integration with design system tokens

## Environment Setup Reminder

Create `.env` file with:
```env
GEMINI_API_KEY=your_key_here
FAL_KEY=your_key_here
DRAWTHINGS_URL=http://localhost:7860  # optional
```

Or use the shared `.env` of another site project:
```bash
npx tsx src/gen.ts --env ../other-site/.env ...
```
