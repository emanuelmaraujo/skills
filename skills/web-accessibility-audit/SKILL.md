---
name: web-accessibility-audit
description: "Accessibility audit (WCAG, a11y): keyboard access, screen-reader semantics and focus behavior. Use when auditing; not as generic visual polish."
---

# web-accessibility-audit

Apply the [shared execution and delivery guide](references/quality-gates.md) first.

## Project context

Identify target users, input methods, critical journeys and applicable conformance needs. Use available tools and complement automation with manual checks.

## Goal
Audit user journeys against applicable WCAG guidance. Implement and verify fixes when requested.

## Procedure
1. Identify core journeys and relevant WCAG conformance target; review semantics and accessible names before automated tests.
2. Check keyboard-only navigation, focus visibility/order/return, dialogs, forms, validation messages, skip links and headings.
3. Inspect contrast, touch targets, zoom/reflow, pointer-only interactions, status announcements and motion preferences. Measure the actual pointer-activating area in CSS pixels. Verify hit behavior at its edges with a disposable fixture or safe interaction. Include an associated label only where it activates the same control. Exclude inert wrapper padding and areas intercepted by a different control. For a 20 px checkbox, verify whether a larger label actually toggles it. Record bounds, pointer mode, spacing exceptions and the applicable WCAG criterion or project threshold. [WCAG 2.2 Target Size](https://www.w3.org/TR/WCAG22/#target-size-minimum)
4. Run the project's existing accessibility checks for each in-scope route and relevant state. If automation is prohibited or absent, use manual keyboard, semantics, contrast and reflow checks. Use a screen reader when available and mark unavailable checks. Record automated violation counts by route and ruleset when collected.
5. In audit mode, record findings and proposed corrections. When fixes are requested, address high-impact issues incrementally and retest using the same routes, states and ruleset. Record device, assistive technology and limitations.
6. Avoid treating automation scores as certification; communicate residual issues.

## Acceptance evidence

Choose a sample of complete journeys by role, state and input method. Record success criteria, keyboard behavior and observed assistive-technology output separately from scanner counts. Recheck the same sample and preserve unverified states.

## Deliverables
Use the shared report. Accessibility findings by journey and severity, WCAG references, fix diffs, keyboard/AT evidence and residual risk.

## Specific constraints
Never claim WCAG compliance solely from static analyzers or perfect Lighthouse accessibility scores.

## Activation boundary and worked pattern
- **Use for:** auditing or fixing WCAG compliance, keyboard navigation, focus traps, screen-reader semantics, touch targets, or contrast — standalone or as the `specialist-audits` stage of `web-design-orchestrator` on Flagship/high-risk web apps (auth, checkout, educational/exam flows).
- **Do not use for:** changing card shadows, brand colors, or generic visual polish (`frontend-visual-qa` / `design-system-architect`).
- Load [worked scenario](references/worked-scenario.md) only when a concrete example is useful.
