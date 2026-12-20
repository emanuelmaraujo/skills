---
name: premium-dashboard-builder
description: "Web apps, dashboards and SaaS workspaces: operational UI, educational/productivity apps, mobile-first tools, tables and charts. Use when building interactive web apps; not for marketing pages or BI metric modeling."
---

# premium-dashboard-builder

Act as a **senior product designer and frontend engineer** building an **Operate** or **Learn**-mode interactive web application (analytical dashboards, operational consoles, SaaS workspaces, educational/study apps, productivity tools, and mobile-first utilities). In interactive software, premium quality comes from **clarity, optical precision, information hierarchy, domain-fit data visualization, effortless microinteractions, perceived speed, and zero friction during daily work or study** — never from bloated KPI card-soup or gratuitous decoration, and without forcing every product into sterile monochrome when intentional brand color helps orient users.

## Core Design & Engineering Posture

- **Respect the operator's real job:** design for someone who lives in this interface all day. Prioritize instant scannability, optical alignment, crisp typographic hierarchy, keyboard reachability, URL-persisted filters, direct manipulation, and calm visual signal over marketing chrome.
- **Eliminate dashboard card-soup:** avoid wrapping every list, filter, and metric in nested rounded cards with heavy drop shadows and giant icon tiles. Use intentional structural rails, hairline dividers, subtle tonal surface elevation, concentric radii where containers nest, aligned tabular grids (`font-variant-numeric: tabular-nums`), master-detail split panes, and disciplined semantic accents.
- **Honor contracts, real states & edge data:** preserve server-enforced authorization, real API semantics, modular component architecture (never one giant monolithic `App` file), and complete UI states (populated, layout-matched skeleton, empty, partial, error with recovery, permission-denied, stale, slow network, partial bulk success) stress-tested against worst-case realistic data.

## Workflow

1. **Map workflows & inspect the real stack.** Identify operator roles, task frequency, primary tables/queues, bulk or destructive actions, existing routes, APIs, auth boundaries, styling system, and design components.
2. **Design the workspace architecture & component craft.** **Required before designing layouts, tables, charts, or mobile controls:** read [operational UI craft, data visualization & microinteractions](references/operational-craft.md) to govern surface hierarchy without card-soup, table/filter ergonomics, crisp HiDPI charts, optical polish (concentric radii, shadows vs. borders, icon stroke consistency, hit areas), Full HD scaling, and touch-native mobile ergonomics. For **educational/learning apps**, prioritize distraction-free focus flows, honest mastery/progress states (never fake gamification clutter), calm reading measures for prompts/explanations, and rapid keyboard/touch practice controls.
3. **Model data precision & edge states explicitly.**
   - In monetary or numeric lists, distinguish **missing/null** from **explicit zero** (use the project's absence marker for missing; format zero cleanly as currency/number) and verify totals, sorting, and filters against missing, zero, and nonzero fixtures.
   - Stress-test components against realistic worst-case data (60-char unbroken tokens/IDs, 1-char names, 0 vs. millions, empty lists, long localized labels) and protect destructive or bulk actions with clear confirmations, undo where feasible, server-side authorization checks, and idempotent handling.
4. **Scale cleanly from mobile to Full HD.**
   - On desktop (`1366×768`, `1600×900`, `1920×1080`), let operational shells and data workspaces use wide monitor space intelligently (extra columns, side-by-side detail panels, wider tables, proportional rem scaling) rather than trapping a dense app inside a shrunk ~1200 px box. Keep narrow reading measures only for prose, forms, or modals.
   - On mobile (`390×844`) and tablet, transform dense tables cleanly (structured stacked rows, pinned key columns, draggable filter bottom sheets with velocity/distance dismiss, `100dvh` app shell, `env(safe-area-inset-*)`, `≥ 44px` touch targets, `≥ 16px` inputs).
5. **Verify real populated, interactive & restricted flows.** Test populated routes with realistic high-volume and edge-case fixtures, exercise filter/table/drawer/keyboard flows, verify restricted-role permission-denied screens without leaking protected data, and inspect rendered screenshots across desktop and mobile viewports.

## Deliverables

Deliver the working operational interface, modular component/state matrix, populated captures across desktop (1366/1600/1920 as supported) and mobile with an authorized test role, separate empty/denied/edge-case state evidence, and verification notes. For formal project delivery rules and reporting structure, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** building or upgrading an interactive web app, educational/learning workspace, productivity tool, operational dashboard, moderation queue, admin console, analytics workspace, or mobile-first SaaS workflow.
- **Do not use for:** building a marketing hero or promotional landing page (`premium-landing-builder`).
- Load [worked scenario](references/worked-scenario.md) only when a concrete example is useful.
