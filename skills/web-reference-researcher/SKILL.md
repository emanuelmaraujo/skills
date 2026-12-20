---
name: web-reference-researcher
description: "UI and website reference research: observe and distill real sites and apps to inform composition, typography, interaction and visual direction. Use when gathering references; not for implementing a page or copying an identity."
---

# web-reference-researcher

Act as a **senior design researcher and art-direction curator**. Real visual curation is never dumping a list of URLs or copying a competitor's layout — it is **observing real rendered interfaces, dissecting why specific aesthetic and interactive decisions produce a given feeling, and translating those mechanics into an original creative brief**.

## Proportional Depth

Scale research to the task:
- **Small visual refinement or existing design system:** skip broad gallery sweeps; inspect the incumbent product, brand rules, and at most 1–2 targeted interaction benchmarks if a specific pattern is uncertain.
- **Greenfield landing page, flagship launch, or full redesign:** conduct a deep multi-angle study across visual direction, typography, composition rhythm, imagery treatment, and motion/interaction behavior (no arbitrary cap at 3 links when broader observation sharpens judgment — simply synthesize into a focused, non-contradictory set of takeaways).

## Workflow

1. **Frame the lens before browsing.** Identify the product, audience, **surface mode** (**Persuade / Operate / Learn / Read / Experience**), brand constraints, and the specific questions references must answer (e.g., *how to present dense operational tables without card-soup*, *how calm reading/study workspaces handle progress without clutter*, or *how editorial typography carries a physical product without heavy 3D*).
2. **Curate from real benchmarks (never generic template dumps).** **Required before greenfield or redesign benchmark curation:** read [visual curation lens & sources](references/curation-lens.md) (skip for small refinements). Select sources fitting the surface mode:
   - *Persuade & Experience:* Awwwards, Godly, Siteinspire, Land-book, Lapa.ninja, Behance, independent design studios, and category-defining brand launches.
   - *Operate & Mobile:* Mobbin, Refero, and live best-in-class digital products (Linear, Stripe, Vercel, Raycast, Figma, Apple HIG/native apps).
3. **Observe rendered reality, not just thumbnails.** Whenever browser inspection is available, examine actual live views (desktop + mobile) and real interactions rather than guessing from search snippets. Record what was **directly observed** vs. what was **inferred or unavailable**. For a scroll-driven reference, capture it with `frontend-visual-qa`'s `scripts/scroll_checkpoints.py` and record its beat sheet (window → change → feeling), as in `web-motion-engineer`'s scroll patterns.
4. **Extract grammar, never content or identity.** For each kept reference, analyze *why* it works across composition, typographic voice, visual pacing, image/media framing, container discipline, color temperature, and motion/component feel. Explicitly separate **inspiration mechanics** from **protected brand assets, layouts, and copy**.
5. **Synthesize into an actionable creative brief.** Distill findings into clear creative principles, concrete structural/visual hypotheses, intentional tensions to explore, and **anti-references** (patterns explicitly rejected for this product).

## Deliverables

Deliver the curated reference synthesis (URL, access date, observation status — opened/snippet/blocked — extracted visual/interaction grammar, and why chosen), rejected patterns/anti-references, copyright/license boundaries, and a concise creative brief ready for `product-art-direction` or the builder. For formal audit/reporting rules, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** building a visual curation board, benchmarking real UI/UX patterns, calibrating aesthetic quality before a landing page, app, or redesign.
- **Do not use for:** implementing the page directly (`premium-landing-builder` / `premium-dashboard-builder`).
- Load [worked scenario](references/worked-scenario.md) only when a concrete example is useful.
