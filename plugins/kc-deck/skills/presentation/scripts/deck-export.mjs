#!/usr/bin/env node
// deck-export: contract gate, PDF and editable PPTX for a kc-deck deck.
//
//   node scripts/deck-export.mjs check  <deck.html>   gate only, writes nothing (the edit hook runs this)
//   node scripts/deck-export.mjs verify <deck.html>   gate + export/verify/slide-NN.png
//   node scripts/deck-export.mjs pdf    <deck.html>   verify, then export/<name>.pdf (A4 landscape)
//   node scripts/deck-export.mjs pptx   <deck.html>   verify + font check, then export/<name>.pptx
//
// Every command runs the same gate (scripts/deck-gate.js plus load errors and the 1920x1080
// size) and exits 1 without writing a PDF or PPTX when anything fails. There are no warnings.
// Setup (once, in the skill folder): npm ci && npm run setup
import { chromium } from 'playwright';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import JSZip from 'jszip'; // dom-to-pptx's own dependency, no extra install

const skill = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const GATE_JS = path.join(skill, 'scripts', 'deck-gate.js');
// The package's exports map hides dist/, so resolve the browser bundle by path.
const DOM_TO_PPTX_JS = path.join(skill, 'node_modules', 'dom-to-pptx', 'dist', 'dom-to-pptx.bundle.js');
const STILL = '*,*::before,*::after{transition:none!important;animation:none!important}';

const [cmd, deckArg] = process.argv.slice(2);
if (!['check', 'verify', 'pdf', 'pptx'].includes(cmd) || !deckArg) {
  console.error('usage: deck-export.mjs check|verify|pdf|pptx <deck.html>');
  process.exit(2);
}
const deck = path.resolve(deckArg);
await fs.access(deck);
const outDir = path.join(path.dirname(deck), 'export');
const name = path.basename(deck, path.extname(deck));

async function gate(page, loadErrors) {
  await page.addScriptTag({ path: GATE_JS });
  const issues = loadErrors.map((e) => ({ slide: 0, kind: 'load-error', el: 'page', detail: e }));
  const box = await page.evaluate(() => {
    const b = document.getElementById('deck')?.getBoundingClientRect();
    return b ? [Math.round(b.width), Math.round(b.height)] : null;
  });
  if (box && (box[0] !== 1920 || box[1] !== 1080))
    issues.push({ slide: 0, kind: 'deck-size', el: 'div#deck', detail: `${box.join('x')} at a 1920x1080 viewport` });
  issues.push(...await page.evaluate(() => deckGate.contract()));
  const n = await page.evaluate(() => deckGate.count());
  // a deck with no box or no navigation has no slide to measure or photograph
  const drawable = n && !issues.some((i) => /^(no-deck|deck-0x0|deck-size|deck-api)$/.test(i.kind));
  if (drawable) issues.push(...await page.evaluate(() => deckGate.run()));

  if (cmd !== 'check' && drawable) {
    const shots = path.join(outDir, 'verify');
    await fs.rm(shots, { recursive: true, force: true }); // stale slide-NN.png from a longer deck would mislead
    await fs.mkdir(shots, { recursive: true });
    for (let i = 0; i < n; i++) {
      await page.evaluate((k) => deckGate.show(k), i);
      await page.locator('#deck > section.slide').nth(i).screenshot({
        path: path.join(shots, `slide-${String(i + 1).padStart(2, '0')}.png`),
        animations: 'disabled',
      });
    }
    await page.evaluate(() => deckGate.show(0));
    console.log(`screenshots in ${shots}: open and look at every one`);
  }

  for (const it of issues) console.error(`${it.slide ? `slide ${it.slide}` : 'deck'} ${it.kind}: ${it.el} ${it.detail}`);
  console.log(`gate: ${n} slides, ${issues.length} issue(s)`);
  return issues.length === 0;
}

async function pdf(page) {
  const out = path.join(outDir, `${name}.pdf`);
  const slides = await page.locator('#deck > section.slide').count();
  // page.pdf() fires no beforeprint, and the deck's print layout hangs on it (contract §6)
  await page.emulateMedia({ media: 'print' });
  await page.evaluate(() => window.dispatchEvent(new Event('beforeprint')));
  await page.waitForFunction((n) => document.querySelectorAll('#deck > section.print-page').length === n, slides);
  const bytes = await page.pdf({ preferCSSPageSize: true, printBackground: true });
  await page.evaluate(() => window.dispatchEvent(new Event('afterprint')));
  await page.emulateMedia({ media: 'screen' });
  // the page tree root carries the total; a /Type /Page regex also counts nested /Pages nodes
  const counts = [...bytes.toString('latin1').matchAll(/\/Count\s+(\d+)/g)].map((m) => +m[1]);
  const pages = counts.length ? Math.max(...counts) : 0;
  if (pages !== slides) {
    console.error(`PDF FAIL: ${pages} pages for ${slides} slides; a slide spills or drops in print; no pdf written`);
    return false;
  }
  await fs.writeFile(out, bytes);
  console.log(`pdf: ${out} (${pages} pages, ${bytes.length} bytes)`);
  return true;
}

// PowerPoint's four embedded-font slots, classified the way dom-to-pptx does
const slot = (weight, style) => {
  const w = /bold/i.test(weight) ? 700 : parseInt(weight, 10) || 400;
  const it = /italic|oblique/i.test(style);
  return w >= 600 ? (it ? 'boldItalic' : 'bold') : it ? 'italic' : 'regular';
};

// sfnt table directory and the facts embedding depends on; null when the bytes are not TTF/OTF
function sfnt(b) {
  if (b.length < 12 || ![0x00010000, 0x74727565, 0x4f54544f].includes(b.readUInt32BE(0))) return null;
  const t = {};
  for (let i = 0, n = b.readUInt16BE(4); i < n; i++) t[b.toString('latin1', 12 + 16 * i, 16 + 16 * i)] = b.readUInt32BE(20 + 16 * i);
  const names = new Set();
  if (t.name !== undefined) {
    const o = t.name, str = o + b.readUInt16BE(o + 4);
    for (let i = 0, n = b.readUInt16BE(o + 2); i < n; i++) {
      const r = o + 6 + 12 * i, [plat, id, len, off] = [0, 6, 8, 10].map((k) => b.readUInt16BE(r + k));
      if (id !== 1 && id !== 16) continue; // family and typographic family
      const raw = Buffer.from(b.subarray(str + off, str + off + len));
      names.add((plat === 1 ? raw.toString('latin1') : raw.swap16().toString('utf16le')).toLowerCase());
    }
  }
  return { variable: 'fvar' in t, fsType: t['OS/2'] === undefined ? 0 : b.readUInt16BE(t['OS/2'] + 8), names };
}

// Every @font-face must reach PowerPoint as a static TTF/OTF, one rule per slot, and each role
// family must be among them at 400 and 700 (an installed face is not embedded). Refuses before export.
async function fontPlan(page) {
  const roles = await page.evaluate(() => ['heading', 'body', 'mono'].map((role) => [role,
    getComputedStyle(document.documentElement).getPropertyValue(`--deck-font-${role}`).split(',')[0].replace(/["']/g, '').trim()]));
  const rules = await page.evaluate(() => [...document.styleSheets].flatMap((s) => [...s.cssRules])
    .filter((r) => r instanceof CSSFontFaceRule)
    .map((r) => ({
      family: r.style.getPropertyValue('font-family').replace(/["']/g, '').trim(),
      weight: r.style.getPropertyValue('font-weight') || '400',
      style: r.style.getPropertyValue('font-style') || 'normal',
      src: r.style.getPropertyValue('src'),
      base: document.baseURI,
    })));
  const fonts = [], issues = [], seen = new Set();
  for (const r of rules) {
    const label = `@font-face ${r.family} ${r.weight} ${r.style}`;
    const bad = (detail) => issues.push({ slide: 0, kind: 'font-embed', el: label, detail });
    const key = `${r.family.toLowerCase()} ${slot(r.weight, r.style)}`;
    if (seen.has(key)) { bad(`a second rule for PowerPoint's ${slot(r.weight, r.style)} slot of ${r.family}; PowerPoint holds regular, bold, italic and bold italic only`); continue; }
    seen.add(key);
    const url = [...r.src.matchAll(/url\((['"]?)(.*?)\1\)/g)].map((m) => new URL(m[2], r.base))
      .find((u) => /\.(ttf|otf)$/i.test(u.pathname));
    if (!url) { bad('has no .ttf/.otf source; WOFF/WOFF2 and local() cannot be embedded in a PPTX, put a static TTF in fonts/'); continue; }
    if (url.protocol !== 'file:') { bad(`${url.href} is not a file of the deck folder`); continue; }
    const bytes = await fs.readFile(fileURLToPath(url)).catch(() => null);
    const f = bytes && sfnt(bytes);
    const file = path.basename(fileURLToPath(url));
    if (!f) bad(`${file} is missing or not a TrueType/OpenType file`);
    else if (f.variable) bad(`${file} is a variable font (fvar table); PowerPoint embeds static fonts only, use one static TTF per weight`);
    else if ((f.fsType & 0x000f) === 0x0002 || f.fsType & 0x0200) bad(`${file} forbids embedding (OS/2 fsType 0x${f.fsType.toString(16).padStart(4, '0')}); pick a font licensed for embedding`);
    else if (!f.names.has(r.family.toLowerCase())) bad(`${file} names its family ${[...f.names].join(' / ') || '(none)'}; PowerPoint finds an embedded font by that name, so the CSS family must match it`);
    else fonts.push({ name: r.family, url: url.href, weight: r.weight, style: r.style, slot: slot(r.weight, r.style) });
  }
  for (const [role, family] of roles) {
    for (const s of ['regular', 'bold']) {
      if (family && !seen.has(`${family.toLowerCase()} ${s}`)) issues.push({ slide: 0, kind: 'font-embed', el: `--deck-font-${role}`,
        detail: `${family} has no @font-face for PowerPoint's ${s} slot; an installed face is not embedded, declare its static TTF` });
    }
  }
  return { fonts, issues };
}

// Reads the written package back: each planned family and slot must sit in presentation.xml's
// embeddedFontLst and point, through the presentation rels, at a non-empty ppt/fonts/*.fntdata.
async function embeddedIssues(bytes, fonts) {
  const zip = await JSZip.loadAsync(bytes);
  const xml = (await zip.file('ppt/presentation.xml')?.async('string')) ?? '';
  const rels = (await zip.file('ppt/_rels/presentation.xml.rels')?.async('string')) ?? '';
  const target = {};
  for (const [rel] of rels.matchAll(/<Relationship\b[^>]*>/g)) {
    const id = rel.match(/\bId="([^"]+)"/)?.[1], to = rel.match(/\bTarget="([^"]+)"/)?.[1];
    if (id && to) target[id] = to;
  }
  const have = new Set();
  for (const [, body] of xml.matchAll(/<p:embeddedFont>([\s\S]*?)<\/p:embeddedFont>/g)) {
    const face = body.match(/typeface="([^"]+)"/)?.[1]?.toLowerCase();
    for (const [, s, id] of body.matchAll(/<p:(regular|bold|italic|boldItalic)\b[^>]*r:id="([^"]+)"/g)) {
      const part = target[id] && zip.file(path.posix.join('ppt', target[id]));
      if (part && /\.fntdata$/.test(target[id]) && (await part.async('uint8array')).length) have.add(`${face} ${s}`);
    }
  }
  return fonts.filter((f) => !have.has(`${f.name.toLowerCase()} ${f.slot}`)).map((f) => ({
    slide: 0, kind: 'font-embed', el: `@font-face ${f.name} ${f.weight} ${f.style}`,
    detail: `is not embedded in the pptx (no ${f.slot} entry with a fntdata part)`,
  }));
}

async function pptx(page, loadErrors) {
  const out = path.join(outDir, `${name}.pptx`);
  const plan = await fontPlan(page);
  const refuse = (issues, why) => {
    for (const it of issues) console.error(`deck ${it.kind}: ${it.el} ${it.detail}`);
    console.error(`PPTX FAIL: ${why}; no pptx written`);
    return false;
  };
  if (plan.issues.length) return refuse(plan.issues, 'a font cannot be embedded');
  const logged = loadErrors.length;
  await page.addScriptTag({ path: DOM_TO_PPTX_JS });
  const b64 = await page.evaluate(async (fonts) => {
    const slides = [...document.querySelectorAll('#deck > section.slide')];
    // chrome inside a slide (the cover's key hints) must not become an undeletable shape
    document.querySelectorAll('#deck [data-export="skip"]').forEach((e) => { e.style.display = 'none'; });
    for (const s of slides) {
      s.classList.add('on'); // dom-to-pptx drops opacity:0, and every slide but .on is
      s.querySelectorAll('.notes').forEach((n) => n.setAttribute('data-pptx-notes', ''));
    }
    const blob = await domToPptx.exportToPptx(slides, {
      skipDownload: true,
      // LAYOUT_WIDE is 13.333in in PowerPoint but dom-to-pptx scales to 13.3in, leaving a
      // hairline strip; the same size given explicitly fills the slide exactly (1px = 0.5pt).
      width: 13.333,
      height: 7.5,
      // inline <svg> goes in as an SVG picture with a PNG fallback (PowerPoint: Convert to Shape)
      svgAsVector: true,
      // the planned list, not auto-detection: that embeds only families a slide uses and takes
      // the first url() of a src, often a WOFF2 next to the TTF
      autoEmbedFonts: false,
      fonts: fonts.map(({ name, url, weight, style }) => ({ name, url, weight, style })),
    });
    const buf = new Uint8Array(await blob.arrayBuffer());
    let s = '';
    for (let i = 0; i < buf.length; i += 0x8000) s += String.fromCharCode(...buf.subarray(i, i + 0x8000));
    return btoa(s);
  }, plan.fonts);
  const bytes = Buffer.from(b64, 'base64');
  const missing = await embeddedIssues(bytes, plan.fonts);
  if (missing.length) {
    for (const e of loadErrors.slice(logged)) console.error(`  dom-to-pptx: ${e}`);
    return refuse(missing, 'a font did not embed');
  }
  await fs.writeFile(out, bytes);
  console.log(`pptx: ${out} (${bytes.length} bytes, ${plan.fonts.length} font face(s) embedded)`);
  return true;
}

// file:// pages need this flag so canvas reads of local photos/ are not tainted
const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
try {
  const ctx = await browser.newContext({
    viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1,
    colorScheme: 'light', reducedMotion: 'reduce', // the export is the light deck, always
  });
  const page = await ctx.newPage();
  const loadErrors = [];
  page.on('pageerror', (e) => loadErrors.push(`script error: ${e.message}`));
  page.on('console', (m) => { if (m.type() === 'error') loadErrors.push(`console: ${m.text()}`); });
  page.on('requestfailed', (r) => loadErrors.push(`failed to load ${r.url()}: ${r.failure()?.errorText}`));
  await page.goto(`${pathToFileURL(deck).href}?all`, { waitUntil: 'load' });
  await page.addStyleTag({ content: STILL });
  await page.evaluate(() => document.fonts.ready);
  if (cmd !== 'check') await fs.mkdir(outDir, { recursive: true });

  let ok = await gate(page, loadErrors);
  if (!ok) console.error(`GATE FAIL: fix the issues above${['check', 'verify'].includes(cmd) ? '' : `; no ${cmd} written`}`);
  else if (cmd === 'pdf') ok = await pdf(page);
  else if (cmd === 'pptx') ok = await pptx(page, loadErrors);
  process.exitCode = ok ? 0 : 1;
} finally {
  await browser.close();
}
