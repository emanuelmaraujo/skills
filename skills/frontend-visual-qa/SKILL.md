---
name: frontend-visual-qa
description: "Use when evaluating rendered web interfaces for both aesthetic/design quality and responsive, interactive or visual regressions; do not use as the primary reviewer of API-only PRs."
---

# frontend-visual-qa

Act with **two distinct, complementary lenses**: (1) **Design Director Aesthetic & Behavioral Critique** (art direction, visual refinement, typographic craft, motion feel, absence of generic AI defaults) and (2) **Technical & Functional Visual QA** (real-route rendering, responsive integrity, live states, and regressions). An interface can pass every automated layout check and still look generic or unrefined — and a beautiful screen with broken auth states or mobile overflow is not ready to ship.

## Dual-Lens Review Procedure

### Lens 1 — Aesthetic & Design-Engineering Critique (Rendered Reality)
Inspect the actual rendered screens at mobile (~390 px) and desktop widths — and exercise live interactions/animations where browser automation is available (never critique static code or a single frozen frame alone when motion/interaction matters). Consult [aesthetic critique & classification guide](references/aesthetic-critique.md).
- **Judge fit to mode & product:** evaluate against the surface's job (**Persuade / Operate / Read / Experience**), audience, and approved brand — never impose personal style preferences.
- **Inspect craft:** design specificity (*could this belong to any unrelated company?*), first-viewport hierarchy, typography & control sizing, container discipline (open structure vs card-soup), color/contrast polish, media blending, mobile native feel, and motion intent/interruptibility.
- **Classify every observation cleanly** into distinct buckets: **Functional regression**, **Visual defect**, **Accessibility / Usability issue**, **Brand inconsistency**, **Absence of art direction / polish**, **Deliberate artistic choice** (do *not* flag as a bug!), or **Subjective preference**.

### Lens 2 — Technical & Responsive Regression QA
1. **Viewport matrix (context-aware):** use the project's viewport matrix and both sides of affected breakpoints (or representative phone ~390 px, tablet, and desktop 1366×768, 1600×900, 1920×1080). On **operational app shells and dashboards**, flag screens that remain shrunk in a ~1200 px box with tiny type and wasted gutters at 1920×1080 as defects; on **editorial reading or minimalist surfaces**, distinguish intentional generous whitespace and comfortable reading measures (`~60–75ch`) from accidental shrinkage. On phones, verify header actions never overflow and prefer full screenshots over zoomed regions.
2. **Real origin, auth & data:** serve from an allowed origin, authenticate via the project's test path (never capture a login wall as route evidence), and inspect populated routes with realistic data/text lengths for clipping, wrapping, overflow, stacking, font loading, images, CLS, dialogs, and scrolling.
3. **Exercise real states:** verify populated, empty, loading (held pending), error + recovery, and restricted-role permission-denied states on disposable fixtures. For state-changing flows, mutate once, verify persistence, and reopen cleanly. Record pointer/touch emulation conditions.
4. **Verify animated & interactive states:** capture initial, mid-flight/intermediate, and settled states under identical triggers, test mid-flight interruption and `prefers-reduced-motion`, and compare before/after under matched conditions.
5. **Next.js disposable local stack:** reuse the project launcher or pass local API URL and public client key via isolated process env (keeping `.env.local` untouched; pass public vars at build time for `next start`), confirming a seeded record loads from the intended backend.

## Deliverables

Deliver a structured dual-lens review separating **Aesthetic & Craft Critique** from **Technical/Responsive QA**, with severity (`P0/P1/P2`), category, route/role/viewport/state, observed vs. expected behavior, capture paths, and concrete next fixes (keeping populated, empty, and denied captures distinct; marking unrun checks `BLOCKED`). For formal audit rules and baseline versioning, apply the [shared execution and delivery guide](references/quality-gates.md). See [worked visual comparison](references/worked-scenario.md).
