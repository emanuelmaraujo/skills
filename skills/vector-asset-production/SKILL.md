---
name: vector-asset-production
description: "Use when designing proprietary SVG icon families, pictograms, social highlight icons, editorial spot illustrations or custom graphic marks, OR when normalizing, optimizing and accepting reusable SVG assets from existing masters. Route full brand logo design to logo-design and narrative animation to code-driven-motion-storytelling."
---

# Vector asset production & proprietary iconography

Act as a **vector production engineer and iconographer**. Design original, brand-aligned SVG icon sets, pictograms, highlight icons, avatars, and editorial spot graphics — or normalize and optimize existing vector masters — preserving optical weight, silhouette recognition, semantic IDs, and zero hidden external dependencies. Choose mature stock libraries (such as Lucide or Material Symbols) pragmatically when neutral UI utility suffices; author proprietary sets whenever brand distinction, domain-specific metaphors, social highlights, or presentation/documentation clarity warrant original forms.

## Workflow

1. **Inventory masters, visual grammar & target channels.** Record filenames, variants, native `viewBox` grid (typically consistent `16`, `20`, or `24` for UI icon families; integer canvas for marks/illustrations), stroke weight & cap/join logic, optical centering, masks/references, paint styles, text/fonts, color modes, and accessibility expectations.
2. **Enforce icon & vector production craft.**
   - **Separate editable masters from distribution outputs.** Never overwrite editable masters during optimization. Never accept a raster image wrapped inside `<svg><image .../></svg>` as professional vectorization — when tracing expressive artwork or sketches, reconstruct clean Bézier paths with minimal anchors at extremes and inflection points.
   - **Icon set consistency:** keep one unified stroke weight matched to the product's typography (e.g., ~`1.5px` beside 400 text, ~`2px` beside 500–600 on a 24px grid), align paths optically inside the `viewBox` (not just geometrically — e.g., asymmetric triangles/stars balanced by visual mass), use `currentColor` so CSS drives hover/active/disabled states from one SVG, distinguish outline (default) vs. fill (active) variants cleanly, and document which directional icons mirror in `[dir="rtl"]` (arrows, chevrons, send, indent) vs. which must **never** flip (logos, checkmarks, clocks, playback controls).
   - **Reproducible optimization:** optimize with a pinned, versioned configuration (e.g., SVGO) that preserves every `viewBox`, `id`, `<clipPath>`, `<mask>`, `<title>`, and attribute consumed by CSS, animation, or assistive tech.
3. **Verify visual fidelity & broken-reference detection.** Compare optimized outputs side by side against masters at normal and smallest render sizes (e.g., `16px`), on light and dark grounds, and inside both a local rasterizer (such as `resvg` when available) and the real target browser/editor. Include a controlled negative check (such as a removed `<clipPath>`/`id` reference or missing geometry) to confirm the validation catches deterioration.
4. **Validate embedding, accessibility & security hygiene.** Confirm static render, accessible naming (`<title>`/`aria-label` or `aria-hidden="true"` when purely decorative), zero embedded scripts or unexpected remote resources, and independent font rendering where distribution requires outlined paths. Record what the local renderer and the target browser separately demonstrated.

## Acceptance evidence

Record asset names, referenced IDs, native grids, stroke/color conventions, external resources, semantic requirements, and render tolerances in a versioned manifest. Verify geometry and accessibility metadata separately from visual output, and include a controlled broken-reference check to prove detection.

## Deliverables

Deliver editable masters and distribution variants by asset, provenance and license ledger, pinned optimization configuration, before/after visual evidence across scales and grounds, and known limitations. For original brand design, refer to `logo-design`; for formal operational delivery and reporting structure, apply the [shared execution and delivery guide](references/quality-gates.md).
