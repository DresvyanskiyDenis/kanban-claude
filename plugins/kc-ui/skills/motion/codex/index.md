# Codex: Documentation and example lookup

Find the official Motion API documentation and working code examples.

Look it up **before** implementing any non-trivial animation. Drag, sliders, reveals, gestures, scroll animations, layout animations, `useTransform` and more. Then build from the result rather than writing from memory.

## 1. Look up

The Motion MCP server is not configured in kc-ui. Use one of:

-   **context7**: `query-docs` with library `/websites/motion_dev` and a
    focused query, for example "useScroll scroll-linked progress React".
-   **Markdown pages**: fetch `https://motion.dev/docs/<page>.md`, for example
    `https://motion.dev/docs/react-animate-presence.md`. React pages are
    prefixed `react-`, Vue pages `vue-`; vanilla JS pages have no prefix.

### Search by concept, not by the word "animation"

Search the _thing_ being animated or the _API_ needed:

-   ✅ `scroll`, `drag`, `accordion`, `useSpring`, `shared layout`
-   ❌ `animation`, `animate a component`

If nothing matches, broaden the term and search again.

## 2. Examples

Public live demos are at `https://examples.motion.dev`. Some examples and all
Motion UI components and sections need a paid Motion+ account for their
source.

-   **Do not reconstruct gated source from its description.** A paraphrase of
    something you cannot see will be worse than writing it from the docs, and
    it will not be the thing the user was shown.
-   Build what was asked for from the docs and from `best-practices/`.

## 3. Implement

-   Adapt colours, fonts and styling to the host project; match its conventions (use Tailwind classes in a Tailwind project, and so on).
-   **Never import from `framer-motion`** — only from `motion`. Migrate any existing `framer-motion` imports.
-   Do not add `motion-plus` (paid) unless the user asks for it.
-   Preserve reduced-motion behaviour.
