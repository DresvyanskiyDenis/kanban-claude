# Libraries for landing pages and video renders

Seven open-source libraries for the designer's pages and videos. Checked 2026-11-13 against npm, the repos, the CDN files and current docs. Nothing here was run; each recipe says whether it comes from the owner's notes or from docs.

Status tags used below:

- **[note]** a recipe from the owner's notes ("toolchain note"), source-read there but not yet run. Re-checked against current stable where stated.
- **[skill]** from the HyperFrames skill (`<user skills>/hyperframes/references/runtimes.md`, `sound.md`, `types/3d.md`).
- **[docs]** from the library's current docs or its published bundle, not tested here.

## Decision table

| Job | Page: use | Video: use | Why not the others |
| --- | --- | --- | --- |
| Button and card micro-interactions | CSS `transition`/`:hover` first. Needs JS or springs: Motion (`hover()`, `press()`, or `motion.button` in React) | Not applicable; scripted in the scene timeline | anime.js has no hover or press helpers (it has `createDraggable`). react-spring only if the app is already React and the team wants its spring feel |
| Page and scroll transitions | Navigation: native CSS view transitions. Scroll reveal and scroll-linked: Motion `inView()` and `scroll()`. React route changes: Motion `AnimatePresence` | Scene cuts: registry transitions (`cinematic-zoom`, `beat-freeze-cut`) or GSAP | anime.js `onScroll` works but Motion's scroll can run on the browser's scroll timeline. react-spring has no scroll or presence layer worth using |
| Scripted multi-element timeline | Motion `animate([...sequence])` | **GSAP** (HyperFrames native). anime.js only to reuse existing anime code | On a page the two are close; Motion is the default because it also covers gestures and scroll. anime.js `createTimeline` is the pick when the project already ships anime.js or needs its SVG, text-split and stagger helpers |
| Spring and gesture UI in React | Motion (`motion/react`: drag, layout, springs) | Not applicable (HyperFrames is not React) | react-spring wins only for imperative spring values, `useTransition` lists, or react-three-fiber (`@react-spring/three`) |
| Particles, confetti | tsParticles (`@tsparticles/confetti` for a burst, slim bundle for a background) | **Registry `confetti`** or a seeded function of t in GSAP or canvas | tsParticles cannot be seeked (see its section); p5 for 200 dots is 308 KB gz of overkill |
| Generative and creative-coding visuals | Plain canvas or CSS if simple; p5 only when the sketch needs its API | Registry first (`aurora`, `blob`, shader blocks). Then p5 with `noLoop()` + `redraw()` | p5 is the heaviest page cost in this list and is LGPL |
| 2D physics | Matter.js | Matter.js pre-baked into arrays | For one object falling and bouncing, an ease in the timeline is enough; Matter earns its weight with many colliding bodies |
| Sound effects and music beds | Small pre-rendered audio files; Tone.js only if the sound must be synthesised live | **`media-use`** (`sfx` bundled offline, `bgm` catalog). Tone.js only on the owner's explicit ask, as an offline-rendered WAV | Tone is a synthesis engine, not an asset library, and `sound.md` says not to write music or synthesised tones in code |

Defaults where libraries overlap: **Motion** is the page default (one install for gestures, scroll, sequences, springs). **anime.js** wins when a non-GSAP runtime with a native HyperFrames adapter is needed, or for SVG drawing and text splitting without a build step. **react-spring** is the exception. In a video, **GSAP is first**.

## Do not combine

- Two libraries animating the same property of the same element: Motion and anime.js (or GSAP) both write `transform`, so they overwrite each other. Split by element or by property. HyperFrames already forbids two timelines on one property (`runtimes.md`).
- Motion and react-spring in one React tree: both own an element's animated style. Pick one per component tree.
- tsParticles and p5 as two full-screen canvases on one landing page: two main-thread loops for one background. Pick one.
- Any library's own render loop inside a HyperFrames composition (Matter `Runner`, live tsParticles, p5 `loop()`, a Motion animation left playing). One clock only: the seek time.
- Tone.js live playback inside a render: it is not captured. Render offline to a file.
- A CDN script in a composition you intend to keep: rule 4 bans network fetches. HyperFrames' own templates load GSAP from a pinned jsDelivr URL, but the dotLottie setup vendors files into `lib/` (`runtimes.md`). Vendor every library into the project's `lib/` for a render, and pin exact versions on a page too.

## The constraint that sorts every library for video

HyperFrames renders by seeking to a time and capturing, and frames render out of order (`types/3d.md`). The contract forbids `Date.now()`, unseeded `Math.random()`, timers, `repeat: -1`, and network fetches (`SKILL.md` rules 1-4). So "can step with a fixed delta" is not enough; the question is whether the state at time t can be reached without having drawn t-1.

- **Time-addressable (set t, get the frame):** anime.js (native adapter), Motion (`animation.time = t`), p5 (`draw` written as a pure function of t).
- **Incremental (state depends on the previous step):** Matter.js, react-spring, tsParticles. Simulate once at load into arrays behind `window.__hf.buildReady`, then look up the state at t (`types/3d.md`). tsParticles draws to its own canvas and leaves nothing to look up, so for video it is effectively a no.
- **Not a visual at all:** Tone.js. Its output reaches a render only as a rendered WAV file.

HyperFrames' native runtimes are GSAP, CSS `@keyframes`, WAAPI, Lottie and anime.js v4; everything else goes through the `hf-seek` listener (`runtimes.md`). Before hand-building any named visual, search the registry (`npx hyperframes catalog --query "<effect>" --json`, ~450 blocks). It already has `confetti`, `code-particle-assemble`, `aurora`, `blob`, `grain-overlay` and scene blocks with bundled SFX.

---

## Motion

**What it is.** Animation library for JavaScript, React and Vue (formerly Framer Motion; `framer-motion` now ships the same version and the README says to import from `motion/react`). Hybrid engine: transform and opacity run on the browser's native animation API, everything else in JS. Good at: gesture animations (hover, press, drag), scroll-linked and in-view effects, springs, sequences, React layout and presence transitions. Wrong tool for: video renders (not a HyperFrames runtime), frame-by-frame generative art, physics with collisions.

**Facts.**

- Version 14.14.0 (npm, 2026-11-13). The owner's note listed Motion twice; it is one library: the repo is `motiondivision/motion`.
- Licence: MIT. **Paid tier: Motion+** (Cursor, Ticker, AnimateNumber, Carousel, Motion UI source). The free package excludes these; docs pages that import from `motion-plus` are paid and must not be used. Motion+ is a one-time per-developer licence (structured data lists $399) or an annual per-seat team plan. Nothing here needs it.
- Free extras (optional, not installed): `npx motion-ai` (MIT `/motion` agent skill) and the docs MCP `https://mcp.motion.dev`.
- Size: measured `dist/motion.js` UMD is 192 KB minified, about 65 KB gzipped (everything). Vendor-quoted tree-shaken npm figures: mini `animate` 2.5 KB, hybrid `animate` 18 KB (old upgrade-guide numbers), React `motion` component 34 to 43 KB (docs disagree), `LazyMotion` 5 to 6 KB. For a plain page, the UMD is the cost to expect.
- Framework: vanilla (`motion`), React (`motion/react`), Vue (`motion-v`). React is a peer dependency of the package but not needed for vanilla use.
- No build step: `<script src="https://cdn.jsdelivr.net/npm/motion@14.14.0/dist/motion.js"></script>` then `const { animate, hover, press, inView, scroll } = Motion;` (global named in the bundle header; the docs show `@latest`, pin it). The `+esm` URL also works but jsDelivr generates it on the fly, so prefer the static file.

**Web page: best jobs.**

1. Hover and press feedback on buttons and cards.
2. Scroll reveals (`inView`) and scroll-linked progress (`scroll`).
3. React: shared layout, `AnimatePresence` exit and route transitions, drag.

Main snippet, vanilla (API from the current docs: `hover` takes a callback that may return a cleanup, `animate` accepts `type: "spring"`, hybrid `animate` animates `y` and `scale` independently):

```html
<script src="https://cdn.jsdelivr.net/npm/motion@14.14.0/dist/motion.js"></script>
<script>
  const { animate, hover, inView } = Motion;
  const spring = { type: "spring", stiffness: 300, damping: 20 };
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (!reduce) {
    hover(".card", (el) => {
      animate(el, { y: -6, scale: 1.02 }, spring);
      return () => animate(el, { y: 0, scale: 1 }, spring);
    });
    inView(".reveal", (el) => {
      animate(el, { opacity: [0, 1], y: [24, 0] }, { duration: 0.6 });
    });
  }
</script>
```

React equivalent: `<motion.div whileHover={{ y: -6, scale: 1.02 }} whileTap={{ scale: 0.98 }} />`; `<AnimatePresence>` around a child with a changing `key` and an `exit` prop for route-style transitions. Cross-page navigation on a static site needs no library: `@view-transition { navigation: auto; }` in the CSS of both pages. Browser support not verified here (check caniuse); it falls back to a normal navigation.

**Video render.** Not a native runtime, so GSAP is the default and Motion is only for a snippet that already exists.

- Recipe **[docs, not tested here]**: Motion's animation controls expose a settable `time` (docs: "Setting the time seeks the animation"), plus `duration`, `pause()`, `play()`. Create the animation, pause it, and set `time` from the seek event:

```js
const a = animate("#title", { opacity: [0, 1], y: [24, 0] }, { duration: 0.6 });
a.pause();
window.addEventListener("hf-seek", (e) => {
  a.time = Math.min(a.duration, Math.max(0, e.detail.time - 1.2)); // 1.2 = scene offset, seconds
});
```

  A sequence (`animate([["nav", { opacity: 1 }], ["li", { x: 100 }, { at: 0.5 }]])`) returns the same controls. Motion times are seconds (anime.js is milliseconds).
- Limits: the engine also runs its own rAF loop. Do not leave an animation playing; pause every one. Whether HyperFrames' WAAPI adapter also picks up Motion's native animations, so that they are double-driven, is unknown; test one scene with snapshots before trusting it. The 14.14.0 bundle contains `MotionGlobalConfig.useManualTiming` (a manual clock via `frameData.timestamp`), which I only saw in the minified file, not in the docs: do not depend on it.

**Accessibility and performance.** React: wrap the app in `<MotionConfig reducedMotion="user">`. The default is `"never"`, so Motion ignores the user's setting unless you set it; with `"user"`, transform and layout animations are disabled while opacity and colour animations stay. Vanilla has no equivalent in the docs I read: gate with `matchMedia` as above. Stay on transform and opacity for the native, off-main-thread path. `layout` animations and animating width/height cost main-thread layout.

---

## anime.js

**What it is.** Vanilla JavaScript animation engine for CSS properties, SVG, DOM attributes and plain objects, with timelines, stagger, scroll sync, draggable, text splitting and springs. Good at: staggered sequences, SVG line drawing and morphing, scroll-synced timelines without a framework. Wrong tool for: React-idiomatic UI state (no component layer, no layout or presence animation), physics.

**Facts.**

- Version 4.5.0 (npm). A `5.0.0-beta.3` sits on the `beta` tag: do not use it.
- Licence: MIT, free, funded by GitHub Sponsors. No paid tier.
- **v4 is a breaking rewrite.** Most examples and most model memory are v3. Do not write `anime({ targets: ... })` or `anime.timeline()`. v4: named imports, `animate(targets, params)`, `createTimeline()`, `ease` not `easing` (`'outQuad'` not `'easeOutQuad'`), `on`-prefixed callbacks, `loop` counts repeats, `utils.*` helpers, springs via `createSpring`. Migration guide: https://github.com/juliangarnier/anime/wiki/Migrating-from-v3-to-v4.
- Size: measured UMD bundle 118 KB minified, 41 KB gzipped (full library). Subpath imports (`animejs/animation`, `animejs/text`, `animejs/utils`) give smaller builds under a bundler; not measured.
- Vanilla only, no build step: `<script src="https://cdn.jsdelivr.net/npm/animejs@4.5.0/dist/bundles/anime.umd.min.js"></script>` then `const { animate, createTimeline, stagger } = anime;`. ESM: `https://cdn.jsdelivr.net/npm/animejs/+esm` (pin the version).

**Web page: best jobs.**

1. A scripted hero timeline of several elements (`createTimeline`).
2. Staggered list or grid reveals; SVG draw-on and morph.
3. Scroll-synced animation (`autoplay: onScroll({ sync: true, ... })`).

Main snippet (API verified against the v4 docs):

```html
<script src="https://cdn.jsdelivr.net/npm/animejs@4.5.0/dist/bundles/anime.umd.min.js"></script>
<script>
  const { createTimeline, createScope } = anime;
  createScope({ mediaQueries: { reduce: "(prefers-reduced-motion: reduce)" } }).add((self) => {
    const d = self.matches.reduce ? 0 : 600;
    createTimeline({ defaults: { duration: d, ease: "outQuad" } })
      .add(".hero h1", { opacity: [0, 1], y: [24, 0] })
      .add(".hero p", { opacity: [0, 1], y: [24, 0] }, "-=300")
      .add(".cta", { opacity: [0, 1], scale: [0.9, 1] }, "-=200");
  });
</script>
```

**Video render.** Deterministic, and the one non-GSAP library with a native HyperFrames adapter.

- Recipe **[skill] and toolchain note [note], not run here**: build the timeline or animation with `autoplay: false` and push it to `window.__hfAnime`; HyperFrames seeks it. Times are milliseconds.

```js
const tl = createTimeline({ autoplay: false, defaults: { ease: "outQuad" } })
  .add("#title", { opacity: [0, 1], y: [24, 0], duration: 600 });
(window.__hfAnime = window.__hfAnime || []).push(tl);
```

- For manual seeking in your own code, `timeline.seek(ms)` is documented **[docs]**; its page does not say whether callbacks and DOM writes happen synchronously.
- Randomness: use a seeded generator. Docs: `utils.createSeededRandom(seed)`. The skill writes `anime.createSeededRandom`; both names exist in the 4.5.0 UMD bundle. Never `Math.random()`.
- Unverified: whether an anime-only scene still needs a registered GSAP timeline or `data-no-timeline` (toolchain note: a root with no timeline waits 45 s per render unless `data-no-timeline` is set). Run `npx hyperframes check --json` on the first scene.

**Accessibility and performance.** `createScope` with a reduced-motion media query (above) is the per-scope switch. Animations run on the main thread via requestAnimationFrame and pause when the tab is hidden (`engine.pauseOnDocumentHidden`, default true). Keep stagger counts modest on mobile.

---

## react-spring

**What it is.** Spring-physics animation hooks for React (`useSpring`, `useTransition`, `useTrail`), with targets for DOM, react-three-fiber and others. Good at: interruptible, natural-feeling UI motion where values retarget mid-flight; animated lists that mount and unmount. Wrong tool for: anything outside React, scroll or gesture work (Motion has more built in), video.

**Facts.**

- Install `@react-spring/web` 10.1.2. The meta package `react-spring` is a separate number (10.0.4); an `11.0.0-beta` line exists on the repo's `next` branch, and the docs search results come from that branch. Do not use features only documented there.
- Licence: MIT, no paid tier.
- Size: not measured as one bundle; the minified `dist` files of `web`, `core` and `shared` sum to roughly 50 KB.
- Framework: React only (peer `react` 16.8 to 19), bundler required. For plain HTML use Motion or anime.js.

**Web page: best job.** Spring-driven UI state in a React app: toggles, cards that follow state, list enter and exit (`useTransition`). Snippet, from the README:

```jsx
import { animated, useSpring } from "@react-spring/web";

const FadeIn = ({ isVisible, children }) => {
  const styles = useSpring({
    opacity: isVisible ? 1 : 0,
    y: isVisible ? 0 : 24,
  });
  return <animated.div style={styles}>{children}</animated.div>;
};
```

**Video render.** Not a good fit; the verdict is replay only.

- Springs are incremental, so there is no `seek`. Toolchain note **[note]**: use `Globals.assign({ frameLoop: "demand", now })` and `raf.advance()`, and the step is clamped to 64 ms. I re-checked this against the stable 10.1.2 files: `Globals.assign` accepts `frameLoop`, `now` and `onDemand`; `raf.advance` exists in `@react-spring/rafz` 10.1.2 and warns unless `frameLoop` is `"demand"`; the per-step clamp is `Math.min(64, dt)`. Vanilla `SpringValue` runs without React. `Globals`, `SpringValue` and `useReducedMotion` are re-exported by `@react-spring/web` (checked in its 10.1.2 files); `raf` is not in that list, so import it from `@react-spring/rafz`, which 10.1.2 `shared` depends on (import path not tested).
- Reaching time t means replaying from 0 or pre-baking. HyperFrames scenes are plain HTML, so use GSAP's `back`/`elastic` eases instead.

**Accessibility and performance.** `useReducedMotion()` is exported from `@react-spring/web` (re-exported from `core` in 10.1.2); it is a hook you call and act on, not a global switch (the docs describe animations jumping to their end values when it is true). Animate `y`/`scale`/`opacity`, not layout properties; it is JS-driven on the main thread.

---

## tsParticles

**What it is.** Canvas particle engine with bundles (`engine`, `basic`, `slim`, `full`, `confetti`, `fireworks`) and React, Vue and other wrappers. Good at: confetti bursts on a success state, a drifting link-network or snow background behind a hero. Wrong tool for: video (see below), anything that needs exact reproducibility, large particle counts on low-end phones.

**Facts.**

- Version 4.5.4 (npm). Use the `@tsparticles/*` 4.x packages and pin the version; the docs examples use `@4`.
- Licence: MIT, no paid tier.
- Size (measured, CDN bundles): `confetti` bundle 136 KB minified / 40 KB gz; `slim` bundle 165 KB / 47 KB gz; the standalone engine file 78 KB / 24 KB gz. The docs load the engine file and the slim bundle as two scripts; the slim bundle appears to carry the engine already, so measure before shipping both.
- No build step (docs pattern, pin the version):

```html
<div id="tsparticles"></div>
<script src="https://cdn.jsdelivr.net/npm/@tsparticles/engine@4.5.4/tsparticles.engine.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@tsparticles/slim@4.5.4/tsparticles.slim.bundle.min.js"></script>
<script>
  (async () => {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    await loadSlim(tsParticles);
    await tsParticles.load({
      id: "tsparticles",
      options: {
        background: { color: "#0b1020" },
        particles: { number: { value: 60 }, links: { enable: true, distance: 150 }, move: { enable: true, speed: 1.2 } },
      },
    });
  })();
</script>
```

  Confetti burst: load `https://cdn.jsdelivr.net/npm/@tsparticles/confetti@4.5.4/tsparticles.confetti.bundle.min.js`, then `confetti({ particleCount: 100, spread: 70 });`.

**Web page: best jobs.** Confetti on conversion; one ambient background. Skip it where a CSS gradient will do.

**Video render. Not seekable; use the registry.**

- Toolchain note **[note]**: only a `setAnimationFunctions(nextFrame, cancel)` hook with virtual timestamps drives it, plus `setRandom` for seeding; the public `draw`/`pause` are wall-clock; deltas over 1000 ms are dropped.
- I confirmed both functions exist in the 4.5.4 engine bundle and sit on `globalThis.__tsParticlesInternals.engine` (`setRandom(fn)` and `setAnimationFunctions(nextFrame, cancel)`). The public docs instead show `tsParticles.setParticlesRandom(fn)`, which I did not find in the bundle, so treat the seeding name as unsettled. The driving recipe itself is still untested.
- Even with that, the simulation is forward-only on its own canvas, with no state to look up: a seek to frame 90 means replaying 90 steps from a seeded start. For a video, use registry `confetti` or `code-particle-assemble`, or write 30 to 80 particles as a seeded closed-form function of t (position = f(seed, i, t)) in GSAP or canvas.

**Accessibility and performance.** Do not start it when reduced motion is requested (snippet above). The docs also describe a `motion` option (`disable`, `reduce`); I did not confirm the slim bundle honours it, so gate in JS. Keep `number.value` low on mobile (under 50), no full-screen canvas under text-heavy sections, pause when scrolled offscreen. It is a main-thread canvas loop.

---

## p5.js

**What it is.** Creative-coding library: a canvas (2D and WebGL, with WebGPU in 2.x) and a large drawing, noise, colour and typography API, built for generative art. Good at: generative backgrounds, data-art, sketches that are quick to write. Wrong tool for: ordinary UI animation, small pages (it is large), anything that must stay light on mobile.

**Facts.**

- Version 2.4.0 (npm `latest`). The 1.x line is `r1` (1.11.13). 2.x changed things: `preload()` is gone (load assets in an `async setup()`), and `redraw()` is async. Most tutorials are 1.x.
- **Licence: LGPL-2.1, not MIT.** LGPL allows use from a page, but keep it a separate, replaceable file with its notice; a modified or bundled-in distribution carries LGPL obligations. Flag it before any project ships p5 inside a minified bundle. This is a licence summary, not legal advice.
- Size: `lib/p5.min.js` is 1.07 MB minified, 308 KB gzipped. The heaviest library here by far.
- Vanilla, no build step: `<script src="https://cdn.jsdelivr.net/npm/p5@2.4.0/lib/p5.min.js"></script>`. Use instance mode (`new p5(sketch, node)`) to avoid global-name collisions.

**Web page: best job.** A generative hero or section background. Snippet, instance mode:

```html
<div id="art"></div>
<script src="https://cdn.jsdelivr.net/npm/p5@2.4.0/lib/p5.min.js"></script>
<script>
  new p5((p) => {
    p.setup = () => {
      p.createCanvas(p.windowWidth, 400);
      p.noStroke();
      if (matchMedia("(prefers-reduced-motion: reduce)").matches) p.noLoop();
    };
    p.draw = () => {
      p.background(11, 16, 32);
      p.fill(255, 120);
      for (let i = 0; i < 40; i++) p.circle(p.noise(i, p.frameCount * 0.004) * p.width, (i / 40) * p.height, 8);
    };
  }, document.getElementById("art"));
</script>
```

**Video render.** Seekable by construction, if `draw` is a pure function of t.

- Recipe, toolchain note **[note]**: `noLoop()` plus `await redraw()`. The current source confirms `redraw()` is an async function that resolves after `draw()` and the lifecycle hooks finish, and that it returns early if setup has not finished. **[docs, not run here]** sketch for HyperFrames:

```js
let t = 0;
const sketch = new p5((p) => {
  p.setup = () => { p.createCanvas(1920, 1080); p.pixelDensity(1); p.noLoop(); };
  p.draw = () => {
    p.randomSeed(7); p.noiseSeed(7);          // reseed every frame: the frame is a function of t only
    p.background(11, 16, 32);
    /* draw from t, never from frameCount, millis() or deltaTime */
  };
});
window.addEventListener("hf-seek", (e) => {
  t = e.detail.time;
  e.detail.waitUntil(sketch.redraw());        // call waitUntil synchronously
});
```

- Limits: `frameCount` increments per `redraw()` and `millis()`/`deltaTime` are wall-clock, so none of them can be the clock. Register a `window.__hf.buildReady` promise that resolves after setup (an early seek returns without drawing). The default build is 1 MB: expect a slow first load per scene. WebGPU mode makes `createCanvas` and pixel reads async.

**Accessibility and performance.** `noLoop()` under reduced motion, as above. A running p5 loop is a continuous main-thread canvas draw: pause it offscreen, cap the canvas size on phones, and set `pixelDensity(1)` if you do not need retina. Give the canvas an `aria-hidden="true"` and nearby text if it carries meaning.

---

## Matter.js

**What it is.** 2D rigid-body physics: bodies, collisions, constraints, stacking, events. It simulates; drawing is separate (a built-in debug-style `Render`, or your own canvas, DOM or p5). Good at: draggable or falling objects, a pile of tags or logos, playful hero elements. Wrong tool for: a single bouncing element (an ease is cheaper), 3D, large simulations.

**Facts.**

- Version 0.20.0, published 2024-06-23 (npm). The repo still receives commits (latest push 2026-09-30) but the last release is over two years old; the API is stable and pre-1.0.
- Licence: MIT.
- Size: `build/matter.min.js` 83 KB minified, 26 KB gz (measured). Concave shapes need the optional `poly-decomp` package.
- Vanilla, no build step: `<script src="https://cdn.jsdelivr.net/npm/matter-js@0.20.0/build/matter.min.js"></script>`; global `Matter`.

**Web page: best jobs.** Objects that fall and stack in a section; draggable physics toys (`Mouse`/`MouseConstraint`). Snippet (names from the current docs):

```html
<div id="box" style="height:400px"></div>
<script src="https://cdn.jsdelivr.net/npm/matter-js@0.20.0/build/matter.min.js"></script>
<script>
  const { Engine, Render, Runner, Bodies, Composite } = Matter;
  const engine = Engine.create();
  const render = Render.create({ element: document.getElementById("box"), engine,
    options: { width: 800, height: 400, wireframes: false } });
  Composite.add(engine.world, [
    Bodies.rectangle(400, 390, 800, 20, { isStatic: true }),
    ...Array.from({ length: 12 }, (_, i) => Bodies.circle(100 + i * 50, 20, 18, { restitution: 0.6 })),
  ]);
  Render.run(render);
  const runner = Runner.create();
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) Runner.run(runner, engine);
</script>
```

**Video render.** Deterministic only when stepped by hand and pre-baked.

- Recipe, toolchain note **[note]**: `Engine.update(e, 1000/fps)`, no `Runner`. Matter's own docs add a limit: `Engine.update` warns once when `delta` exceeds 1000/60 ms, and their manual-stepping example clamps to 1000/60. At HyperFrames' default 30 fps, `1000/fps` is 33.3 ms. **[docs]** inference, not tested: run two substeps of `1000/60` per video frame (four at 15 fps).
- Pre-bake at load, then read by index (`types/3d.md`):

```js
const engine = Matter.Engine.create();
/* add bodies */
const FPS = 30, N = Math.ceil(duration * FPS), frames = [];
for (let f = 0; f <= N; f++) {
  frames.push(bodies.map((b) => [b.position.x, b.position.y, b.angle]));
  Matter.Engine.update(engine, 1000 / 60);
  Matter.Engine.update(engine, 1000 / 60);
}
window.addEventListener("hf-seek", (e) => draw(frames[Math.round(e.detail.time * FPS)]));
```

- Limits: draw the bodies yourself from the baked array (DOM transforms or canvas); do not run `Render` or `Runner`. Matter's own random is a fixed-seed generator (`Common._seed` starts at 0) and body ids come from a global counter, so build the world in the same order every time and bake once. Collision-triggered sound or visuals: record the `collisionStart` frame indices during the bake.

**Accessibility and performance.** Skip `Runner.run` under reduced motion and show a static pile (step a fixed number of frames once). Physics is main-thread: keep bodies under a few hundred and set `runner.enabled = false` offscreen. Drag interactions need a keyboard alternative if they carry meaning.

---

## Tone.js

**What it is.** A Web Audio framework: synthesisers, effects, a scheduling `Transport`, sample players. Not an animation library. Here it is for (1) UI sounds on a page when a sound must be synthesised, and (2) rendering a short synthesised sound or bed to a file. It does not replace an asset library.

**Facts.**

- Version 15.1.22 (npm `latest`, published 2025-04-27). A `next` tag (15.5.67) exists; stay on `latest`.
- Licence: MIT.
- Size: `build/Tone.js` 346 KB minified, 79 KB gz (measured). Heavy for a landing page.
- Vanilla, no build step: `<script src="https://cdn.jsdelivr.net/npm/tone@15.1.22/build/Tone.js"></script>`; global `Tone` (upstream shows an unpinned unpkg URL).

**Conflict with the video rules, read before using.** `sound.md` says to use `media-use` for music and effects (`sfx`: 21 bundled offline plus Openverse; `bgm`: catalog or local MusicGen), not to spend a run writing music in code ("nobody can hear whether it is good"), and "No synthesised tones, chimes or dings." So for a video, `media-use` comes first and Tone is used only when the owner asks for synthesised sound by name. The agent cannot listen to the result either; measure it with `npx hyperframes audio <file> --json` and say it was measured, not heard.

**Web page: UI sounds.** Browsers block audio until a user gesture, so `Tone.start()` must run inside a click or keydown handler (the README says so). Minimal correct pattern:

```js
document.querySelector("#cta").addEventListener("click", async () => {
  await Tone.start();
  new Tone.Synth().toDestination().triggerAttackRelease("C5", "16n");
});
```

For a handful of click or pop sounds, rendering them once to small files (below) and playing them with `new Audio()` avoids shipping 79 KB gz of Tone. Sound on a landing page is off by default, with a visible mute control; never autoplay.

**Video render: only as an offline-rendered file.** The renderer does not capture live Web Audio, and `SKILL.md` rule 7 and `sound.md` say sound enters a render as a separate `<audio>` element with an `id`. Live Tone playback in a composition is therefore silent in the output.

Recipe **[docs for `Tone.Offline`, rest not tested here]**:

1. In a headless Chromium page (Playwright), call `Tone.Offline(callback, duration)`. It renders the callback's nodes into a `ToneAudioBuffer` using an `OfflineAudioContext`, faster than real time; the callback receives `{ transport }` for scheduling. It returns a promise. I expect it needs no user gesture (the gesture rule in the README is about live playback), but did not verify.
2. `buffer.get()` returns the underlying `AudioBuffer`. Tone ships no WAV encoder, so write one (untested, mine): a 44-byte RIFF header (PCM format 1, 16 bits, the buffer's channel count and sample rate) followed by interleaved Int16 samples clamped from `ab.getChannelData(c)`.

```js
const buf = await Tone.Offline(() => {
  new Tone.MembraneSynth().toDestination().triggerAttackRelease("C2", "8n", 0);
}, 1);
const ab = buf.get();   // AudioBuffer: encode to WAV, return the bytes from page.evaluate
```

3. Return the bytes from `page.evaluate` (for example base64) and write `assets/sfx-pop.wav` from the host. Check it with `npx hyperframes audio assets/sfx-pop.wav --json`.
4. Place it in the composition as `<audio id="sfx-pop" class="clip" data-start="..." src="assets/sfx-pop.wav">` with its peak one frame after the picture and 3 to 6 dB over the bed (`sound.md` section 4). Keep each file's true peak at -1 dBTP or lower.

- Limit: renders are not reproducible run to run. The noise buffers (`Noise`, `NoiseSynth`), `Event.probability` and `humanize`, and the noise source's random start offset all call `Math.random()` (10 call sites in the 15.1.22 bundle). Render once, commit the WAV, and treat the file as the asset; the video render stays deterministic because it only reads the file. Replacing `Math.random` with a seeded PRNG before loading Tone would make the bake repeatable; untested.

**Accessibility and performance.** Never autoplay, and give a mute control. Create synths once and trigger them many times; constructing one per click leaks nodes.

---

## Open items I could not verify

Everything tagged [docs] or [note] above is untested. Beyond that:

- Motion and anime.js inside a real HyperFrames render (whether the WAAPI adapter also grabs Motion's animations; whether an anime-only scene needs `data-no-timeline`). Test one scene with snapshots first.
- tsParticles seeding name (`setRandom` in the 4.5.4 bundle, `setParticlesRandom` in the docs); whether the slim bundle honours its `motion` option.
- Cross-document view-transition browser support (the MDN fetch answered from memory).
- The Motion+ price (read from structured data, not a visible price; not needed here).

## Sources

- Motion: https://github.com/motiondivision/motion, https://motion.dev/docs, npm `motion`.
- anime.js: https://github.com/juliangarnier/anime, https://animejs.com/documentation.
- react-spring: https://github.com/pmndrs/react-spring, https://www.react-spring.dev.
- tsParticles: https://github.com/tsparticles/tsparticles, https://particles.js.org.
- p5.js: https://github.com/processing/p5.js, https://p5js.org/reference.
- Matter.js: https://github.com/liabru/matter-js, https://brm.io/matter-js.
- Tone.js: https://github.com/Tonejs/Tone.js, https://tonejs.github.io.
- npm registry (versions, licences, dist files), measured via jsDelivr CDN files: `motion`, `animejs`, `@react-spring/*`, `@tsparticles/*`, `p5`, `matter-js`, `tone`.
- Context7 docs queries: `/websites/motion_dev`, `/websites/animejs`, `/pmndrs/react-spring`, `/tsparticles/tsparticles`, `/processing/p5.js`, `/liabru/matter-js`, `/tonejs/tone.js`.
- Motion+: https://motion.dev/plus. Anime.js v4 migration: https://github.com/juliangarnier/anime/wiki/Migrating-from-v3-to-v4.
- The owner's notes and the HyperFrames skill references named at the top.

## Addendum: the TochkiNadAI "motion studio" list

Source: https://t.me/TochkiNadAI/2777 (20 libraries an agent can compose into a motion studio). Entries above already cover anime.js, react-spring, tsParticles, p5.js, Matter.js, Tone.js and HyperFrames. The rest, unvetted, as pointers only:

| Job | Library | Note |
|---|---|---|
| Video in React | remotion-dev/remotion | Company licence needed above a team size; HyperFrames stays the renderer here |
| Editing, capture, export | OpenCut, OBS Studio, FFmpeg | FFmpeg is the only one an agent drives headless |
| Shader transitions | gl-transitions/gl-transitions | GLSL snippets, MIT |
| 2D on GPU / vector paths | pixijs/pixijs, paperjs/paper.js | |
| 3D | mrdoob/three.js, oframe/ogl (minimal WebGL), dimforge/rapier (physics), donmccurdy/glTF-Transform (shrink models) | three.js for anything non-trivial; OGL when bundle size matters |
| Voice / subtitles | resemble-ai/chatterbox (TTS), SYSTRAN/faster-whisper | Local; run with `uv` |

Look up current APIs with context7 before use; pin versions in the project's lockfile.
