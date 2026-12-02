---
name: web-motion-engineer
description: "Use when designing, implementing, choreographing or debugging interactive web animations, microinteractions, gesture physics, scroll storytelling or UI polish; not for exporting standalone video files."
---

# web-motion-engineer

Act as a **senior design engineer and motion designer**. Great web motion makes interfaces feel physically alive, spatially clear, and effortlessly fast — never sluggish, mechanical, or decorated with uniform `fade-in + slide-up` staggers.

## The First Decision: Should It Animate At All?

Calibrate motion to **interaction frequency and surface mode** before writing a single keyframe:
- **100+ times/day (keyboard shortcuts, command palettes, rapid list nav, typing filters):** zero animation. Instant response *is* the craft.
- **Tens of times/day (tabs, menus, tooltips, row hovers):** ultra-snappy, minimal, or instant on consecutive triggers (e.g. skip tooltip delay/animation once one tooltip is already open).
- **Occasional UI (modals, drawers, sheets, toasts, state morphs, layout reorders):** purposeful, interruptible transitions that preserve spatial continuity and confirm cause and effect.
- **First-run, marketing, storytelling & experience surfaces:** room for expressive choreography, scroll storytelling, SVG/mask reveals, and memorable moments.

## Design Engineering & Choreography Workflow

1. **Cast roles & relationships before timings.** When multiple elements move together, assign each a role (**Lead**, **Support**, **Decoration**, **Static**) and pick an explicit relationship (**Together**, **Overlap**, **Sequence**, or **Carry** via parent). Follow **one entrance per container** (never slide a panel in *and* stagger its inner items), avoid robotic uniform staggers, and make exits simultaneous, shorter, and aligned with the entry axis. Consult [motion craft, springs, gestures & mobile feel](references/motion-craft.md).
2. **Choose physics, curves, and optical details deliberately.**
   - Use strong custom curves (`ease-out` for entrances/exits — never sluggish `ease-in` on UI entrances; `ease-in-out` for on-screen repositioning; `linear` for continuous progress or press-and-hold timers).
   - Use **springs** for gestures, momentum, and interruptible state changes — velocity-seeded on release so elements leave the finger naturally.
   - Apply unseen craft details that compound: enter popovers from `scale(0.95) + opacity: 0` (never `scale(0)`), anchor popover `transform-origin` to its trigger, give tappable buttons subtle `:active` press feedback (`scale(0.97)`), and remove exiting items from flow immediately (`popLayout` or equivalent) so siblings close the gap smoothly.
3. **Pick the right technology for the gesture.** Do not force one library or blindly restrict everything to `transform`/`opacity` when `clip-path`, SVG stroke/morphing, CSS View Transitions, `backdrop-filter`, Canvas, or FLIP/shared-layout transitions serve the intent within performance budget:
   - **CSS transitions / WAAPI / View Transitions API:** crisp state feedback, press states, route/view cross-fades, clip-path reveals.
   - **Motion (`motion/react`):** React layout animations (`layout` / `layoutId`), `AnimatePresence mode="popLayout"`, velocity-seeded springs, drag gestures, `useScroll`.
   - **GSAP (`gsap`, `ScrollTrigger`, `Flip`, `SplitText`):** complex multi-stage timelines, pinned scroll storytelling, SVG morphing (verify Standard License terms).
   - **Native mobile platform feel:** gate hover effects with `@media (hover: hover) and (pointer: fine)`, clear `-webkit-tap-highlight-color`, use `touch-action` on drag axes, and respect `100dvh`/`100svh`.
4. **Guarantee interruption safety, accessibility & cleanup.** Every interactive animation must survive mid-flight reversal without snapping or stacking (avoid CSS `@keyframes` on gesture targets). Collapse choreography cleanly under `prefers-reduced-motion: reduce` (keep instant opacity/state clarity, drop travel/bounce/delays; keep direct 1:1 pointer tracking). Clean up listeners, observers, and timelines on unmount.
5. **Verify on real interaction, not assumptions.** Use the [interaction review matrix](references/interaction-review.md) to test rapid open/close reversals, tab switches, mobile touch feel, and reduced motion. Scrub recordings or multi-frame captures to verify whether a stagger feels like a wave or a slow queue.

## Deliverables

Deliver the motion choreography map (element, role, trigger, relationship, curve/spring, interruption policy), implementation, reduced-motion & cleanup verification, and interaction/frame evidence. For formal project delivery rules, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** interactive UI polish, choreographed web entrances, gesture-driven drawers/cards, shared layout transitions, scroll storytelling, SVG/microinteraction engineering.
- **Do not use for:** exporting standalone rendered MP4 video files (`code-driven-motion-storytelling`).
- Load [worked scenario](references/worked-scenario.md) only when a concrete example is needed.
