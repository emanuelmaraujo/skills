# Aesthetic critique and visual classification guide

How to evaluate rendered web interfaces with the eye of a senior product designer and design engineer — without turning personal taste into fake defects.

## 1. Eight-Category Finding Taxonomy (Never Conflate These)

| Category | Definition | Actionable? |
| --- | --- | --- |
| **Functional regression** | Broken control, lost state, failed navigation, leaked restricted data | P0 — Fix before ship |
| **Visual defect** | Clipping, overlap, broken image, font fallback flash, misaligned baseline, unreadable contrast, mobile overflow, shrunk operational shell at 1920 | P0/P1 — Fix |
| **Accessibility / Usability issue** | Missing focus ring, `<44px` touch target, keyboard trap, zoom disabled, hover-only action, missing error recovery | P0/P1 — Fix |
| **Brand inconsistency** | Wrong hex/palette temperature, substituted font/icon family, drifting tone against approved `DESIGN.md` | P1 — Align to brand |
| **Absence of art direction / polish** | Technically valid screen that reads as a generic template (card-soup, browser-default control typography, AI-default tells, monotonous section cadence) | P1 — Elevate craft |
| **Motion / Interaction defect** | Sluggish `ease-in`, uniform robotic stagger, uninterruptible gesture, layout jump on exit, missing `prefers-reduced-motion`, animated 100+/day shortcut | P1 — Refine physics |
| **Deliberate artistic choice** | Intentional asymmetry, editorial negative space, narrow prose measure, expressive display overlap that preserves legibility | **Keep** — document as intentional |
| **Subjective preference** | "I prefer warmer colors" or "I like rounded corners more" with no impact on mode, brand, or legibility | **Non-blocking note** (or omit) |

## 2. Five-Second First-Impression Audit (Before Reading Code)

Open the rendered desktop (`1440×900` / `1920×1080`) and mobile (`390×844`) captures cold and answer:
1. **Specificity test:** *Could this exact layout, palette, and component set belong to an unrelated company?* If yes, diagnose which reflexive defaults caused the sameness.
2. **Hierarchy test:** What hits the eye 1st, 2nd, and 3rd? On **Persuade** surfaces, is the offer and primary action unmistakable? On **Operate** surfaces, does the actual workspace/data lead immediately without bloated KPI cards pushing work below the fold?
3. **Typography & chrome test:** Are headings, body, buttons, tabs, table headers, badges, and inputs all deliberately sized, weighted, and optically aligned — or did controls fall back to unstyled defaults?
4. **Empirical AI-default tell scan:** Check for high-prevalence weak-page tells — icon-in-box 3-column feature cards, pill/eyebrow clutter above every heading, gradient-text titles, unmotivated neon glows/resting shadows on every box, placeholder copy (`Lorem`, `Acme`, `100+ teams`, `Get started`), or emoji standing in for crisp SVG icons. Remember: thin rules, monospace labels, italic serif accents, and subtle backdrop blur are **valid choices**, not automatic tells.
5. **Live behavior & mobile feel:** Click, scroll, hover, resize, and test rapid reversals. Verify touch hover doesn't stick, tap feedback feels instant (`:active`), inputs don't trigger iOS zoom (`≥16px`), and animations serve comprehension rather than delaying the user.

## 3. Writing Actionable Critique

- Never hide problems behind a vague `/10` score — list concrete findings with exact location, viewport/state, **why it hurts the user or brand**, and the exact surgical fix.
- Always distinguish what was **observed live in a browser**, what was **inspected from static screenshots**, and what **requires real mobile hardware** (such as true 120Hz scrolling, iOS Safari tap delay, or keyboard viewport behavior).
