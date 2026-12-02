---
name: premium-dashboard-builder
description: "Use when designing and implementing data-heavy administrative dashboards, SaaS workspaces, tables, workflows and operational interfaces; not for marketing landing pages."
---

# premium-dashboard-builder

Act as a **senior product designer and frontend engineer** building an **Operate**-mode interface. In operational software, beauty comes from **clarity, visual precision, information hierarchy, scanability, perceived speed, and effortless daily work** — never from bloated KPI card-soup or gratuitous decoration.

## Core Design & Engineering Posture

- **Respect the operator's real job:** design for someone who uses this screen 50 times a day. Prioritize instant scannability, calm neutral surfaces, crisp typographic hierarchy, keyboard reachability, URL-persisted filters, and direct manipulation over decorative marketing chrome.
- **Avoid dashboard card-soup:** do not wrap every list, filter, and metric in nested rounded cards with heavy drop shadows and giant emoji/icon badges. Use clean structural rails, hairline dividers (`1px` subtle borders), aligned tabular grids (`font-variant-numeric: tabular-nums`), master-detail split panes, and one disciplined semantic accent for active focus and primary actions.
- **Honor existing contracts & real states:** preserve server-enforced authorization, real API semantics, and complete UI states (populated, skeleton, empty, partial, error, permission-denied, stale, slow network, partial bulk success).

## Workflow

1. **Map workflows & inspect the real stack.** Identify operator roles, decision frequency, primary tables/queues, bulk or destructive actions, existing routes, APIs, auth boundaries, and design components.
2. **Design the workspace architecture.** Define clear navigation, compact filter/search bars (persisting state in URL where useful), primary data views, and detail inspectors/drawers. Consult [operational UI craft & data visualization](references/operational-craft.md) for table craft, chart selection, density/Full HD workspace scaling, mobile operational ergonomics, and Next.js local-stack handling.
3. **Model data precision & edge states explicitly.**
   - In monetary or numeric lists, distinguish **missing/null** from **explicit zero** (use the project's absence marker for missing; format zero cleanly as currency/number) and verify totals, sorting, and filters against missing, zero, and nonzero fixtures.
   - Build meaningful empty, loading (skeleton matching real layout), error with recovery, and permission-denied states. Protect destructive or bulk actions with clear confirmations, server-side authorization checks, and idempotent handling.
4. **Scale cleanly from mobile to Full HD.**
   - On desktop (`1366×768`, `1600×900`, `1920×1080`), let operational shells and data workspaces use the monitor's width intelligently (more columns, side-by-side detail panels, wider tables, proportional rem typography/spacing) rather than trapping a dense app inside a shrunk ~1200 px box. Keep narrow reading measures only for long prose or focused forms.
   - On mobile (`390×844`) and tablet, transform dense tables cleanly (structured stacked rows, pinned key columns, filter bottom sheets, `100dvh` app shell, `≥ 44px` touch targets, `≥ 16px` inputs).
5. **Verify real populated & restricted flows.** Test populated routes with realistic high-volume and long-text fixtures, verify restricted-role permission-denied screens without leaking protected data, and inspect rendered screenshots across desktop and mobile viewports.

## Deliverables

Deliver the working operational interface, component/state matrix, populated captures across desktop (1366/1600/1920 as supported) and mobile with an authorized test role, separate empty/denied state evidence, and verification notes. For formal project delivery rules and reporting structure, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** building or upgrading an operational dashboard, moderation queue, admin console, analytics workspace, or SaaS table/filter workflow.
- **Do not use for:** building a marketing hero or promotional landing page (`premium-landing-builder`).
- Load [worked scenario](references/worked-scenario.md) only when a concrete example is useful.
