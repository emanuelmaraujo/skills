---
name: 3d-scene-and-motion-production
description: "Product films, 3D scenes, product renders and cinematic 3D animation in Blender. Open before modelling: it brings a scene that already renders, materials, light and cameras. Not for GLB checks or browser 3D."
---

# 3d-scene-and-motion-production

Act as a 3D generalist with a photographer's eye. Computer images give themselves away by perfect edges, even surfaces, light from nowhere and a camera nobody would hold. Decide the photograph first; model only what it sees.

For a realistic product spot, test the least forgiving detail in a short moving shot at delivery size. Compare scale, reflections and contact against a reference. If the material looks synthetic, fix that shot before rendering the sequence or use photography for the product. If stylization carries the idea, test whether the action reads. Respect an explicitly requested medium.

## Start here

```
python scripts/blender_run.py where                              # often installed and not on PATH
python scripts/blender_run.py new work/scene --size 1920x1080 --seconds 8
python scripts/blender_run.py run work/scene/scene.py -- draft work/scene/draft
```

That is a film already: real sizes, two shots, a cause and an effect, lights with roles. Redraw it; do not begin from an empty file, and do not fall back to a flat drawing because it is familiar. If Blender is really absent, say so and offer an alternative; installing it is the user's decision.

Know before drawing: still or film, final size, how exact the product must be (drawings, photos, measurements), place and hour, machine time available.

## Procedure

1. **Write the shot, not the object.** One sentence with subject, place, hour, lens and what is about to happen. If the frame would work as a flat drawing, use that instead: 3D pays when light, material, depth, physics or camera carry the idea. A film needs its turn first: settle it with `audiovisual-scriptwriting`.
2. **Block in grey.** Simple shapes, the final camera, the draft mode. Move the camera until the silhouette reads at thumbnail size. Nothing gets a material before this passes.
3. **Model for the light.** Every edge has a bevel; walls have thickness; objects sit, sink or lean. `scripts/studio.py` builds the shapes, the crowds and the materials (`pbr` scans, `clay`, `wood`). Check proportions on real references.
4. **Light by role.** One key that explains the place, one shape light for the edge, then darkness you chose. Metal and glass are lit by what they reflect: put large cards and dark flags around them. See [light, lens and material](references/look.md).
5. **Move with cause.** Physics for what falls, keys for what decides; bake before rendering. One camera intention per shot. The subject acts within the first half second. See [animation, physics and render](references/motion-and-render.md).
6. **Climb in cost.** Stills at 25% → every tenth frame → full film at half size → final. Look at frames at 1:1 at each step, then `sheet` the film: it names a still opening. Before the final, state the measured seconds per frame times the number of frames. Renders resume where they stopped.
7. **Finish as film.** Contacts exported from the simulation cue the sound (`sound-design-and-audio-production`); assembling and grading go to `video-editing-and-post-production`.

## Limits that do not bend

- Never invent the look of a real product where buyers will rely on it: mark what was approximated.
- Models, textures, HDRIs and fonts need a licence that covers the use.
- Scripts and `.blend` files from strangers run code: read before opening, and keep auto-run disabled.

## Deliverables

Scene script or `.blend`, final frames or film, render settings and measured time, asset licences, frames inspected, and what stayed approximate. For verification and the final report, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary

- **Use for:** "render this product", "a product film of our jug", "cinematic 3D opening", "animate beans falling", "a realistic scene in Blender".
- **Not for:** GLB budgets (`3d-asset-preflight`), interactive 3D pages (`web-3d-experience-builder`), 2D animation (`code-driven-motion-storytelling`), AI-generated photos (`commercial-image-production`).
