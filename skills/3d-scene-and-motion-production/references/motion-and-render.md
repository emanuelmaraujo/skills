# Animation, physics and render

Tested on Blender 5.2 LTS, 2026-12.

## Camera

- One intention per shot: approach, reveal, follow, or hold. Two at once feel like a drone demo.
- Ease both ends over a third of the move. A push of 5–10% of the distance is already felt.
- Holding still while the subject moves is a decision, often the strongest.
- Cut on contact or at the fastest point of a movement (`studio.cut`), and let the next shot begin already moving.

## Physics

1. Bullet is unreliable below about 5 cm. For small objects, build the set 10× larger, set gravity to −98.1 and keep the look with scaled lens distances.
2. Simulate simple hidden shapes and let the detailed mesh ride on them (`studio.proxy`). A convex hull of a render mesh with thousands of vertices can stall the solver.
3. `studio.bake` stores the motion once and turns it into keys. Never render from a live simulation: a resumed render would not match.
4. `studio.contacts` writes time, speed, place and material of each impact. That file is the sound cue sheet.
5. Jitter position, rotation and release time (`studio.scatter`). Nothing in life falls as a grid.

## Render cost

| Step | Samples | Size | Purpose |
| --- | --- | --- | --- |
| Look | 32–64 | 25–50% | light and frame |
| Motion | 16 or EEVEE | 50% | rhythm |
| Final film | 48–128 with denoise | 100% | delivery |
| Final still | 200–500 | 100% | delivery |

Measure three frames from different shots before promising a time. If the final is too long, in this order: fewer samples with denoise, lower light bounces, shorter shots, smaller size. Clamp indirect light at about 6 to stop fireflies that flicker between frames.

`python scripts/blender_run.py run scene.py --limit SECONDS -- args` returns a non-zero code when the script raised an error, which Blender alone hides. `sheet` makes a contact sheet; `encode` makes the film.

## Changes in Blender 5 that break older scripts

- Engine id is `BLENDER_EEVEE`.
- The compositor is `scene.compositing_node_group`, with a group output node; `scene.node_tree` is gone.
- `action.fcurves` is gone: curves live in the slot's channel bag (`studio.curves`).
- Material and world nodes are on by default; `use_nodes` no longer does anything.
- Glare settings are sockets; the sky model has new names; `image_settings.media_type` selects image or video.

When the installed version differs, read its release notes before trusting any snippet, including these.

## Look before you deliver

Frames at 1:1 from each shot, plus the frame before and after each cut. Look for objects passing through others, hovering, light flicker, denoiser smears in dark areas, and text that motion blur has eaten.
