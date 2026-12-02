# Operational UI craft, tables, charts, and stack notes

Reference for **Operate**-mode interfaces: SaaS apps, admin consoles, analytics, and multi-panel tools.

## 1. Visual Craft for High-Frequency Workspaces

- **Surface hierarchy without card clutter:** build depth from subtle tonal shifts (sidebar → canvas → elevated popover/drawer) and crisp hairline borders (`rgba(0,0,0,0.08)` on light / `rgba(255,255,255,0.08)` on dark) rather than heavy resting shadows on every panel.
- **Typographic discipline in UI chrome:** explicitly style toolbar buttons, tabs, table headers, badges, inputs, and status bars — never leave controls at browser defaults. Use `font-variant-numeric: tabular-nums` on every column of currency, counts, IDs, and timestamps so digits align vertically while scanning.
- **Color as signal, not decoration:** keep 90%+ of the workspace in calm neutrals so status indicators (success, warning, destructive, active selection) and the primary action stand out instantly. Pair status color with text labels or shape so meaning never relies on color alone.
- **Tables that feel effortless:**
  - Sticky header during scroll; right-align numbers and currency, left-align text; clear sort direction indicators.
  - Row hover highlight (gated to `@media (hover: hover)`) + unmistakable selected-row state + keyboard navigation where operators triage queues rapidly.
  - Truncate extreme strings safely (`text-overflow: ellipsis` + full value in title/detail panel) without breaking column rhythm.
  - Inline contextual actions or clean bulk action bar appearing only when rows are selected.

## 2. Data Visualization & KPI Restraint

- **Match chart form to the analytical question:** bars for discrete comparisons, lines/area for continuous time series, stacked/grouped bars for composition over time, scatter for correlation, sparklines for inline trend context. Avoid 3D charts, decorative gauges, or pie charts with >4–5 slices.
- **Direct labeling & quiet chrome:** light subtle gridlines (or none when direct labels suffice), clean axis units, interactive hover/focus tooltips showing exact values, and accessible text/table alternatives.
- **KPI strips without bloat:** place 3–5 genuinely actionable metrics in a compact horizontal strip with comparison context (e.g., vs. prior 7 days, baseline denominator) rather than giant decorative cards consuming the entire first screen above the actual work table.

## 3. Full HD & Responsive Operational Ergonomics

- **Full HD (`1920×1080`) utilization:** operational shells should breathe on wide screens — scale spacing and type proportionally with `rem` (e.g. a fluid root scale such as `html { font-size: clamp(100%, 0.54vw + 0.5375rem, 125%); }` when appropriate for the project's stack) and let tables/split-view panels expand instead of hard-capping the entire app at `1200px`. Keep narrow containers (`max-w-2xl` / `~65ch`) specifically for forms, settings prose, and modals.
- **Mobile operational UX:** use `height: 100dvh`, safe-area insets (`env(safe-area-inset-*)`), sticky compact filter trigger opening a bottom sheet, stacked card-row anatomy showing the 3–4 highest-priority fields plus primary action, and `touch-action: manipulation` on taps.
- **Perceived speed:** zero animation on 100+/day keyboard shortcuts, filter typing, and rapid row selection; use instant layout-matched skeletons for async fetches and optimistic feedback where safe.

## 4. Next.js Disposable Local Stack Hygiene

When verifying a Next.js dashboard against a disposable local backend:
- Reuse the project's launcher or pass local API URL and public client key via process environment without modifying `.env.local`.
- Confirm allowed origin (scheme, host, port); pass public variables at build time too for `next start`.
- Verify both a restricted test user (confirming visible permission-denied UI and zero leaked privileged payload) and an authorized role on populated routes.
