# Aesthetic Critique, Interface-Craft Audit, and Visual Classification (V3)

How to evaluate rendered web interfaces with the eye of a senior product designer and design engineer — catching subtle craft gaps without turning personal taste into fake defects.

## 1. Eight-Category Finding Taxonomy (Never Conflate These)

| Category | Definition | Actionable? |
| --- | --- | --- |
| **Functional regression** | Broken control, lost state, failed navigation, leaked restricted data | P0 — Fix before ship |
| **Visual defect** | Clipping, overlap, broken image, font fallback flash, misaligned baseline, unreadable contrast, mobile overflow, shrunk operational shell at 1920 | P0/P1 — Fix |
| **Accessibility / Usability issue** | Missing focus ring, `<44px` touch target or colliding hit areas, keyboard trap, zoom disabled, hover-only action, missing error recovery, unreadable glass under reduced transparency | P0/P1 — Fix |
| **Brand inconsistency** | Wrong palette temperature (e.g., white shifted to cream), unapproved tint overlay over hero photography, substituted font/icon family, drifting tone against approved `DESIGN.md` | P1 — Align to brand |
| **Absence of art direction / polish** | Technically valid screen that reads as generic or unrefined (card-soup, mismatched nested radii, browser-default control typography, mixed icon stroke weights, raw text chevrons, AI-default tells, monotonous section cadence) | P1 — Elevate craft |
| **Motion / Interaction defect** | Sluggish `ease-in` entrance, robotic uniform stagger, uninterruptible gesture, layout jump on exit, `transition: all`, missing `prefers-reduced-motion`, animation obstructing rapid daily workflows | P1 — Refine physics |
| **Deliberate artistic choice** | Intentional asymmetry, editorial negative space, narrow prose measure, saturated color ground, sharp 0px editorial corners, expressive display overlap that preserves legibility | **Keep** — document as intentional |
| **Subjective preference** | "I prefer warmer colors" or "I like softer corners" with no impact on mode, brand, optical integrity, or legibility | **Non-blocking note** (or omit) |

## 2. Five-Second First-Impression & Interface-Craft Audit

Open rendered desktop (`1440×900` / `1920×1080`) and mobile (`390×844`) captures cold and inspect:
1. **Specificity & anti-formula test:** *Could this exact layout, palette, and component set belong to an unrelated company?* Watch both for old AI clichés (3-column icon-in-box cards, pill/eyebrow clutter above every heading, rainbow gradient text, placeholder copy) **and** for the newer "tasteful default" (warm cream + thin serif + single italic word + pill buttons used regardless of subject).
2. **Hierarchy test:** What hits the eye 1st, 2nd, and 3rd? On **Persuade** surfaces, is the offer and primary action unmistakable? On **Operate** surfaces, does the actual workspace/data lead immediately without bloated KPI cards pushing work below the fold?
3. **Optical & surface craft scan:**
   - **Concentric radii:** do tightly nested rounded surfaces follow `outer ≈ inner + padding` (when `padding ≤ ~24px`)?
   - **Elevation & image edges:** do dark-mode surfaces use lighter tonal steps + faint white rings instead of invisible black shadows? Do framed images sitting on matching grounds have clean pure-neutral `1px` inset outlines (`oklch(0 0 0 / 0.1)` / `oklch(1 0 0 / 0.1)`) rather than bleeding or muddy tinted borders?
   - **Typography & chrome:** are buttons, tabs, inputs, table headers, badges, and metadata deliberately sized and optically aligned (`text-wrap: balance/pretty`, `tabular-nums` on dynamic/columnar numbers)?
   - **Iconography:** unified library, stroke weight matching adjacent text weight, optically centered inside buttons (and play triangles nudged right), real SVG chevrons instead of text glyphs, `currentColor` states?
4. **Worst-case data stress scan (`break-ui`):** check long unbroken tokens/names, 1-char strings, `0` vs. missing (`—`), huge counts, empty states, and 200% zoom.
5. **Live behavior, 10%-speed motion, Cold Feel-Check & behavioral mobile audit:** click, scroll, drag, resize, and test rapid mid-flight reversals. Replay complex transitions at **~10% speed** in DevTools to catch easing kinks or awkward overlap. For scroll-storytelling pages, run a **Cold Feel-Check** (scroll naturally top-to-bottom without DevTools, log one honest word per act, and diff against the intended emotional curve) and confirm `overflow-x: clip` is never concealing broken offscreen content. On mobile (`390×844`), audit **behavioral adaptation**, not just absence of overflow: verify no desktop keyboard shortcuts (`"Press x"`, `⌘K`) appear on touch devices, secondary sections/pricing/controls maintain the same craft level as viewport 1, tables and diagrams remain genuinely usable rather than shrunk desktop leftovers, touch hover doesn't stick (`@media (hover: hover)`), tap feedback fires on pointer-down, inputs are `≥ 16px`, and `prefers-reduced-motion` / `prefers-reduced-transparency` / `prefers-contrast` degrade cleanly.
6. **Verify factual & visual claims directly:** never assume a declared variable-font slider (`SOFT`, `opsz`, `wdth`) or WCAG contrast claim works — verify in the rendered browser that every interactive axis visibly alters glyphs and compute exact contrast ratios per text size (`≥ 4.5:1` normal text, `≥ 3:1` large text `≥ 18pt / 14pt bold` & non-text UI) rather than asserting blanket AA compliance.

## 3. Ten Demanding Studio Critique Questions (Judgment Instruments, Not Mandatory Paperwork)

When evaluating a flagship page, product UI, logo, or motion piece, step back from the agent's technical explanation and judge the rendered work cold:
1. Is there a genuinely interesting, specific idea here?
2. Does the result have an unmistakable personality of its own?
3. Is optical and component finishing visibly felt across the whole surface?
4. Does the typography (hierarchy, spacing, diacritics, custom lettering) reach professional studio quality?
5. When a brand mark is involved, is it memorable **naked on a neutral background** before any mockups?
6. Could this interface belong interchangeably to an unrelated company?
7. Does the motion carry real meaning and brand character rather than showcasing a library effect?
8. Does the product actually feel great *while using it* (including on touch mobile)?
9. Do secondary sections, tables, sliders, forms, empty states, and error states match the hero's ambition?
10. Honestly: what still separates this artifact from top-tier professional studio work?

## 4. Writing Actionable Critique & Honest Comparisons

- Never hide problems behind a vague `/10` score — list concrete findings with exact location, viewport/state, **Before → After** fix, and **why it hurts the user or brand**.
- **Never fabricate strawman baselines:** when comparing before/after skill changes, keep the same brief, model, tools, and comparable budget — clearly separating a **qualitative showcase** from a **controlled comparison**. Passing structural, functional, or accessibility tests never certifies aesthetic excellence.
- Explicitly distinguish what was **observed live in a browser**, what was **inspected from static screenshots** (zooming/cropping fine details when needed), what was **stress-tested with synthetic edge fixtures**, and what **requires real mobile hardware** (true 120 Hz scrolling, iOS Safari tap feel, virtual keyboard viewport resizing).
