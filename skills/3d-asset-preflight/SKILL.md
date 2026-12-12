---
name: 3d-asset-preflight
description: "3D asset preflight for GLB/glTF models and scenes: transforms, materials, scale and export budgets. Use when handing a model from a 3D editor to a web viewer or pipeline; not for building the interactive 3D page."
---

# 3D asset preflight

Apply the [shared execution and delivery guide](references/quality-gates.md). Identify the approved editable source, intended target, project budget and tool availability.

1. Inventory geometry, units, axes, pivot, dimensions, material/texture dependencies, animation clips, licenses and supported extensions. Check the target renderer's compatibility before exporting. When authoring or refining assets through automated DCC/Blender workflows, organize scenes cleanly with stateless collection/batch operations and use a **2-step viewport silhouette lock** (render the exact 3D viewport silhouette first before AI-assisted material or look-dev reference exploration) so generated look-dev never drifts away from real geometry.
2. Save the editable master separately. Export to the expected format and record presets, geometry/texture budget, compression and any limitations. Keep non-portable setup in the source edition and document intended changes.
3. Validate the delivered file with the project's tool if available. Reimport into a clean session or compare in the actual destination. Run **multi-view visual verification** (front/side/3-quarter orthographic and perspective renders) to catch floating, intersecting, or misaligned parts invisible from a single camera angle. For **3D-print / fabrication handoffs**, additionally verify manifold watertightness, normals, wall thickness, overhangs, and mating clearances — clearly distinguishing attested printer/material tolerances from default assumptions. An unavailable editor, validator or target is a separate blocked verification.
4. Record file size, representative frames and target acceptance. Keep runtime budgets, interaction, accessibility and context-loss testing with `web-3d-experience-builder` if the work includes a viewer.

## Acceptance evidence

Define tolerances for delivered scale, pivot, animation and appearance. Reimport the exported artifact, compare it with the master and test one invalid variant such as a missing texture or unsupported extension. Record editor inspection and actual viewer playback separately.

## Deliverables

Editable source if supplied, portable asset, export settings, validator or reimport evidence and unresolved incompatibilities. [Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator)
