---
name: web-motion-engineer
description: "Use when implementing or debugging animations in an interactive web UI, choreographed timelines or scroll effects; not for producing exported video narratives."
---

# web-motion-engineer

Apply the [shared execution and delivery guide](references/quality-gates.md) first.

## Project context

Identify the interaction, input modes and performance requirements. Use the simplest technique compatible with the current stack and motion preferences.

## Goal
Engineer purposeful, reversible motion that respects accessibility, CPU/GPU budgets and user control.

## Procedure
1. Identify animation purpose, trigger, interaction states and budget; prefer native platform transitions for simple state changes and reuse the project's animation engine where available. If a new library is prohibited, use CSS transitions, keyframes or the Web Animations API when sufficient.
2. Inspect animation ownership and lifecycle. Clean up listeners, observers, timelines and contexts on unmount/navigation.
3. Animate transform/opacity by default; avoid unnecessary forced layouts and continuously running decorative loops.
4. Implement prefers-reduced-motion and an equivalent no-motion path; keyboard, focus and scroll anchors must work independently.
5. Use the [interaction review matrix](references/interaction-review.md) for multi-element motion, interactive state or regressions. Test interruption and contrast with the equivalent reduced-motion path.
6. Measure rather than assert smoothness: document test device/browser, frame drops, CPU usage where available, and loading footprint.

## Acceptance evidence

Verify the last user intent after rapid reversals and unmount. Compare state, focus and frame behavior with the reduced-motion path. Use same-device traces to distinguish layout/paint work from visible timing differences.

## Deliverables
Use the shared report. Motion map (element, trigger, duration/easing), source changes, reduced-motion behavior, cleanup review and evidence.

## Specific constraints
Do not install multiple overlapping motion engines or force smooth-scroll without UX validation.

## Activation boundary and worked pattern
- **Use for:** Task: improve a modal transition without breaking focus.
- **Do not use for:** Not this task: export a 30-second explainer MP4.
- Load [worked scenario](references/worked-scenario.md) only when the task needs a concrete example or output structure.
