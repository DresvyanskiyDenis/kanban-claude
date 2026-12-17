// Writes the test decks into tests/out/, each one assets/starter.html with one anchored change.
// "pass" is the starter filled in: placeholders gone, the brand pack's own fonts/ beside it, a
// photo in the picture slide. The font refusals are built from the OFL fixture tests/fonts/Onest-*.ttf.
// Every variant in `variants` breaks one contract rule on top of "pass" and must be refused by
// every command; every one in `fontVariants` passes the gate and must be refused by pptx only.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const starter = fs.readFileSync(path.join(here, '..', 'assets', 'starter.html'), 'utf8');
const packFonts = path.join(here, '..', '..', 'brand', 'brands', 'dresvyanskiy', 'fonts');
const out = path.join(here, 'out');

function edit(text, old, now) {
  if (!text.includes(old)) throw new Error(`anchor missing: ${old.slice(0, 60)}`);
  return text.replace(old, now);
}

let pass = starter.replaceAll(' data-placeholder', '');
pass = edit(pass, 'src="photos/screenshot.png"', 'src="photos/bars.png"');

const END = '/* ════════════════════════════ BRAND PACK · END';
const variants = {
  pass,
  // the raw starter: placeholders and an unresolved face
  starter,
  'zero-deck': edit(pass, END, ':root{--design-w:0;--design-h:0}\n' + END),
  'nested-slide': edit(pass, '<section class="slide" data-archetype="opener"', '<div class="wrap"><section class="slide" data-archetype="opener"')
    .replace(/(data-archetype="opener"[\s\S]*?<\/section>)/, '$1</div>'),
  shadowed: edit(pass, '</style>', ':root{--deck-color-accent:#ff00aa}\n</style>'),
  'pack-selector': edit(pass, END, '.slide{padding:0}\n' + END),
  'missing-font': edit(pass, '--deck-font-heading: "Onest"', '--deck-font-heading: "NoSuchFont"'),
  'missing-mono': edit(pass, '--deck-font-mono: "JetBrains Mono"', '--deck-font-mono: "NoSuchMono"'),
  gradient: edit(pass, '</style>', '.quote{background-image:linear-gradient(#fff,#eee)}\n</style>'),
  overflow: edit(pass, '</style>', '.slide[data-archetype="rows"] .ev{height:1400px}\n</style>'),
  'broken-asset': edit(pass, 'src="photos/bars.png"', 'src="photos/missing.png"'),
};

const fontVariants = {
  // a TTF under a .woff2 name: the browser sniffs and loads it, the exporter goes by the name
  'woff2-font': edit(pass, 'fonts/Onest-Regular.ttf") format("truetype")', 'fonts/Onest-Regular.woff2")'),
  // the same face with OS/2 fsType 0x0002, restricted license embedding
  'restricted-font': edit(pass, 'fonts/Onest-Regular.ttf', 'fonts/Onest-Restricted.ttf'),
  // a CSS alias the TTF's name table does not carry
  'alias-font': pass.replaceAll('"Onest"', '"Brand Sans"'),
  // the role face at 700 comes from the browser's synthetic bold, which nothing can embed
  'no-bold-face': pass.replace(/@font-face\{[^}]*Onest-Bold\.ttf[^}]*\}\n/, ''),
};

fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(path.join(out, 'photos'), { recursive: true });
fs.copyFileSync(path.join(here, 'photos', 'bars.png'), path.join(out, 'photos', 'bars.png'));
fs.cpSync(packFonts, path.join(out, 'fonts'), { recursive: true });
fs.copyFileSync(path.join(here, 'fonts', 'Onest-Regular.ttf'), path.join(out, 'fonts', 'Onest-Regular.woff2'));
const ttf = fs.readFileSync(path.join(here, 'fonts', 'Onest-Regular.ttf'));
for (let i = 0, n = ttf.readUInt16BE(4); i < n; i++) {
  if (ttf.toString('latin1', 12 + 16 * i, 16 + 16 * i) === 'OS/2') ttf.writeUInt16BE(0x0002, ttf.readUInt32BE(20 + 16 * i) + 8);
}
fs.writeFileSync(path.join(out, 'fonts', 'Onest-Restricted.ttf'), ttf);
for (const [name, html] of Object.entries({ ...variants, ...fontVariants })) fs.writeFileSync(path.join(out, `${name}.html`), html);
console.log(Object.keys(variants).join(' '));
