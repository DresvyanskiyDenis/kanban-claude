#!/usr/bin/env node
// brand-lint: checks one brand pack, and every deck that carries it. No dependencies.
//
//   node brand-lint.mjs <brands/name> [deck.html ...]
//
// 1. DESIGN.md and tokens.css name the same set of hex colours (DESIGN.md is the source).
// 2. Every text/surface pair the starter uses reaches WCAG AA (4.5:1) in light and dark.
// 3. The dark block under prefers-color-scheme equals the [data-theme="dark"] block.
// 4. Each deck's BRAND PACK block is tokens.css byte for byte (a drifted copy is a fork).
// Exits 1 with one line per failure.
import fs from 'node:fs';
import path from 'node:path';

const [packDir, ...decks] = process.argv.slice(2);
if (!packDir) { console.error('usage: brand-lint.mjs <brands/name> [deck.html ...]'); process.exit(2); }
const tokens = fs.readFileSync(path.join(packDir, 'tokens.css'), 'utf8');
const design = fs.readFileSync(path.join(packDir, 'DESIGN.md'), 'utf8');
const fails = [];

const hexes = (s) => new Set([...s.matchAll(/#([0-9a-f]{6}|[0-9a-f]{3})\b/gi)].map(([, h]) =>
  (h.length === 3 ? [...h].map((c) => c + c).join('') : h).toLowerCase()));
const inTokens = hexes(tokens), inDesign = hexes(design);
for (const h of inTokens) if (!inDesign.has(h)) fails.push(`#${h} is in tokens.css but not in DESIGN.md`);
for (const h of inDesign) if (!inTokens.has(h)) fails.push(`#${h} is in DESIGN.md but not in tokens.css`);

// rule bodies by selector, comments stripped; an @media wrapper does not match [^{}]
const css = tokens.replace(/\/\*[\s\S]*?\*\//g, '');
const rules = {};
for (const [, sel, body] of css.matchAll(/([^{}]+)\{([^{}]*)\}/g)) {
  const decls = {};
  for (const [, k, v] of body.matchAll(/(--[\w-]+)\s*:\s*([^;]+)/g)) decls[k] = v.trim();
  rules[sel.trim()] = decls;
}
const light = rules[':root'];
const darkTheme = rules[':root[data-theme="dark"]'];
const darkOs = rules[':root:where(:not([data-theme="light"]))'];
if (!light) fails.push('tokens.css has no :root block');
if (JSON.stringify(darkTheme) !== JSON.stringify(darkOs))
  fails.push('the prefers-color-scheme dark block and the [data-theme="dark"] block differ');

function rgb(scheme, name, seen = 0) {
  const v = scheme[name];
  if (v === undefined || seen > 10) return null;
  const ref = v.match(/^var\((--[\w-]+)\)$/);
  if (ref) return rgb(scheme, ref[1], seen + 1);
  const h = v.match(/^#([0-9a-f]{6})$/i);
  return h ? [0, 2, 4].map((i) => parseInt(h[1].slice(i, i + 2), 16)) : null;
}
const lum = (c) => {
  const [r, g, b] = c.map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };

const c = (n) => `--deck-color-${n}`;
const PAIRS = [
  ...['text', 'text-muted', 'text-subtle', 'accent-ink', 'success-ink', 'warning-ink', 'error-ink']
    .map((t) => [c(t), c('bg')]),
  ...[1, 2, 3, 4, 5, 6].map((n) => [`--deck-tone-${n}-ink`, c('bg')]),
  [c('text'), c('bg-panel')], [c('text-muted'), c('bg-panel')], [c('text-muted'), c('bg-muted')],
  [c('text-inverse'), c('bg-inverse')], [c('text-inverse-muted'), c('bg-inverse')],
  [c('text-inverse-subtle'), c('bg-inverse')], [c('text-inverse'), c('bg-inverse-muted')],
  [c('accent-on-dark'), c('bg-inverse')], [c('text-on-accent'), c('accent')],
];
let checked = 0;
for (const [label, scheme] of [['light', light], ['dark', { ...light, ...darkTheme }]]) {
  if (!scheme) continue;
  for (const [fg, bg] of PAIRS) {
    const a = rgb(scheme, fg), b = rgb(scheme, bg);
    if (!a || !b) { fails.push(`${label}: ${!a ? fg : bg} does not resolve to a hex colour`); continue; }
    const r = ratio(a, b);
    checked++;
    if (r < 4.5) fails.push(`${label}: ${fg} on ${bg} is ${r.toFixed(2)}:1, below 4.5:1`);
  }
}

for (const deck of decks) {
  const html = fs.readFileSync(deck, 'utf8');
  const b = html.indexOf('BRAND PACK · BEGIN'), e = html.indexOf('BRAND PACK · END');
  if (b < 0 || e < 0) { fails.push(`${deck}: no BRAND PACK markers`); continue; }
  const block = html.slice(html.indexOf('*/', b) + 2, html.lastIndexOf('/*', e));
  if (block.trim() !== tokens.trim()) fails.push(`${deck}: BRAND PACK block differs from ${path.join(packDir, 'tokens.css')}; paste it again`);
}

for (const f of fails) console.error(`brand-lint: ${f}`);
if (fails.length) process.exit(1);
console.log(`brand-lint: ${path.basename(packDir)} ok: ${inTokens.size} hex colours match DESIGN.md, ` +
  `${checked} contrast pairs at 4.5:1 or more, ${decks.length} deck block(s) identical`);
