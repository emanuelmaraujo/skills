---
name: premium-dashboard-builder
description: "Use when implementing data-heavy administrative dashboards, tables, workflows and operational interfaces; not for marketing landing pages."
---

# premium-dashboard-builder

Apply the [shared execution and delivery guide](references/quality-gates.md) first.

## Project context

Identify operator roles, frequency of use and critical decisions. Select the interface patterns that fit the available data and required actions.

## Goal
Optimize information hierarchy, operational speed, trust and safe actions; aesthetics support task completion.

## Procedure
1. Map top user jobs, roles, critical data and decision frequency; inspect current routes, APIs, auth and design components.
2. Define information architecture, navigation labels, page hierarchy, filters, search and state persistence in URL where appropriate.
3. Design representative real-data layouts including skeleton, empty, partial, error, permission-denied, stale and slow-network states.
4. In monetary lists, distinguish a missing amount from an explicit zero. Use the project's absence label or placeholder and format zero as currency. Verify rendering, totals, filters and sorting with missing, zero and nonzero fixtures, preserving the contract's meaning for each. Ensure tabular density, keyboard focus, touch targets, responsive overflow and readable chart alternatives.
5. For destructive/bulk actions, add confirmations, permissions and idempotent request handling appropriate to existing APIs.
6. Make desktop proportional to the monitor. Size spacing, type and components in rem (or the project's scale tokens) so a fluid root size, such as `html { font-size: clamp(100%, 0.54vw + 0.5375rem, 125%) }`, grows the whole interface from 1366 px to Full HD. Avoid fixed `px` font sizes and page caps near 1200 px; keep a reading width only for long prose and forms, and let operational screens use the extra width (more columns, side-by-side panels, wider lists). Verify 1366×768, 1600×900 and 1920×1080, plus phone and tablet, and keep breakpoints in the units the framework resolves against the browser default.
7. For Next.js against a disposable local stack, reuse the project launcher or pass the local API URL and public client key in the Next.js process environment. Leave `.env.local` untouched, verify the allowed origin, and set public variables at build time when using a production build. Validate with realistic high-volume and long-text fixtures. Open critical routes such as Orders as a restricted test user. Check the visible permission-denied state, safe navigation and absence of protected data, then exercise an allowed role. Instrument critical actions without sensitive data.

## Acceptance evidence

Cross data and permission states with pagination, totals, exports and bulk outcomes. Exercise zero and absent values separately, denied export, and a fixture where only some bulk items succeed. Keep persisted and pending effects visible after a retry.

## Deliverables
Include populated captures of changed data routes at the required viewports with an authorized test role. Keep empty and denied states as separate evidence. Mark missing populated evidence BLOCKED. Use the shared report. Page map, components, interaction specification, state matrix, authorization assumptions, visual QA and functional test evidence.

## Specific constraints
Verify backend behavior through its normal entry points. Enforce authorization on the server and avoid sending privileged data to restricted sessions.

## Activation boundary and worked pattern
- **Use for:** Task: implement a promotions moderation queue and filters.
- **Do not use for:** Not this task: add a marketing hero section.
- Load [worked scenario](references/worked-scenario.md) only when the task needs a concrete example or output structure.
