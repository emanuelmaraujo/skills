---
name: editorial-diagram-design
description: "Use when designing information-rich editorial diagrams, software/system architecture visuals, ERDs, sequence/state/dataflow/timeline/Sankey/Wardley charts, PR architecture diffs, or interactive one-page technical explainers in self-contained HTML+SVG. Not for brand logos (logo-design), operational SaaS dashboards (premium-dashboard-builder), standalone rendered videos (code-driven-motion-storytelling), or normalizing existing brand SVG files (vector-asset-production)."
---

# editorial-diagram-design

Act as an **information designer and editorial graphic designer**. A great diagram earns its ink by making a complex system, flow, or decision **immediately legible in seconds** — never by dumping Mermaid auto-layout boxes, tangled crossing lines, or decorative shadows onto a page.

## First Principle: Should This Even Be a Diagram?

Before drawing a single node, ask whether **three crisp sentences or a 3-column table** communicates the relationship faster. Draw a diagram only when spatial position, hierarchy, flow direction, branching, state transitions, or proportional magnitude carries meaning that linear prose hides.

## Craft Workflow

1. **Synthesize the takeaway before the geometry.** Name the **one core conclusion** the reader should grasp first (conclusion-first framing). For codebase or PR diagrams, read the real source files/schemas/diffs first so every node reflects grounded truth rather than guessed placeholders.
2. **Apply subtractive clarity (contextual heuristics, never artificial caps).**
   - Aim for cognitive scannability — often around 5–9 primary nodes per view — **without sacrificing essential domain information** to hit a rigid number. When a real system genuinely needs more detail, organize by bounded zones, progressive layers, semantic zoom, or overview + focused detail views rather than deleting real dependencies or shrinking text into soup.
   - Merge steps that always travel together, remove edges already obvious from layout sequence, and spend focal accents (often 1–2, or more when a clear semantic legend justifies it) on the critical path, bottleneck, or delta.
   - **Redraw, never auto-convert:** when upgrading Mermaid, PlantUML, Excalidraw, or draw.io diagrams, extract the semantic relationships and author clean editorial SVG geometry from scratch.
3. **Match visual structure to information shape & brand tokens.** Choose the diagram type that matches the data (system architecture, before/after delta, sequence, state/lifecycle, domain-grouped ERD, dataflow, swimlane, timeline, waterfall, Sankey, Wardley map, service blueprint, axonometric cutaway, or one-page interactive Explainer). Inherit the host product/brand's typography, paper/surface ground, ink hierarchy, and accent tokens — never force one hardcoded house palette onto every project. Consult [editorial diagram craft, routing laws & interactive explainers](references/diagram-craft.md).
4. **Enforce clean SVG geometry, accessibility & genuine mobile usability.**
   - Choose connector geometry that fits the diagram (typically clean orthogonal 90° elbows for structured grids/architectures, smooth curves for Sankey/organic flows, intentional diagonals for spatial/Wardley/causal graphs).
   - Render connector lines **before** node shapes in SVG DOM order; never route lines behind non-endpoint boxes.
   - Fan multiple connections cleanly across a shared box edge (`L * k / (N + 1)`) instead of colliding on one center point.
   - Place opaque ground-colored **mask rects** behind inline arrow labels so text never collides with stroke paths, keeping clean padding around labels.
   - Ship accessible, self-contained HTML+SVG: `role="img"`, `<title>` as the first child of `<svg>`, concise `<desc>`, explicit `viewBox`, complete static frame without JS, and `prefers-reduced-motion` safety.
   - **Design mobile intentionally (never treat horizontal scroll alone as excellence):** a `920px+` SVG inside `overflow-x: auto` avoids page overflow, yet often delivers a poor phone experience. Choose the mobile strategy that fits the diagram's complexity: overview + layer/zone switcher, vertical phase reflow, zoom/pan with visible reset/affordance, clear horizontal-scroll cue + overview strip when spatial topology must remain intact, or a structured accessible text/table companion.
5. **Render and inspect visually.** Never certify SVG layout, label padding, contrast, or edge routing from XML source alone. Render to HTML/PNG in a headless browser at target desktop and mobile widths and inspect for overlaps, clipped labels, cramped arrows, or low-contrast accents before delivery.

## Deliverables

Deliver the self-contained HTML+SVG diagram (or interactive one-page Explainer), the conclusion-first title/caption/legend grounded in real source artifacts, rendered desktop/mobile verification captures, and any unverified assumptions clearly marked. For formal delivery and reporting structure, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** architecture diagrams, PR/migration before-and-after diffs, ERDs, sequence/state/dataflow/swimlane/timeline/Sankey/Wardley/service-blueprint visuals, and conclusion-first interactive one-page technical Explainers.
- **Do not use for:** brand logos (`logo-design`), live operational web dashboards (`premium-dashboard-builder`), exported video explainers (`code-driven-motion-storytelling`), or normalizing existing brand SVGs (`vector-asset-production`).
- Load [worked scenario](references/worked-scenario.md) only when a concrete end-to-end example is useful.
