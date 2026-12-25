# Animation, physics and render

Tested on Blender 5.2 LTS, 2026-12.

## Camera

- One intention per shot: approach, reveal, follow, or hold. Two at once feel like a drone demo.
- Ease both ends over a third of the move. A push of 5–10% of the distance is already felt.
- Holding still while the subject moves is a decision, often the strongest. Holding still while nothing moves is a slide.
- **First frame, first half second:** something already falls, opens or arrives. A twelve-image contact sheet samples one frame a second and cannot show a freeze; `blender_run.py sheet film.mp4` prints the change per half second and names the still ones.
- Cut on contact or at the fastest point of a movement (`studio.cut`), and let the next shot begin already moving.

## Physics

1. Bullet is unreliable below about 5 cm. For small objects, build the set 10× larger, set gravity to −98.1 and keep the look with scaled lens distances.
2. Simulate simple hidden shapes and let the detailed mesh ride on them (`studio.proxy`). A convex hull of a render mesh with thousands of vertices can stall the solver.
3. `studio.bake` stores the motion once and turns it into keys. Never render from a live simulation: a resumed render would not match.
4. `studio.contacts` writes time, speed, place and material of each impact. That file is the sound cue sheet.
5. Jitter position, rotation and release time (`studio.scatter`). Nothing in life falls as a grid.

## Keyed motion that has weight

- A pushed block turns on the edge that touches the floor: `st.tip(block, {0: 0, 5: .20, 12: -.09, 24: 0}, half, height)`.
- Stop-motion: poses on twos with `st.steps(ob, "location", {1: a, 3: b})`, motion blur off. A clay body that changes shape is one remeshed mesh per pose, shown in turn.
- Hundreds of things that react (tiles, rain, a crowd): `st.crowd(name, points, {"when": [...]}, thing, turn=lambda a: ((a.frame - a.when) / 14).clamp() * 3.14)` builds the Geometry Nodes for you. The meaning is in the attribute: compute `when` in Python from distance, neighbours or refusal.
- Holding on: one function returns the grip point on the moving thing, and the paw is drawn there on **every** frame (twos slip). The body hangs from it and each joint follows later than the one above; the thing gives under the weight. Sketch poses in 2D first.
- Drawn character in a 3D set: Grease Pencil 3 strokes per frame over painted cards five sheets thick, one moving light for both.

## Render cost

| Step | Samples | Size | Purpose |
| --- | --- | --- | --- |
| Look | 32–64 | 25–50% | light and frame |
| Motion | 16 or EEVEE | 50% | rhythm |
| Final film | 48–128 with denoise | 100% | delivery |
| Final still | 200–500 | 100% | delivery |

**Eevee or Cycles?** Same scene, 1080p, RTX 2060: about 2 s a frame in Eevee (64 samples), 5 s in Cycles (64) with the denoiser on the GPU and 11 s in Cycles (40) with it on the CPU, Blender's default; `quality()` turns it on (one run, 2026-12). Fog in Cycles took 24 s. Framing, focus and blur match; Eevee loses the warm light bounced between objects, so shadows go grey. Choose Cycles when bounce, glass or water is the picture; Eevee for painted cards, fog, rain and drafts.

Measure three frames from different shots before promising a time. If the final is too long, in this order: fewer samples with denoise, lower light bounces, shorter shots, smaller size. Clamp indirect light at about 6 to stop fireflies that flicker between frames.

`python scripts/blender_run.py run scene.py --limit SECONDS -- args` returns a non-zero code when the script raised an error, which Blender alone hides. `sheet` makes a contact sheet; `encode` makes the film.

## Changes in Blender 5 that break older scripts

- Engine id is `BLENDER_EEVEE`.
- The compositor is `scene.compositing_node_group`, with a group output node; `scene.node_tree` is gone.
- `action.fcurves` is gone: curves live in the slot's channel bag (`studio.curves`).
- Glare settings are sockets; the sky model has new names; `image_settings.media_type` selects image or video.

When the installed version differs, read its release notes before trusting any snippet, including these.

## Look before you deliver

Frames at 1:1 from each shot, plus the frame before and after each cut. Look for objects passing through others, hovering, light flicker, denoiser smears in dark areas, and text that motion blur has eaten.
