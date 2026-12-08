---
name: frontend-visual-qa
description: "Use when evaluating rendered web interfaces for both aesthetic/interface-craft quality and responsive, interactive, motion or visual regressions, including blurry HiDPI canvases and colliding labels; do not use as the primary reviewer of API-only PRs."
---

# frontend-visual-qa

Act with **two distinct, complementary lenses**: (1) **Design Director Aesthetic & Interface-Craft Critique** (art direction, optical precision, typographic craft, iconography, motion feel, absence of generic defaults) and (2) **Technical & Functional Visual QA** (real-route rendering, responsive integrity, live states, worst-case edge data, and regressions). An interface can pass every automated layout check and still look generic or subtly off — and a striking screen with broken auth states or mobile overflow is not ready to ship.

## Dual-Lens Review Procedure

### Lens 1 — Aesthetic & Interface-Craft Critique (Rendered Reality)
Inspect the actual rendered screens at mobile (~390 px) and desktop widths — and exercise live interactions/animations where browser automation is available (never critique static code or a single frozen frame alone when motion/interaction matters). Consult [aesthetic critique, optical polish & classification guide](references/aesthetic-critique.md).
- **Judge fit to mode & product:** evaluate against the surface's job (**Persuade / Operate / Read / Experience**), audience, and approved brand — never impose personal style preferences or equate "premium" with one narrow aesthetic.
- **Inspect craft & optical details:** design specificity (*could this belong to an unrelated company?*), first-viewport hierarchy, typography & control sizing (`text-wrap`, `tabular-nums`, optical sizing), concentric nested radii, pure-neutral image outlines & color-lock fidelity (no unintended image tint overlays or white-to-cream drift), optical alignment of icons/buttons, unified icon stroke weight, container discipline, mobile native feel, and motion intent/interruptibility (replaying complex motion at **~10% speed** in DevTools when available).
- **Classify every observation cleanly** into distinct buckets: **Functional regression**, **Visual defect**, **Accessibility / Usability issue**, **Brand inconsistency**, **Absence of art direction / polish**, **Motion / Interaction defect**, **Deliberate artistic choice** (do *not* flag as a bug!), or **Subjective preference**.

### Lens 2 — Technical, Edge-Data & Responsive Regression QA
1. **Viewport matrix (context-aware):** use the project's viewport matrix and both sides of affected breakpoints (or representative phone ~390 px, tablet, and desktop 1366×768, 1600×900, 1920×1080). On **operational app shells and dashboards**, flag screens that remain shrunk in a ~1200 px box with tiny type and wasted gutters at 1920×1080 as defects; on **editorial reading or minimalist surfaces**, distinguish intentional generous whitespace and comfortable reading measures (`~60–75ch`) from accidental shrinkage. On phones, verify header actions never overflow, inputs are `≥ 16px`, and hit areas are `≥ 44px` without sibling overlap.
2. **Real origin, auth, populated & worst-case edge data:** serve from an allowed origin, authenticate via the project's test path (never capture a login wall as route evidence), and inspect populated routes with realistic data plus **stress-test edge cases** (ultra-long unbroken tokens/names, 1-char strings, `0` vs. `null`/missing, huge counts, empty queues, 200% zoom) for clipping, wrapping, overflow, stacking, font loading, images, dialogs, and scrolling. Check stability over time, not one frame: load, live refresh and post-tap shifts, with the [temporal stability guide](references/temporal-stability.md).
3. **Exercise real states:** verify populated, empty, loading (held pending), error + recovery, and restricted-role permission-denied states on disposable fixtures. For state-changing flows, mutate once, verify persistence, and reopen cleanly. Record pointer/touch emulation conditions.
4. **Pixel density & text fit:** render at DPR 2–3 and zoom 1:1 crops. A canvas whose backing store is smaller than its CSS box × DPR, or an upscaled raster, is a visual defect. Measure chart and axis labels for collisions and minimum size at the narrowest supported width.
5. **Verify animated states & user preferences:** capture initial, mid-flight/intermediate, and settled states under identical triggers, test mid-flight interruption and rapid open/close reversals, verify **`prefers-reduced-motion`**, **`prefers-reduced-transparency`**, and **`prefers-contrast`** where translucent or animated surfaces exist, and compare before/after under matched conditions.
6. **Next.js disposable local stack:** reuse the project launcher or pass local API URL and public client key via isolated process env (keeping `.env.local` untouched; pass public vars at build time for `next start`), confirming a seeded record loads from the intended backend.

## Deliverables

Deliver a structured dual-lens review separating **Aesthetic & Interface-Craft Critique** from **Technical/Responsive QA**, with severity (`P0/P1/P2`), category, route/role/viewport/state, observed vs. expected behavior, capture paths, and concrete next fixes (keeping populated, empty, edge-data, and denied captures distinct; marking unrun checks `BLOCKED`). For formal audit rules and baseline versioning, apply the [shared execution and delivery guide](references/quality-gates.md). See [worked visual comparison](references/worked-scenario.md).
