---
name: web-performance-engineer
description: "Web performance: LCP, INP, CLS, JS hydration and bundle size, with load and interaction audits. Use when optimizing speed; not for purely SEO indexing."
---

# web-performance-engineer

Apply the [shared execution and delivery guide](references/quality-gates.md) first.

## Project context

Identify real device/network conditions, priority journeys and the available measurement tools. Choose metrics that reflect the observed problem.

## Goal
Improve measured user experience while preserving content, SEO, accessibility and feature correctness.

## Procedure
1. Capture a reproducible baseline (URL, commit, device profile, network, cache, test run count); separate lab and field metrics. Use existing traces, browser developer tools or approved project instrumentation. Mark metrics that the available method cannot collect as BLOCKED.
2. Inspect LCP, INP, CLS and supporting diagnostics (lab CLS covers only the run you made; field CLS counts the whole visit, so attribute shifts after load and after input too), waterfalls, render-blocking assets, JS cost, images, fonts and third-party scripts. For scroll-driven pages, measure frame pacing while scrolling with `frontend-visual-qa`'s `scripts/scroll_checkpoints.py --throttle`: a relative lab signal, to confirm on a real device. For canvas, WebGL, frame sequences, pointer parallax or heavy media, also run the [motion runtime and media audit](references/motion-runtime-audit.md): idle `rAF` calls, bytes in the first seconds, which element is LCP and why.
3. Prioritize by measured bottleneck and expected cost. In audit mode, report the baseline, evidence and prioritized opportunities. In implementation mode, optimize the affected path, then perform steps 4–5.
4. Avoid regressions in analytics, navigation, auth, SEO or visual fidelity. For WebGL/video, provide poster and adaptive loading (Save-Data, slow connections), and a loop that sleeps at rest.
5. Compare before/after under identical conditions and run functional tests. Report variance and unverified improvements.

## Acceptance evidence

Set a budget per critical journey and declare what counts as sufficient field or lab evidence. Compare critical-path traces, cache and hydration conditions. Recheck real interactions when initial rendering improves but interaction cost may regress.

## Deliverables
Use the shared report. Baseline, bottleneck analysis, diff, before/after metrics, trace location, acceptance against project budget and trade-offs.

## Specific constraints
Do not claim performance gains without comparable runs or optimize to synthetic scores at the expense of real UX.

## Activation boundary and worked pattern
- **Use for:** Task: reduce slow LCP on a product detail page.
- **Do not use for:** Not this task: fix robots.txt and canonical headers.
- Load [worked scenario](references/worked-scenario.md) only when a concrete example is useful.
