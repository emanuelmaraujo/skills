# 2.5D dioramas across a whole page

Use this when a site should feel like a space you move through, chapter by chapter, and not only in the hero: generated or photographed layers placed at depths, reacting to scroll, pointer and tilt. It extends [depth from stills](depth-from-stills.md) (one plate leaning on its depth map) to every chapter. Choose the cheapest medium that carries each scene:

| Scene needs | Use | Why |
| --- | --- | --- |
| Layers sliding at different rates | CSS transforms on `<picture>` layers | Composited, no canvas, no shader, works without JS in its rest pose |
| A still that leans in depth | WebGL depth displacement, top tier only | One plate and one depth map; see depth-from-stills |
| Objects arranged in real perspective (ring, orbit, stack) | CSS 3D (`perspective`, `preserve-3d`, billboards) | Real projection without a 3D engine; images stay crisp |
| Free camera, lighting, many meshes | WebGL / three.js (`web-3d-experience-builder`) | Only when the scene really needs it |

## Architecture that held up in a real delivery

1. **One scheduler, CSS variables, CSS transforms.** A single component observes the scenes and writes per scene `--p` (-1 entering, 0 centred, 1 leaving), `--q` (0..1 through a pinned scene) and, on phones, `--e` (how much text covers the scene window); on the root `--dx`/`--dy` for the eased pointer or tilt. Each layer has `--z` (0 far wall, 1 nearest plane) and CSS turns it into `translate3d(dx·z·reach, p·z·reachY, 0)`. No per-layer JS, no layout reads while drawing.
2. **The loop sleeps.** Scroll asks for one frame; pointer easing asks for frames until it settles; then nothing runs. Measure idle frames per second, not just FPS, and frame pacing at reading speed with motion on and off: the difference is the cost of the motion.
3. **Tiers decide the variables, not the markup.** `static` (reduced motion or the visitor's Off switch) ignores every variable and keeps the composed pose; `lite` scroll only, smaller reach; `balanced` (coarse pointer) scroll plus opt-in tilt; `high` (fine pointer) adds cursor parallax and the depth shader. Before JS runs, the page is the static pose, which also means no layout shift when JS arrives.
4. **Sticky frame inside an absolute scene.** The scene spans the chapter (`position:absolute; inset:0`); its frame is `position:sticky; top:0; height:100svh`. A long chapter keeps its diorama on screen while text scrolls past.
5. **Text never fights the scene.** Desktop: subject on the side opposite the text column plus a scrim gradient from the text side; mirror plates (`scale:-1 1`) when the text switches sides so the light stays consistent. Phones: the frame becomes a window at the top of the chapter (about 56svh), the chapter starts its text below it, and `--e` dims the window as the text rises over it. Never hide the scene on phones to "fix" overlap: place it.
6. **Decorative scenes are `aria-hidden`; the chapter's text carries meaning.** Every interaction in a scene (drag to turn an object) has a keyboard path in the text column (buttons that do the same).
7. **Projects use their own real elements.** Product faces drawn from the product layout (canvas into a CSS 3D plaque), real badges, real screens. Generated objects are metaphors, never fake product features, metrics or UI.
8. **Scroll parallax belongs to the browser where it can.** An inherited variable written on a scene root restyles the whole scene on every frame. Where `animation-timeline: view()` exists, give each scene `view-timeline: --scene block` and animate each layer's `transform` with keyframes from `translate3d(…, z·reach, 0)` to `translate3d(…, -z·reach, 0)` over `animation-range: cover 0% cover 100%`, which equals `--p` from -1 to 1. Keep `--dx` inside the keyframes for the pointer, and let the scheduler write `--p` only where view timelines are missing. Animate `transform`, not `translate`, when layouts already use `translate` to centre layers.
9. **Only scenes near the screen animate or carry `will-change`.** Every animated layer is a composited layer. Let the scheduler's IntersectionObserver set `data-near` (rootMargin about 25%) and scope both the animations and `will-change` to it; one delivery went from 34 to 10 elements with `will-change` this way. Write the remaining variables only when their value changes.
10. **No loop runs while nobody watches.** Run decorative cycles a finite number of times when the chapter comes near (`[data-near] .x { animation: … 3 }`), and tie strips like marquees to the scroll instead of `infinite`. Check with `document.getAnimations()` filtered on `iterations === Infinity` at every scroll position.
11. **The LCP layer never fades in.** An entrance that animates the hero plate's opacity delays the LCP paint until the animation ends (it cost about 2 s on a throttled phone). Raise the objects, not the plate.
12. **Hover choices follow pointer moves, not enters.** A click focuses the control, the page may scroll it clear of a fixed bar, and the list slides under a still cursor; `mouseenter` and `mouseleave` then pick or drop another item. Choose on `mousemove`, keep the clicked item pinned and return to it on leave.
13. **Measure layout shift with the fonts arriving late.** A swapped web font that changes the width of the nav or rewraps the headline is a layout shift that scene work gets blamed for. Block the font files once and compare; if CLS drops to 0, use metric-matched fallbacks or `font-display: optional` for those faces.

## CSS 3D recipes

- **Ring or orbit of billboards.** Ring: `rotateX(tilt) rotateZ(spin)`. Node: `rotateZ(a)`. Body at `left: r`: `rotateZ(-a - spin) rotateX(-tilt) translate(-50%,-100%)` with `transform-origin: 0 0`. The rotations cancel, so every object faces the camera while its position follows the ring. Wires from the core lie in the ring plane (`width: r`, `transform-origin: 0 50%`); a packet is one `::after` animated once along the wire when the step runs.
- **A solid plaque.** Face at `translateZ(+t)`, back `rotateY(180deg) translateZ(+t)`, two or three edge slices between them, `backface-visibility: hidden` on face and back.
- **Flattening trap.** `filter`, `opacity < 1`, `overflow` other than visible, `clip-path`, `mask` and `mix-blend-mode` on a `preserve-3d` element force it flat: children paint in DOM order and the back covers the face. Dim the face, not the body. Check by rendering, not by reading CSS.
- **Stacking without a depth buffer.** Sibling 3D objects in a flat parent paint in DOM order; order the DOM far to near, or give the parent `preserve-3d`.

## Layer assets

Generate with a style lock (one reference plate drives all others), objects with native alpha, a clean plate with the objects removed, and a depth map aligned to the plate (see `commercial-image-production`'s generative pipeline). Publish AVIF first and WebP as fallback, alpha kept, at the native width only (never upscale), with intrinsic width/height on every `<img>`. Prepare them with a script that writes a manifest and a typed registry, so the page can never reference a file that was not published.

## Mistakes an independent review caught in the delivery

- **An overlay canvas with no CSS.** A WebGL canvas added after a `<picture>` keeps its default 300×150 box, sits below the image and is clipped, while the GPU work still runs. Give it `position:absolute; inset:0; width:100%; height:100%`, keep it at `opacity:0`, and fade it in only after the first draw (`data-gl="on"`). Check that the effect is visible in a screenshot, not that the code ran.
- **Interleaved reads and writes in the scheduler.** Writing variables on one scene and then reading the next scene's `getBoundingClientRect` forces a style recalculation per scene each frame. Read every box first, then write.
- **State changed without a scroll.** A scheduler that measures only on scroll, resize and pointer misses changes like a pillar chosen on a sideways snap track, which fires no window `scroll`. Watch the relevant attributes with a `MutationObserver`, or dispatch an event.
- **A drag that never ends.** If pointer capture waits for a threshold, a mouse released outside before that threshold leaves the drag armed, and plain hover then turns the object. Capture mouse pointers on `pointerdown`, let touch wait for a sideways move (so vertical swipes stay with the page), end the drag when `buttons === 0`, and handle `lostpointercapture`.

## Verify

Capture each scene at its chapter top and middle on desktop and phone (DPR 2 for craft judgements), in both normal and reduced motion; check: idle frames per second is 0, no horizontal overflow, no scene element covering text, the far layer moves less than the near one, 3D objects are not flattened (look at the image), the hero's plate is the LCP element and loads eagerly, and every layer's byte weight. Run `frontend-visual-qa`'s scroll checkpoints for pinned chapters.
