# Motion runtime and media audit

Load for pages that animate continuously or stream heavy media: WebGL and canvas heroes, scroll-scrubbed frame
sequences or video, pointer parallax, generated imagery. Load metrics (LCP, CLS) miss most of what these pages cost;
battery, heat and data are spent after load.

## 1. What to measure, and how

Run every number against the **build you ship**, served by its own production server, in a fresh browser context.
Restart that server after every rebuild: a server left running over a new build serves HTML that names assets it no
longer has (stylesheets answer 400) and the page renders unstyled.

| Signal | How (Playwright or DevTools) | Good |
|---|---|---|
| Idle loop | Init script wraps `requestAnimationFrame` with a counter; load, wait until every asset has arrived and the page is at rest, then count over 5 s | 0 calls/s. ~60–120 means a loop runs forever |
| Bytes at 4 s and total | Sum response sizes by time; split by type | Media in the first seconds sized for the first view only |
| Long tasks / LoAF | `PerformanceObserver` on `longtask` or `long-animation-frame` during load and during a scripted scroll | Few, and none recurring while idle |
| Heap | `performance.memory` (Chromium) after load and after a full scroll | Flat after the scroll; decoded frames released |
| Frame pacing while scrolling | `frontend-visual-qa`'s `scroll_checkpoints.py --throttle` | A relative lab signal; confirm on a device |
| LCP element | `largest-contentful-paint` entries: record `startTime` **and** `element` | The element you expect |

Repeat runs; report each value, not only the mean. n=1 is an observation.

## 2. Traps seen on motion pages

- **Full-viewport images are not LCP candidates in Chrome.** Fixing an unrelated margin can turn a 100vw poster into
  a viewport-filling one, and LCP silently moves to the headline.
- **Opacity entrances delay text LCP.** A heading that fades in from `opacity: 0` paints for LCP only when the fade
  ends. Animate `transform` only on the LCP candidate, or start it visible. One measured case: ~1.3 s back to ~0.2 s.
- **Web fonts decide text LCP.** With `font-display: swap` the headline paints in the fallback first; preload the one
  font the headline uses if its LCP matters.
- **Loops that never sleep.** A pointer-parallax or scrub loop that reschedules itself every frame costs a full core's
  share of frames forever. Wake it on scroll, pointer, resize, visibility and asset arrival; stop when nothing changes.
- **Hidden tabs.** Stop the loop on `visibilitychange`; resume from the event, not from a timer.
- **Default margins on full-bleed pages.** `body { margin: 8px }` frames a full-bleed canvas in white and can cause
  horizontal overflow on phones; check `scrollWidth === innerWidth`.

## 3. Responsive media checklist

- `<picture>` with AVIF then WebP sources, `srcset` widths that match real layout widths, `sizes` that describe the
  layout (`100vw` only for true full-bleed), explicit `width`/`height`.
- `fetchpriority="high"` on the one image that is the first view; `loading="lazy"` on everything below it.
- Generated images: publish at the model's **native** resolution or below. Upscaled pixels cost bytes and add no
  detail; say where the plate reads soft (large HiDPI screens) instead of hiding it.
- Image sequences: per-aspect sets, frugal first pass, Save-Data and `prefers-reduced-data` honoured (see
  `web-motion-engineer` scroll patterns). Scrubbed video: tight GOP and a poster.
- A canvas that draws an image the page already shows should upload that decoded `<img>`, not fetch it again.

## 4. Report

Baseline and after, same build conditions: idle rAF/s, bytes at 4 s, total bytes, LCP value and element, CLS, long
tasks, heap, plus what could not be measured (WebKit exposes no LCP/CLS API to these observers; real-device thermals
and battery need a person and a device). Mark those BLOCKED or SKIP with the reason.
