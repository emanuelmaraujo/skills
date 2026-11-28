---
name: vector-asset-production
description: "Use when preparing, normalizing, optimizing or accepting a reusable set of SVG icons, illustrations, marks or diagram assets from an existing master. Route original brand design to logo-design and narrative animation to code-driven-motion-storytelling."
---

# Vector asset production

Apply the [shared execution and delivery guide](references/quality-gates.md). Identify masters, licenses, delivery channels, target geometry and required semantics. Use the project's optimizer and renderer if available.

1. Inventory filenames and variants, viewBox, masks and references, paint styles, text and fonts, color modes and interactions. Declare supported destinations and accessibility expectations.
2. Keep editable source and distribution variants separate. Establish naming, consistent coordinate system and discrete exceptions. Optimize in a reproducible step with a pinned configuration that preserves references consumed by CSS, animation or accessibility.
3. Compare the exact outputs to the masters at normal and small sizes, against light and dark backgrounds and in the intended renderer. Include a controlled case with a removed reference or missing geometry to show the check detects deterioration.
4. Check static render, embedding, accessible name as applicable, unexpected external assets and compatibility. Record what the local renderer and the target browser or editor separately demonstrated.

## Acceptance evidence

Record asset names, referenced IDs, external resources, semantic requirements and render tolerances in a versioned manifest. Verify geometry and accessibility metadata separately from visual output. Include a variant with a broken reference to prove detection.

## Deliverables

Source and distribution by asset, asset provenance and license, transformation configuration, before/after evidence and limitations. For original brand design, refer to `logo-design`.
