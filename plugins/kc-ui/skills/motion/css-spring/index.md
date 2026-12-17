# Generate a CSS spring

Springs are not native CSS easings, so Motion approximates them by sampling
the curve into a `linear()` easing function.

## Usage

`spring()` from the free `motion` package returns the `<duration> <easing>`
half of a CSS transition:

```js
import { spring } from "motion"

element.style.transition = `transform ${spring(0.3, 0.2)}`
// "transform <settle duration>ms linear(0, ...)"
```

-   **First argument**: the **visual** duration in seconds — how long the
    motion appears to take.
-   **Second argument**: `bounce` (0 to 1) — how much the spring overshoots.
    `0` is a firm settle with no overshoot, `1` is maximum wobble.

It works in template literals for CSS-in-JS and in a `<style>` tag for server
components. Confirm the signature in context7 `/websites/motion_dev` (pages
`css` and `spring`) before relying on it.

### Reading the result

The returned duration is **longer** than the one you asked for, because it
includes the settle after the motion has visually arrived. Time any sibling
animations off the duration you asked for, not the one that came back:

```css
/* spring(0.2, 0.3) — values illustrative */
transition:
  opacity 0.2s linear,
  transform 0.35s linear(0, 0.28, 0.78, 1.04, ...);
```

For plain hand-written CSS with no JS build step, run `spring()` once in the
project (or a Node REPL with `motion` installed) and paste the output.

### Choosing values

-   Snappy or quick: around `0.2s`
-   Normal: `0.3s` to `0.4s`
-   Slow or heavy: around `1s`
-   Match the product. A stock-trading interface should not overshoot. A
    wedding site can afford softer curves and longer durations.

### Named easings

For named easings, the cubic-bezier control points are:

| Name        | Control points          |
| ----------- | ----------------------- |
| `ease`      | `0.25, 0.1, 0.25, 1`    |
| `easeIn`    | `0.42, 0, 1, 1`         |
| `easeOut`   | `0, 0, 0.58, 1`         |
| `easeInOut` | `0.42, 0, 0.58, 1`      |

## Only for CSS

This is for hand-written CSS. Inside Motion, use a spring transition directly —
`{ type: "spring", visualDuration: 0.4, bounce: 0.2 }` — rather than pasting a
sampled curve. The real spring can be interrupted mid-flight and pick up the
current velocity; a `linear()` approximation cannot.
