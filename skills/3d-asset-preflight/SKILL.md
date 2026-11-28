---
name: 3d-asset-preflight
description: "Use when preparing or verifying a model, scene or GLB/glTF asset for handoff from a 3D editor to a viewer or production pipeline, including model checks, transforms, materials, scale and export budgets."
---

# 3D asset preflight

Apply the [shared execution and delivery guide](references/quality-gates.md). Identify the approved editable source, intended target, project budget and tool availability.

1. Inventory geometry, units, axes, pivot, dimensions, material/texture dependencies, animation clips, licenses and supported extensions. Check the target renderer's compatibility before exporting.
2. Save the editable master separately. Export to the expected format and record presets, geometry/texture budget, compression and any limitations. Keep non-portable setup in the source edition and document intended changes.
3. Validate the delivered file with the project's tool if available. Reimport into a clean session or compare in the actual destination. Check scale, animation, appearance and required resources. An unavailable editor, validator or docked target is a separate blocked verification.
4. Record file size, representative frames and target acceptance. Keep runtime budgets, interaction, accessibility and context-loss testing with `web-3d-experience-builder` if the work includes a viewer.

## Acceptance evidence

Define tolerances for delivered scale, pivot, animation and appearance. Reimport the exported artifact, compare it with the master and test one invalid variant such as a missing texture or unsupported extension. Record editor inspection and actual viewer playback separately.

## Deliverables

Editable source if supplied, portable asset, export settings, validator or reimport evidence and unresolved incompatibilities. [Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator)
