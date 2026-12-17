/*
 * deck-gate.js: the contract and overflow gate for a kc-deck deck (references/deck-contract.md).
 * deck-export.mjs injects it on every path; it can also be pasted into DevTools.
 * It defines window.deckGate:
 *
 *   deckGate.count()          -> number of section.slide that are direct children of #deck
 *   deckGate.show(i)          -> make slide i (0-based) the shown slide, through window.__deck
 *   await deckGate.contract() -> deck-level issues (§1-§5, §8, placeholders)
 *   deckGate.check(i)         -> slide issues: overflow, small text, PPTX refusals (§7)
 *   deckGate.run()            -> check() for every slide
 *
 * An issue is { slide, kind, el, detail }; slide 0 means the whole deck. Any issue refuses:
 * there are no warnings. Mark intentional overlap (text on a panel it sits on) with
 * data-overlap-ok. Speaker notes (.notes) and chrome ([data-export="skip"]) are not checked.
 *
 * The gate does not replace looking: screenshot every slide and inspect each image.
 */
(() => {
  const MIN_PX = 24; // the design's note size, its floor for every exported text at 1920x1080
  const TOL = 1; // px of sub-pixel slack
  // Structural names live outside the brand pack (§8); a pack that sets them changes geometry.
  const STRUCTURAL = /^--(design-w|design-h|print-zoom|bar|e|k|t-[\w-]+|r-accent-[\w-]+)$/;

  const deckEl = () => document.getElementById('deck');
  const slides = () => [...(deckEl()?.querySelectorAll(':scope > section.slide') ?? [])];

  const label = (el) => {
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    if (el.classList?.length) s += '.' + [...el.classList].join('.');
    const t = (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40);
    return t ? `${s} "${t}"` : s;
  };

  const visible = (el) => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return false;
    const b = el.getBoundingClientRect();
    return b.width > 0 && b.height > 0;
  };
  const skipped = (el) => el.closest('.notes, [data-export="skip"]');

  const hasPaint = (el) => {
    const cs = getComputedStyle(el);
    const bg = cs.backgroundColor;
    const bgVisible = bg && bg !== 'transparent' && !/rgba\(.*,\s*0\)$/.test(bg);
    const border = ['Top', 'Right', 'Bottom', 'Left'].some(
      (s) => parseFloat(cs[`border${s}Width`]) > 0 && cs[`border${s}Style`] !== 'none'
    );
    return bgVisible || cs.backgroundImage !== 'none' || border ||
      /^(IMG|SVG|CANVAS|VIDEO|TABLE)$/i.test(el.tagName);
  };

  function show(i) {
    const all = slides();
    if (window.__deck) window.__deck.go(window.__deck.at(i));
    else all.forEach((s, k) => s.classList.toggle('on', k === i));
    // finish entrance animations so boxes sit at their final position
    all[i]?.querySelectorAll('*').forEach((e) => e.getAnimations?.().forEach((a) => {
      try { a.finish(); } catch { /* infinite animation */ }
    }));
    return all[i];
  }

  // ── §7: constructions dom-to-pptx cannot carry as shapes. Fix by another construction.
  function exportIssues(e, add) {
    if (e.closest('table') && e.tagName !== 'TABLE') return; // a table exports as a native table
    if (e.closest('svg') && e.tagName.toLowerCase() !== 'svg') return; // an svg exports as one picture
    const cs = getComputedStyle(e);
    if (cs.backgroundImage !== 'none') {
      if (/gradient\(/.test(cs.backgroundImage)) add('pptx-gradient', e, cs.backgroundImage.slice(0, 60));
      else if (e.tagName !== 'IMG') add('pptx-bg-image', e, 'background-image on an element; use a real <img>');
    }
    const radii = ['TopLeft', 'TopRight', 'BottomRight', 'BottomLeft'].map((c) => cs[`border${c}Radius`]);
    if (new Set(radii).size > 1) add('pptx-radius', e, `asymmetric border-radius ${radii.join(' ')}`);
    const sides = ['Top', 'Right', 'Bottom', 'Left'].filter(
      (s) => parseFloat(cs[`border${s}Width`]) > 0 && cs[`border${s}Style`] !== 'none');
    if (sides.length === 2 || sides.length === 3) add('pptx-border', e, `border on ${sides.join('+')} only`);
    if (sides.length === 1 && radii.some((r) => parseFloat(r) > 0))
      add('pptx-border', e, `one-sided border (${sides[0]}) with radius ${radii[0]}`);
    for (const p of ['::before', '::after']) {
      const c = getComputedStyle(e, p).content;
      if (c && c !== 'none' && c !== 'normal') add('pptx-pseudo', e, `${p} content ${c.slice(0, 30)}`);
    }
    for (const prop of ['color', 'backgroundColor', 'borderTopColor', 'borderRightColor',
      'borderBottomColor', 'borderLeftColor']) {
      if (!/^rgba?\(/.test(cs[prop])) add('pptx-color', e, `${prop} computes to ${cs[prop].slice(0, 40)}`);
    }
    if (e.tagName.toLowerCase() === 'svg' && cs.position === 'absolute')
      add('pptx-svg-absolute', e, 'position:absolute svg; place it in flow');
  }

  // The largest amount a line in e's subtree sticks out of its line box: half of (the font's
  // ascent + descent minus line-height), read from the font in use, 0 when lines are taller.
  const meter = document.createElement('canvas').getContext('2d');
  function halfLeading(e) {
    let most = 0;
    for (const n of [e, ...e.querySelectorAll('*')]) {
      const c = getComputedStyle(n);
      const lh = parseFloat(c.lineHeight); // NaN for 'normal', which never overflows
      if (!(lh > 0)) continue;
      meter.font = c.font || `${c.fontStyle} ${c.fontWeight} ${c.fontSize} ${c.fontFamily}`;
      const m = meter.measureText('Hg');
      most = Math.max(most, (m.fontBoundingBoxAscent + m.fontBoundingBoxDescent - lh) / 2);
    }
    return most;
  }

  function check(i) {
    const slide = show(i);
    const n = i + 1;
    const issues = [];
    const add = (kind, el, detail) => issues.push({ slide: n, kind, el: label(el), detail });
    const r = slide.getBoundingClientRect();
    const scale = r.width / 1920 || 1; // geometry is compared in design px

    const els = [...slide.querySelectorAll('*')].filter((e) => !skipped(e) && visible(e));

    for (const e of [slide, ...els]) {
      const b = e.getBoundingClientRect();
      if (e !== slide && (b.left < r.left - TOL || b.top < r.top - TOL ||
          b.right > r.right + TOL || b.bottom > r.bottom + TOL)) {
        add('outside-slide', e, `box ${Math.round((b.left - r.left) / scale)},${Math.round((b.top - r.top) / scale)} ` +
          `${Math.round(b.width / scale)}x${Math.round(b.height / scale)}`);
      }
      // Type set tighter than its font's own ascent + descent (line-height < 1 on display type)
      // overflows its box by half the difference; a visible-overflow box may do exactly that,
      // measured from the font in use (sideways: .15em of side bearing). A spilled line or
      // child is a whole line-height and still refuses; a cut box allows nothing.
      const cs = getComputedStyle(e);
      const visibleY = cs.overflowY === 'visible', visibleX = cs.overflowX === 'visible';
      const overY = e.scrollHeight - e.clientHeight, overX = e.scrollWidth - e.clientWidth;
      if (e.clientHeight > 0 && (overY > (visibleY ? Math.max(TOL, halfLeading(e) + TOL) : TOL) ||
          overX > (visibleX ? Math.max(TOL, 0.15 * parseFloat(cs.fontSize)) : TOL))) {
        add('clipped', e, `scroll ${e.scrollWidth}x${e.scrollHeight} > client ${e.clientWidth}x${e.clientHeight}`);
      }
      exportIssues(e, add);
    }

    // text blocks: nearest non-inline ancestor of each non-empty text node
    const textBlocks = new Set();
    const walker = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
    for (let t = walker.nextNode(); t; t = walker.nextNode()) {
      if (!t.textContent.trim()) continue;
      const p = t.parentElement;
      if (!p || skipped(p) || p.closest('svg') || !visible(p)) continue;
      const px = parseFloat(getComputedStyle(p).fontSize);
      if (px < MIN_PX) add('small-text', p, `${px}px < ${MIN_PX}px`);
      let blk = p;
      while (blk !== slide && getComputedStyle(blk).display.startsWith('inline')) blk = blk.parentElement;
      if (blk !== slide) textBlocks.add(blk);
    }

    // panels: painted boxes that are not slide-sized backgrounds
    const slideArea = r.width * r.height;
    const boxes = [...new Set([...textBlocks, ...els.filter(hasPaint)])].filter((e) => {
      if (e.closest('[data-overlap-ok]')) return false;
      const b = e.getBoundingClientRect();
      return b.width * b.height < 0.9 * slideArea;
    });
    for (let a = 0; a < boxes.length; a++) {
      for (let c = a + 1; c < boxes.length; c++) {
        const A = boxes[a], C = boxes[c];
        if (A.contains(C) || C.contains(A)) continue;
        const p = A.getBoundingClientRect(), q = C.getBoundingClientRect();
        const w = Math.min(p.right, q.right) - Math.max(p.left, q.left);
        const h = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
        if (w > 2 * scale && h > 2 * scale) add('overlap', A, `with ${label(C)} (${Math.round(w / scale)}x${Math.round(h / scale)})`);
      }
    }
    return issues;
  }

  function run() {
    const all = slides();
    const shown = all.findIndex((s) => s.classList.contains('on'));
    const issues = all.flatMap((_, i) => check(i));
    if (all.length) show(Math.max(0, shown));
    return issues;
  }

  // Every declaration in a stylesheet text, as [selector-or-at-rule, property] pairs.
  function declarations(text) {
    const sheet = new CSSStyleSheet();
    sheet.replaceSync(text);
    const out = [];
    const walk = (rules) => {
      for (const rule of rules) {
        if (rule instanceof CSSStyleRule || rule instanceof CSSFontFaceRule) {
          const at = rule instanceof CSSFontFaceRule ? '@font-face' : rule.selectorText;
          for (let k = 0; k < rule.style.length; k++) out.push([at, rule.style[k]]);
          if (rule.cssRules?.length) walk(rule.cssRules); // nested rules
        } else if (rule.cssRules) {
          out.push([`@${rule.constructor.name}`, null]);
          walk(rule.cssRules);
        } else out.push([`@${rule.constructor.name}`, null]);
      }
    };
    walk(sheet.cssRules);
    return out;
  }

  // Is the first family of a stack a real, loaded face? Width against two different
  // fallbacks: a missing family measures exactly as the fallback (computed font-family
  // and document.fonts.check() both say yes for a family that resolved to nothing).
  // One difference is proof; a mono face can match the monospace fallback's width exactly.
  async function fontResolves(family, weight) {
    try { await document.fonts.load(`${weight} 40px "${family}"`); } catch { /* reported as status error */ }
    const ctx = document.createElement('canvas').getContext('2d');
    const probe = 'mmmmmmmmmlli1WQ@#%&ÆgjpqyAV';
    return ['monospace', 'serif'].some((fb) => {
      ctx.font = `${weight} 40px ${fb}`;
      const base = ctx.measureText(probe).width;
      ctx.font = `${weight} 40px "${family}", ${fb}`;
      return ctx.measureText(probe).width !== base;
    });
  }

  async function contract() {
    const issues = [];
    const add = (kind, el, detail) => issues.push({ slide: 0, kind, el, detail });

    // §1 geometry
    const d = deckEl();
    if (!d) { add('no-deck', 'div#deck', 'missing'); return issues; }
    const stage = document.getElementById('stage');
    if (!stage || !stage.contains(d)) add('stage', 'main#stage', '#deck must sit inside #stage');
    const b = d.getBoundingClientRect();
    if (b.width < 1 || b.height < 1) add('deck-0x0', 'div#deck', `renders ${b.width}x${b.height}`);
    else if (Math.abs(b.width / b.height - 16 / 9) > 0.01)
      add('deck-ratio', 'div#deck', `renders ${Math.round(b.width)}x${Math.round(b.height)}, not 16:9`);
    if (document.querySelector('link[rel~="stylesheet"]')) add('external-css', 'link', 'tokens and styles are inlined');

    // §2 slides are direct children of #deck
    const direct = slides();
    if (!direct.length) add('no-slides', 'div#deck', 'no section.slide child');
    for (const s of document.querySelectorAll('section.slide'))
      if (!direct.includes(s)) add('slide-not-child', label(s), 'a slide must be a direct child of #deck');

    // §3 navigation API
    const api = window.__deck;
    const keys = ['steps', 'slides', 'go', 'at', 'jump'];
    if (!api || keys.some((k) => !(k in api))) add('deck-api', 'window.__deck', `needs ${keys.join(', ')}`);
    else if (api.slides !== direct.length) add('deck-api', 'window.__deck', `slides ${api.slides} != ${direct.length}`);

    // §4 notes are real, hidden elements
    for (const n of document.querySelectorAll('.notes'))
      if (getComputedStyle(n).display !== 'none' && !document.body.classList.contains('notes-on'))
        add('notes-visible', label(n), '.notes must be display:none');

    // §8 brand pack block
    const css = [...document.querySelectorAll('style')].map((s) => s.textContent).join('\n');
    if (/@import\b/.test(css)) add('external-css', '@import', 'tokens and styles are inlined');
    const nb = css.split('BRAND PACK · BEGIN').length - 1, ne = css.split('BRAND PACK · END').length - 1;
    if (nb !== 1 || ne !== 1) add('pack-markers', '<style>', `${nb} BEGIN / ${ne} END markers, need exactly one each`);
    else {
      const from = css.indexOf('*/', css.indexOf('BRAND PACK · BEGIN')) + 2;
      const to = css.lastIndexOf('/*', css.indexOf('BRAND PACK · END'));
      const block = css.slice(from, to), outside = css.slice(0, from) + css.slice(to);
      const inside = new Set();
      for (const [at, prop] of declarations(block)) {
        if (prop === null) {
          if (!/^@CSS(Media|Supports|Layer\w*)Rule$/.test(at)) add('pack-rule', at, 'the pack holds only custom properties, color-scheme and @font-face');
        } else if (at === '@font-face') continue;
        else if (STRUCTURAL.test(prop)) add('pack-geometry', prop, `set in the brand pack (${at}); structural vars stay outside it`);
        else if (prop.startsWith('--')) inside.add(prop);
        else if (prop !== 'color-scheme') add('pack-property', prop, `set in the brand pack (${at}); only custom properties and color-scheme`);
      }
      for (const [at, prop] of declarations(outside))
        if (prop && inside.has(prop)) add('pack-shadowed', prop, `declared again outside the pack (${at}): the pack value is a silent no-op`);
      for (const el of document.querySelectorAll('[style]'))
        for (let k = 0; k < el.style.length; k++)
          if (inside.has(el.style[k])) add('pack-shadowed', el.style[k], `declared again inline on ${label(el)}`);
    }

    // §5 one real face per role, loaded before anything is measured
    const root = getComputedStyle(document.documentElement);
    for (const role of ['--deck-font-heading', '--deck-font-body', '--deck-font-mono']) {
      const stack = root.getPropertyValue(role).trim();
      const family = stack.split(',')[0].trim().replace(/^["']|["']$/g, '');
      if (!family) { add('font-missing', role, 'not set'); continue; }
      if (/^(serif|sans-serif|monospace|cursive|fantasy|system-ui|ui-[\w-]+)$/.test(family)) {
        add('font-missing', role, `"${family}" is a generic family, not a face`); continue;
      }
      for (const w of [400, 700])
        if (!(await fontResolves(family, w))) add('font-missing', role, `"${family}" ${w} does not resolve; ship the face or install it, never fall back`);
    }
    for (const f of document.fonts)
      if (f.status === 'error') add('font-missing', `@font-face ${f.family} ${f.weight}`, 'failed to load');

    // placeholders left from the starter
    if (!document.title.trim()) add('placeholder', 'title', 'empty <title>');
    for (const el of document.querySelectorAll('[data-placeholder]'))
      add('placeholder', label(el), 'replace the text and drop data-placeholder');
    return issues;
  }

  window.deckGate = { count: () => slides().length, show, check, run, contract };
})();
