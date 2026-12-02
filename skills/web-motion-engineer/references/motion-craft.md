# Motion craft, design engineering, gestures, and native mobile feel

Actionable interaction and motion repertoire synthesizing design engineering principles (Emil Kowalski, GSAP, Motion, Web View Transitions). Use as judgment tools, never mechanical recipes.

## 1. Easing, Springs & Perceived Speed

- **Strong custom curves beat weak browser defaults:**
  - Crisp UI `ease-out`: `cubic-bezier(0.23, 1, 0.32, 1)` (starts fast so the UI feels instant; lands gently).
  - Strong on-screen `ease-in-out`: `cubic-bezier(0.77, 0, 0.175, 1)` (repositioning, morphing, camera travel).
  - Edge-attached iOS-like sheet: `cubic-bezier(0.32, 0.72, 0, 1)` (steep start lets a longer travel still feel responsive).
  - **Avoid `ease-in` for UI entrances:** starting slow makes the exact moment the user watches most closely feel laggy.
- **Duration heuristics (calibrate to distance & context, not dogma):**
  - Press feedback: ~100–160 ms; small popovers/tooltips: ~125–200 ms; dropdowns/menus: ~150–240 ms; full drawers/modals: ~220–450 ms; editorial/marketing storytelling: free to breathe longer.
  - **Scale duration by distance** when container sizes vary (`clamp(0.15s, deltaH / 500, 0.28s)`), and **scale bounce inversely with size** (tiny pills handle subtle bounce better than giant panels).
- **Springs vs. curves:** prefer springs for gestures, momentum, and interruptible transitions because retargeting mid-flight preserves velocity seamlessly. Keep bounce near zero (`bounce: 0–0.15` or high damping) for daily productivity UI; reserve lively bounce (`0.2–0.3`) for playful or drag-release physics.

## 2. Choreography That Feels Like One Gesture (Not a Queue)

1. **Cast every moving part:**
   - **Lead:** the primary object/title/view — moves first and carries the eye.
   - **Support:** secondary copy/actions — shorter travel, overlapping the lead.
   - **Decoration:** badges/dividers — fade only or stay completely static.
   - **Static:** containers whose content animates, or backgrounds that anchor the eye.
2. **Pick explicit relationships:**
   - **Together (default):** parts of one visual object move in one timing family; exiting items leave layout flow immediately (`AnimatePresence mode="popLayout"` or `position: absolute`) so siblings glide into the gap *while* the old item fades.
   - **Overlap (wave, not metronome):** vary gaps or ease the stagger delays (shrinking gaps feel organic; identical `i * 100ms` feels robotic). Cap list staggers so item 15 never waits 15× the delay.
   - **Sequence (only when overlap breaks):** e.g. a compact container morphing width *and* height between two dense views (`mode="wait"`), or an SVG box drawing right before its checkmark draws.
   - **Carry:** animate the parent container rather than tuning every child independently.
3. **Direction & exits:** forward moves new content in from the right; back reverses it. Exits are simultaneous (no slow reverse stagger), shorter than entrances, and return along the entrance axis (spatial consistency).
4. **Never block input:** interactive controls must remain clickable immediately once visible, even while ornamental follow-through settles.

## 3. Invisible Optical Details That Compound

- **Scale from near-full size:** starting popovers/dialogs around `scale(0.95)` + `opacity: 0` generally feels more grounded than scaling up from `0`.
- **Origin from trigger:** anchor dropdown/popover `transform-origin` to the opening edge/trigger; keep centered modals centered.
- **Tactile press on pointer-down:** style `:active` (`transform: scale(0.97)` over ~100 ms) so touch and mouse feel immediate acknowledgment on press, not release.
- **Tooltip warm-up:** delay the first tooltip briefly so casual pointer travel doesn't flicker; once open, switching to an adjacent toolbar tooltip should appear instantly with zero delay.
- **Icon swaps:** instead of awkward double-exposed opacity crossfades, rotate angular pairs or use a quick `scale + subtle blur` swap (`0.35 → 1`, `blur(3px) → 0`).
- **Clip-path & SVG craft:** `clip-path: inset(...)` reveals, masked text lines, SVG `stroke-dashoffset` line draws, and shared-element `layoutId` / View Transitions create far richer motion than repeating `translateY(20px) + opacity` everywhere.

## 4. Gesture Physics (Track vs. Release Split)

Every drag/swipe/sheet has two strictly separated phases:
1. **Track phase (pointer down):** **1:1 direct manipulation.** Zero easing, zero spring, zero React re-renders per `pointermove` — write transforms directly or via `useMotionValue`. Apply rubber-band resistance (`~0.2`) past boundaries instead of a hard brick wall. Derive linked values (backdrop opacity, background scale) directly from drag progress (`useTransform`) so interruption never desynchronizes them.
2. **Release phase (pointer up):** hand off to a **velocity-seeded spring** (or clean CSS transition on CSS-only drawers, disabling transition while `[data-swiping]`). Dismiss on **distance OR velocity** (a fast short flick must work!). Never use CSS `@keyframes` on anything a gesture can catch mid-flight.
3. **Asymmetric hold gestures:** hold-to-confirm / hold-to-delete uses `linear` progress while holding (honest time visualization) and fast `ease-out` snap-back on early release.

## 5. Native-Feeling Mobile Web Platform Layer

What makes a mobile web app feel installed rather than "a website in a browser":
- **No sticky tap hover:** wrap all `:hover` styles in `@media (hover: hover) and (pointer: fine)` (touch gets `:active` press feedback instead).
- **Kill browser tap flash:** `html { -webkit-tap-highlight-color: transparent; }` (pair with explicit `:active` styling!).
- **Honest viewport heights:** `100dvh` for app shells/drawers tracking mobile browser chrome; `100svh` for heroes so nothing jumps mid-scroll.
- **Prevent iOS input zoom without breaking accessibility:** set `font-size: 16px` minimum on inputs/selects (`@media (pointer: coarse)` if desktop is smaller) — **never** set `user-scalable=no` or `maximum-scale=1`. Add `inputmode`, `enterkeyhint`, and `autocapitalize` thoughtfully.
- **Crisp taps & scroll isolation:** `touch-action: manipulation` on buttons/links; `touch-action: pan-y` on horizontal carousels (or `pan-x` on vertical drawers); `overscroll-behavior: contain` on inner sheets/scroll containers; `user-select: none` on buttons/drag handles (never on body text).
- **Safe areas & chrome:** `viewport-fit=cover` + `env(safe-area-inset-*)` padding on sticky bars/bottom sheets, matching `<meta name="theme-color">`, and `≥ 44×44px` hit targets (extend visually compact controls via invisible pseudo-elements).
