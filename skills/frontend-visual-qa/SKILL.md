---
name: frontend-visual-qa
description: "Use when comparing rendered web screens and investigating responsive or visual regressions; do not use as the primary reviewer of API-only PRs."
---

# frontend-visual-qa

Apply the [shared execution and delivery guide](references/quality-gates.md). Use audit mode for visual comparison. Check changed routes, approved baseline, project breakpoints, supported devices and existing test tooling before selecting coverage.

## Procedure

1. Use the project's viewport matrix and check both sides of affected breakpoints where relevant. If the project has no matrix, derive sizes from layout and target devices. With no reliable project data, choose representative phone, tablet and desktop widths and record the assumption. Include relevant orientations, themes and realistic text lengths. Desktop coverage always includes 1366×768, 1600×900 and 1920×1080. Flag as a defect any screen that keeps its HD size at Full HD (small type, wide empty margins, content capped near 1200 px) instead of scaling proportionally. On a phone, compare the header's content width with the viewport so actions do not overflow; with device emulation, prefer a full screenshot over a zoomed region, since the zoom can capture the wrong area.
2. Serve the app from an origin allowed by the target stack, including scheme, host and port. Confirm the route and test session before capturing. Never capture the login screen. Authenticate using the project's test path, wait for the destination and mark capture BLOCKED if access fails. Open the real route with representative data and role. Inspect clipping, wrapping, overflow, stacking, fonts, images, layout shift, menus, dialogs and scrolling. Reuse the accessibility specialist's evidence for keyboard, focus and reduced motion.
3. Use existing fixtures or permitted browser controls. On a disposable environment, seed empty and dense lists. For loading, have the existing fixture or network interception hold the affected request pending. For error, return the status defined by the scenario (for example, a 500 from the order service), or simulate the supported network failure. Capture loading before releasing the response, then check success. Verify the error message and retry or recovery. Use a restricted test session for access denied where applicable.
4. For a state-changing flow, seed a disposable record and capture the initial state when needed. Perform the action once, verify persistence and record the resulting state. Reopen that same state without replaying the action at each viewport. If the action itself needs device-specific verification, run it with separate test records. Record viewport, touch emulation and actual pointer media conditions, since touch mode can change styling and target size independently of width.
5. For a preview or local site, confirm required services and data are ready before navigation. Inspect the rendered route and expected state before interacting, then use known semantic controls. Without automation, use an available browser with resizing or device emulation. Reuse the browser's DevTools/CDP when permitted. Use existing fixtures or native network controls only where they reproduce the intended state. Mark uncovered states BLOCKED and give repeatable steps. Keep baseline updates disabled in audit mode.
6. For an animated state, record the deterministic checkpoint or timing relative to the trigger. When seeking or pausing is permitted, capture the same initial, intermediate and settled states on both versions. Use existing tooling and label timing variance or reduced-motion captures. If fixes are in scope, rerun under the original conditions. Support fidelity claims with side-by-side evidence.

### Next.js with a disposable local stack

Use the repository’s launcher or Verify command when available. Otherwise, read the web configuration names from the project and pass the local API URL and public client key through the environment of an isolated Next.js process. Use the stack’s approved origin, including scheme, host and port. Keep `.env.local` untouched. For `next start`, pass public variables during the preceding build too. Confirm the intended stack by loading a seeded record through the rendered route. [Next.js environment variables](https://nextjs.org/docs/app/guides/environment-variables)

## Acceptance evidence

Version each baseline by revision, route, role, fixture, state, browser, viewport, input mode and font readiness. Compare only equivalent captures. Record which differences stem from timing or font substitution and use a project-approved tolerance for any automated comparison.

## Deliverables

For every affected route that displays records, include a capture with representative populated data at each required viewport. Capture an empty state separately when relevant. Mark populated evidence BLOCKED if the intended fixture cannot be loaded. Use the shared report. Include route, role, viewport and orientation, trigger, expected and observed rendering, severity and capture path or limitation. Identify simulated states.

See [a worked visual comparison](references/worked-scenario.md).
