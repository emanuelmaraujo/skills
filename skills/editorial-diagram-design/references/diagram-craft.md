# Editorial Diagram Craft, SVG Routing Laws & Interactive Explainers

On-demand craft manual for producing publication-grade HTML+SVG diagrams and conclusion-first interactive technical Explainers.

## 1. Visual Type Selector (Match Information Shape)

Pick the simplest visual grammar whose spatial axis carries the real meaning:

| Information shape | Best diagram type | Key visual discipline |
| --- | --- | --- |
| System components, boundaries, trust zones | **Layered / Zone Architecture** | Max 3–4 horizontal/vertical zones; subtle dashed/tinted boundary frames; highlight critical path only |
| Refactor, migration, or Pull Request impact | **Architecture Delta (Before → After)** | Side-by-side or unified diff coding: muted unchanged context, distinct semantic accent for added/removed/rerouted paths |
| Request/response or async handoffs over time | **Sequence / Protocol Timeline** | Lifelines top-to-bottom; align actor headers cleanly; distinguish sync solid arrows from async dashed arrows and clear return labels |
| Lifecycle, approvals, retries, failure modes | **State Machine / Lifecycle** | Clear initial/terminal markers; primary happy path straight left-to-right; error/retry loops routed cleanly below |
| Relational/document data models | **Domain-Grouped ERD** | Group tables by bounded context; show PK/FK and key attributes only (omit noisy audit columns unless relevant); clean crow's-foot or explicit `1:N` edge labels |
| Budgets, revenue splits, user drop-off, energy/token flow | **Sankey / Waterfall** | Proportional stroke widths or stacked bars with exact direct numeric labels and clear total callout |
| Cross-team workflows & customer touchpoints | **Swimlane / Service Blueprint** | Clear lane separators (frontstage vs. backstage vs. support systems) with vertical line-of-visibility rule |
| Strategic evolution & build-vs-buy positioning | **Wardley Map / 2×2 Matrix** | Meaningful labeled axes (e.g., Value Chain vertical × Evolution horizontal); avoid vague decorative quadrants |
| Complex codebase, proposal, or RFC answer | **Interactive One-Page Explainer** | Conclusion-first hero summary → primary visual diagram → concise expandable detail/drill-down sections → clear next decision |

## 2. Six Non-Negotiable SVG Geometry Laws

1. **Draw edges before nodes.** Place `<g class="edges">` earlier in the SVG DOM than `<g class="nodes">` so node fills cleanly terminate connector endpoints without messy stroke overlap.
2. **Orthogonal routing with deliberate corner radii.** Route architecture/ERD/state connectors horizontally and vertically with clean `6–10px` rounded elbows (`Q` or `A` commands). Never run diagonal lines blindly across a structured grid.
3. **Zero transit behind unrelated boxes.** A connector may never duck behind a non-endpoint box; route through dedicated gutter channels between rows/columns (`≥ 28–40px` channel width).
4. **Fanned port attachment.** When `N` connectors attach to one edge of length `L`, distribute attachment coordinates evenly at `L * k / (N + 1)` (`k = 1..N`) instead of piling multiple arrowheads onto the center point.
5. **Opaque paper-masked edge labels.** Whenever text sits over a connector, draw an opaque `<rect>` filled with the exact canvas ground color behind the `<text>` (with `4–6px` horizontal padding and `2–3px` vertical padding) so the stroke never cuts through letterforms.
6. **Typographic hierarchy & generous breathing room.** Establish 3 clear text tiers (diagram headline/conclusion, node label + short role subtitle, quiet metadata/edge labels). Never drop text below readable effective size (`~11–12px` at 1:1 desktop viewBox), and give every node generous internal padding (`12–16px`).

## 3. Color & Surface Discipline (Brand-Adaptive, Zero Clutter)

- **Inherit, don't impose:** adopt the host brand or documentation system's ground, ink, border, and accent tokens. When working standalone without a brand brief, choose a calm editorial palette (crisp paper or deep studio slate, 1–2 muted structural tints, 1 high-contrast focal accent) rather than neon rainbow boxes.
- **No heavy drop shadows or glossy gradients:** create hierarchy through stroke weight (`1px` standard vs. `1.5–2px` focal), subtle tonal fills, dashed vs. solid lines, and whitespace.
- **Semantic color restraint:** keep 80%+ of nodes neutral; reserve vivid color strictly for semantic meaning (the active data path, the bottleneck, the newly added PR service, or an error boundary) and document it in a compact inline legend.

## 4. Interactive One-Page Explainers & Cross-Diagram Drilldowns

When answering a broad architectural question, RFC, or system review, a standalone static box chart is often only half the answer. Combine diagram craft with **conclusion-first interactive structure**:
- **Above the fold:** state the verdict/takeaway in 1–2 crisp sentences before the graphic so executives and engineers grasp the answer immediately.
- **Progressive inspection (progressive enhancement):** allow optional lightweight interactions — e.g., clicking a zone/node to highlight its connected upstream/downstream paths and inspect concise code/file references, toggling *Overview ↔ Detail* tabs, or comparing *Before ↔ After* states.
- **Static, print & genuine mobile resilience:** the default unclicked HTML+SVG state MUST already tell the complete core story with zero JavaScript required and degrade gracefully under `@media (prefers-reduced-motion: reduce)`. On narrow viewports (`390px`), **never treat a clipped wide SVG inside `overflow-x: auto` as automatically good mobile UX** — pick the best fit for the diagram's real structure:
  - **Layer / zone switcher + compact overview:** show a scaled overview silhouette or clean zone tabs on mobile so readers inspect one cohesive layer at comfortable reading size without losing global context.
  - **Vertical reflow / stacked phase view:** when the diagram is sequential or layered, switch via CSS/alternate responsive layout to a clean vertical flow at narrow widths.
  - **Semantic zoom & pan (with visible reset):** for dense architectural maps or ERDs where 2D topology is essential, offer tap-to-focus / pinch-zoom / pan controls with a clear "Fit view" button and visible edge-fade scroll indicator.
  - **Accessible text/table companion:** pair complex visual maps with an expandable concise summary table or structured list for screen readers and rapid mobile scanning.

## 5. Redraw-Not-Convert & Visual QA Checklist

- **Upgrading Mermaid / PlantUML / Excalidraw / draw.io:** treat the existing source strictly as a *semantic inventory* (entities, relationships, constraints). Discard the auto-layout coordinates completely, prune redundant nodes, group by domain, and hand-author clean grid coordinates and gutters.
- **Mandatory render-and-look verification:** open the rendered HTML in a real browser (or capture PNGs at `1440px` and `390px`) and check:
  1. Are any labels clipped at box edges or SVG `viewBox` boundaries?
  2. Does any connector cross through text or an unrelated node?
  3. Are arrowheads crisp, properly oriented, and cleanly separated at shared edges?
  4. Is contrast readable (`≥ 4.5:1` for text, `≥ 3:1` for strokes/markers) in the chosen theme?
  5. Can a cold reader summarize the main takeaway in under 5 seconds?
