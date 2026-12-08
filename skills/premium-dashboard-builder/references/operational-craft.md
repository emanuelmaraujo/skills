# Operational UI Craft, Data Visualization, and Component Refinement (V3)

Reference for **Operate**-mode interfaces: SaaS apps, admin consoles, analytics workspaces, editors, and multi-panel operational tools.

## 1. Product Taste vs. Generic Admin Tool (Linear, Raycast, Stripe & Attio Craft)

Passing functional tests and adding clean CSS variables still yields an ordinary admin panel unless the workspace is designed as a **coherent, opinionated product** (studying the precision of *Linear*, *Raycast*, *Stripe*, and *Attio* without cloning their visual look):
- **Information hierarchy that reads in 1 second:** distinguish primary object identity (crisp weight, high contrast) from secondary operational metadata (quiet muted ink, tabular monospace for IDs/timestamps/amounts, subtle dot/pill status grammar paired with text). Cut decorative card wrappers that dilute focus — let the live workspace, list, or canvas lead immediately.
- **Integrated contextual side panels & inline fluidity:** design inspector panels, split panes, and command palettes so they share the exact grid rhythm, hairline dividers, and typographic cadence of the main canvas (feeling like one instrument rather than a bolted-on generic drawer).
- **Surface hierarchy without card clutter:** build depth from subtle tonal shifts (sidebar → canvas → elevated popover/drawer) and crisp hairline borders (`1px` subtle borders on light or dark). Reserve layered translucent `box-shadow` for elevated overlays/floating controls in light mode, and lighter surface steps + faint white rings (`0 0 0 1px oklch(1 0 0 / 0.08–0.12)`) in dark mode.
- **Concentric radii, optical alignment & product personality:** keep tightly nested rounded controls concentric (`outerRadius = innerRadius + padding` when `padding ≤ ~24px`); optically balance buttons with icons (`iconPadding ≈ textPadding - 2px`); match icon stroke weights to adjacent text weight (`~1.5px` beside 400, `~2px` beside 500–600) using one unified `currentColor` icon family; apply pure-neutral `1px` inset outlines (`oklch(0 0 0 / 0.1)` / `oklch(1 0 0 / 0.1)`) on avatars/thumbnails; and infuse **deliberate brand character** through custom domain micro-visuals, tailored typography, and calm, unmistakable primary states — never generic template blue/grey chrome.
- **Typographic discipline in UI chrome:** explicitly style toolbar buttons, tabs, table headers, badges, inputs, empty states, settings, and status bars — never leave controls or secondary states at browser defaults. Use `font-variant-numeric: tabular-nums` on every column of currency, counts, IDs, percentages, and timestamps; use `text-wrap: balance` on compact titles and `text-wrap: pretty` on short helper/empty-state copy.
- **Color as clear signal (without arbitrary neutral quotas):** keep chromatic noise disciplined so status indicators and primary actions read instantaneously — whether the workspace uses a quiet neutral ground or a richer brand-tinted palette. Always pair status color with text labels, distinct icons, or geometric symbols, and verify exact WCAG contrast ratios for every text/surface pair.

## 2. Tables, Filters, Popovers & Operational Microinteractions

- **Tables that feel effortless:**
  - Sticky header during scroll; right-align numbers and currency, left-align text; unambiguous sort direction indicators.
  - Hover highlight gated to `@media (hover: hover) and (pointer: fine)` + unmistakable selected-row state + fast keyboard navigation (`/`, `j`/`k` or arrows, `Enter`, `Esc`) for rapid queue triage.
  - Safe truncation (`text-overflow: ellipsis` + full value on detail inspector or accessible tooltip) tested against 60-char unbroken tokens and 1-char names.
  - Contextual inline actions or clean floating bulk-action bar appearing smoothly only when rows are selected (`popLayout` / zero jumpy layout shifts).
- **Live data without reflow:** polling, sockets and refetches must not move what the operator is reading or about to tap. Keep previous data on screen while refetching, fix column widths, reserve digits for growing counts, and surface new rows as a "N new" control or below the reading position instead of inserting above it. Verify across at least two refresh intervals with `frontend-visual-qa` measuring shifts after load, not only at first paint.
- **Filter bars, popovers, tooltips & drawers:**
  - Keep active filters visible as removable chips with one-click reset and URL query sync where bookmarking/sharing views matters.
  - Anchor popovers/menus to their trigger (`transform-origin`), warm up toolbar tooltips once so sibling hover is instant, and keep high-frequency keyboard/filter actions snappy (no sluggish entrance delays blocking typing or rapid selection; concise confirmation feedback is welcome when it clarifies state without slowing down).
  - Use side drawers (desktop) and draggable bottom sheets (mobile, tracking 1:1 with velocity/distance dismiss and `overscroll-behavior: contain`) so detail inspection never loses table scroll position.

## 3. Sophisticated Data Visualization & KPI Discipline

- **Match chart form to the analytical question:** bars for discrete comparisons, lines/area for continuous time series, small multiples for multi-series comparison without spaghetti clutter, stacked/diverging bars for part-to-whole or net change, scatter/heatmap for correlation/density, inline sparklines for trend context inside tables. Avoid decorative 3D charts, noisy gauges, or pie charts with >4–5 slices.
- **Honest scales, direct labeling & interactive precision:** start bar charts at zero (or clearly signal truncated axes on line charts), show units and baseline denominators (`vs. prior 7d`, `n = 1,420`), prefer direct labels and whisper-quiet gridlines, support interactive hover/keyboard crosshairs + exact tabular tooltips + cross-filtering into the detail table, and provide accessible text/table equivalents.
- **Crisp and legible on every screen:** prefer SVG for static charts. For canvas, size the backing store to the CSS box × `devicePixelRatio`, scale the context, and redraw on resize and DPR change (`ResizeObserver`, `matchMedia`). Fit axis labels to their slot: abbreviate, thin out, rotate or wrap them at narrow widths, and keep text ≥ 10 px. Confirm at ~390 px and DPR 2–3 by measuring what was drawn, not by reading the code.
- **KPI strips without bloat:** place 3–5 genuinely actionable metrics in a compact horizontal strip with comparison context and distribution/sparkline cues so the primary working view stays visible above the fold.

## 4. Full HD, Mobile Ergonomics & Stress Testing

- **Full HD (`1920×1080`) utilization:** let operational shells breathe on wide screens — scale spacing and type proportionally with `rem` (e.g. a fluid root scale when appropriate for the stack) and let tables/split-view panels expand rather than hard-capping the workspace at `1200px`. Keep narrow containers (`~60–75ch`) specifically for forms, settings prose, and modals.
- **Genuine behavioral mobile operational UX (not shrunken desktop):**
  - **Adapt instructions and controls to input modality:** gate keyboard-shortcut hints (`"Press x to select"`, `⌘K`, `j / k`) to `@media (hover: hover) and (pointer: fine)` — never display desktop keyboard instructions on a touch phone!
  - **Re-prioritize for thumb ergonomics:** use `height: 100dvh`, safe-area insets (`env(safe-area-inset-*)`), bottom-reachable primary actions / sticky filter triggers opening a tactile 1:1 draggable bottom sheet (`overscroll-behavior: contain`), structured mobile item cards surfacing the 3–4 highest-priority decision fields (replacing cramped multi-column desktop tables), `≥ 44×44px` non-colliding hit areas, `≥ 16px` inputs (never disable pinch-zoom), and `touch-action: manipulation`.
  - **Mobile data visualization:** simplify or reflow multi-column charts/timelines into tap-inspectable summaries or vertical breakdowns rather than forcing horizontal pinch-scrolling across tiny desktop grids.
- **Worst-case data stress pass (`break-ui`):** explicitly verify 0 vs. null/missing, huge numbers (`9,999,999.99`), 1-char strings, 60-char unbroken strings, empty queues, slow loading skeletons matching final row heights, and 200% browser zoom.

## 5. Next.js / React Local Stack Hygiene

- Structure complex dashboards into focused modules (app shell, reusable UI primitives, table/chart/filter feature modules, separated data/state helpers, shared tokens) rather than a single monolithic `App` file.
- When verifying a Next.js dashboard against a disposable local backend: reuse the project's launcher or pass local API URL and public client key via process environment without modifying `.env.local`; confirm allowed origin (scheme, host, port); pass public variables at build time too for `next start`; verify both a restricted test user (confirming visible permission-denied UI and zero leaked payload) and an authorized role on populated routes.
