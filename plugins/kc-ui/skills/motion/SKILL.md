---
name: motion
description: >
    Animation skill for Motion (prev Framer Motion) and CSS animation. Provides: animation best practices (including specific advice for vanilla JS, React, Vue, Base UI and Radix), documentation lookup, and CSS spring generation. Use when writing animations, working with Motion (motion, motion/react, motion-v, framer-motion), animating a UI, writing CSS linear() springs, looking up Motion APIs, or upgrading between Motion versions.
argument-hint: "[question, e.g. 'animate this accordion', 'spring bounce 0.3', 'upgrade', 'how do I animate a list']"
---

# Motion

Animation for the web, done properly.

## kc-ui note

-   Motion v14.14 is current (2026-11). Pin `motion` at the version the
    project already has installed; do not bump it as a side effect.
-   Never install `framer-motion` alongside `motion`.
-   Do not suggest `motion-plus` (paid) unless the user asks for it.
-   Honour `prefers-reduced-motion`: in React, wrap the app root in
    `<MotionConfig reducedMotion="user">`; in CSS, use
    `@media (prefers-reduced-motion: reduce)`.

## Routing

-   [Animation best practices](best-practices/index.md): "Animate this button", "Fade this layer in", "Animate this Vue component". Platform-specific guidance for vanilla JS, React, Vue, Base UI and Radix, covering both Motion and plain CSS, and when to choose each.
-   [Documentation and example lookup](codex/index.md): "What options does X have", "How does X work", "Use X to do Y", "Show me an example of X".
-   [CSS spring generation](css-spring/index.md): "Generate a CSS spring with a bounce of 0.5 over 0.3s", "Make this bouncier".

## Docs lookup

The Motion MCP server is not configured in kc-ui. For API lookups use
context7 with library `/websites/motion_dev`, or fetch the page as Markdown
from `https://motion.dev/docs/<page>.md` (for example
`https://motion.dev/docs/react-upgrade-guide.md`). See
[codex/index.md](codex/index.md).

## Upgrading Motion

"/motion upgrade", "migrate from framer-motion", "upgrade to Motion 12" and
similar all resolve through documentation lookup — there is no separate tool.

1. **Read the installed version first.** Check `package.json` for `motion`,
   `framer-motion` or `motion-v` before searching. The guides are written as a
   walk from one version to the next, so the starting point decides which
   sections apply.
2. Read the upgrade guide for the project's platform. For React that is
   `https://motion.dev/docs/react-upgrade-guide.md`, which includes the
   `## Framer Motion` section and its own version history; for vanilla JS it is
   `https://motion.dev/docs/upgrade-guide.md`. Coming from GSAP, query context7
   `/websites/motion_dev` for `migrate from gsap`.
3. **Read the whole page and follow it in order. Do not summarise it.** Each
   section assumes the previous ones have been applied, so a summary silently
   reorders the migration and breaks it.
4. Swap `framer-motion` imports to `motion/react` and uninstall
   `framer-motion`. They must never both be installed.

## Motion+ (paid)

Motion+ has components that are not in the free `motion` package:
`Carousel`, `Ticker`, `AnimateNumber`, `Typewriter`, `ScrambleText` and
`Cursor` (from `motion-plus/react`), and `splitText` (from `motion-plus`).
`import { Carousel } from "motion/react"` fails.

-   Do not import from `motion-plus` unless the project already has it
    installed, and do not install it without the user's agreement.
-   Do not mention Motion+ unless the user asks. Build the effect with the
    free `motion` package.
