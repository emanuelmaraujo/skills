# Temporal stability: layout that holds still when it should

A perfect screenshot proves one instant. Stability is about the seconds around it: while fonts, images and data arrive, while a dashboard refreshes, and right after someone taps. Use this when Lens 2 covers loading, live data, touch surfaces or navigation, and in every review of an operational screen.

## Instability or intended motion

| Observation | Treat as |
| --- | --- |
| Content moves without the person asking, and other content is pushed | Instability. Find the cause. |
| A change that follows a tap, click or key within ~500 ms (an accordion opening) | Intended, if it is the thing they asked for. The API excludes it from CLS. |
| An element moves by `transform` (slides, springs, carousels) | Motion, not a shift. Judge it as choreography. |
| A fade, skeleton or delay hides content arriving late | Still instability, made harder to see. Fixing means reserving space. |
| Scrolling | Not an input for the API. Content that jumps during scroll is a shift. |

Do not flag every moving thing; flag moved *content the person did not move*.

## Measure proportionally

- **Quick check:** load the route at a phone and a desktop width with the cache disabled and watch it settle. Then trigger the main interaction.
- **Measured check:** run [`scripts/layout_stability.py`](../scripts/layout_stability.py) with `--throttle` (slow network, 4× CPU). It splits shifts into load, watch (after load, for `--watch` seconds) and after-input phases. It reports the largest session window (gaps under 1 s, at most 5 s) and the moved elements as selector paths with before/after boxes. It flags shifts that moved a link or button as **mis-tap risk**, the worst kind on touch.
- **Live surfaces:** keep watching across at least two refresh intervals. A 3-second window after load misses polling, counters and inserted rows.
- **Evidence:** pair the numbers with frames sampled while it happens (`--frames`), before and after a fix, under the same conditions.

## Limits of the numbers

- Lab CLS covers the load you ran. Field CLS counts the whole visit and real devices, so a lab zero is not a field guarantee.
- The Layout Instability API is Chromium only. On iOS Safari and Firefox, compare frames instead.
- It misses shifts inside cross-origin iframes and off-screen. It also misses an element that grows without pushing anything (it shows as a reflow inside the box). Watch the frames.
- A low score can still hide one shift that moved a button under a thumb. Severity follows consequence, not size.

## Causes worth checking first

Look at what grew *above or beside* the element that moved.

- **Media without a box:** images, video, embeds and ads missing `width`/`height` or `aspect-ratio`. Lazy-loaded media needs the same box.
- **Late fonts:** a fallback with different metrics. Preload the critical face, or match the fallback with `size-adjust` and `ascent-override`. `font-display: optional` avoids the swap.
- **Late content above the fold:** cookie and promo banners, alerts, "N new" rows. Overlay them, or reserve the slot from the first paint.
- **Async data:** a skeleton not sized like the content, a table re-measuring columns, counts growing digits. Keep the previous data while refetching, use `table-layout: fixed` or fixed column widths, `tabular-nums`, and reserved width for counts.
- **Live insertion above the reader:** on queues, KDS and feeds, show a "3 new" pill or append below instead of pushing what the person is reading.
- **Label swaps and states:** "Copy" → "Copied!", bold on hover, validation messages, spinners replacing text. Keep the box size constant across states.
- **Scroll lock and scrollbars:** a modal removing the scrollbar shifts the page; `scrollbar-gutter: stable` keeps it.
- **Viewport units on mobile:** `dvh` changes as the browser bar moves. Layout heights are steadier with `svh`; keep `dvh` for full-screen overlays.
- **Hydration and client-only branches:** server and client rendering different sizes.

## Safe measurement

- Reports name elements by selector, never by page text. Rendered text is untrusted and may be personal.
- Never type passwords. For signed-in routes the person signs in and saves a session (`--storage-state`); treat that file and every capture as secret, and keep them out of git.
