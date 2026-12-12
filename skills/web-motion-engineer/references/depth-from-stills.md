# Depth from stills: 2.5D lean on a single image

Use when a still, a held frame of a sequence or one generated plate should feel like a place: it leans with the pointer
or a slow drift, and nearer things move more than farther ones. It is one image plus a depth map, drawn by one shader.
For a scene that parts or tilts away on scroll, prefer the layered stage in [scroll patterns](scroll-patterns.md) §3.
For real camera travel, use a frame sequence or a 3D scene (`web-3d-experience-builder`).

## 1. Decide where it plays

- **Only where the picture holds still.** On a frame sequence, lean at the rests (the flat stretches of the scroll
  map), fade it in after the hold starts and drop it to zero the moment travel resumes. Leaning a moving sequence
  doubles the motion and reads as wobble.
- **Only on a fine pointer, never under `prefers-reduced-motion: reduce`.** Touch gets the still image; tilt is opt-in
  behind a button. The resting composition must be the designed one.
- **Small.** It is embodiment seasoning ([storytelling](scroll-storytelling.md) §2), not the event.

## 2. Get a depth map you can trust

| Source | When | Check |
|---|---|---|
| Render pass (Blender View Z / Mist, any 3D tool) | The image is a render. Exact, per frame | Map with one fixed near/far range for every frame, never per-image normalisation: a flat view stretched to full range leans far too much |
| Image model edit ("depth map of this exact image") | Generated plates | Must be pixel-aligned: overlay edges of the image on the map; silhouettes must coincide. Reject and regenerate once if not |
| Monocular estimator | Photos | Depth Anything V2 **Small** is Apache-2.0; Base and Large are CC BY-NC (not for commercial work). Check the current licence of whatever you use |

Prepare the map the same way whatever the source:

1. Brighter = nearer, 8-bit grey, at half the image size or less (a 960×540 map is 2–6 KB as WebP).
2. **Dilate near edges outward** (max filter about 7 px at that size, then blur 1.5): the near object's depth must
   cover its own silhouette, otherwise its edge samples the background and tears.
3. Pick the **focus**: the depth that must not move. Use the median depth under interactive targets (buttons drawn on
   the scene) or under the headline. Everything at that depth stays registered with the HTML on top.

## 3. The shader

```glsl
uniform sampler2D uImage, uDepth;   // depth on its own texture unit, LUMINANCE is enough
uniform vec2 uScale, uOffset, uLean; // cover-fit and overscan in uScale/uOffset; lean in UV units
uniform float uFocus;
void main() {
  vec2 t = vUv * uScale + uOffset, s = t;
  for (int i = 0; i < 6; i++) s = t - uLean * (texture2D(uDepth, s).r - uFocus); // fixed-point: sample where the
  gl_FragColor = texture2D(uImage, clamp(s, 0., 1.));                           // displaced pixel came from
}
```

- **Overscan** 2–3 % (`uScale *= 0.975` around the fit position) so the lean never samples past the edge.
- **Amplitude:** start at 0.012–0.02 UV across the screen. Raise it only while a 1:1 crop of the nearest silhouette
  still shows one clean edge. Past the limit the dilation halo shows as a second outline.
- Tall screens stretch horizontal lean by the aspect, so damp it there or scale it by `min(1, aspect)`.
- Upload the image the page already shows (`img.decode()` then `texImage2D(gl.TEXTURE_2D, …, img)`): the canvas then
  costs no second download, and the `<picture>` stays the fallback for no WebGL, touch and reduced motion.

## 4. Loop and loading

- Draw only while something changes: pointer moved, lean easing toward its goal, a texture arrived, resize. Then stop
  scheduling frames and mark the rest (`data-idle`). A lean that eases with `x += (goal − x) × 0.08` reaches 1e-4 in
  well under two seconds.
- Fetch a sequence's depth maps lazily, only for rests within reach of the current frame, and close `ImageBitmap`s
  you replace.

## 5. Check

1. **Motion where intended:** capture the rest with the pointer at two extremes and diff them. Near objects move, the
   focus plane (buttons, headline) does not.
2. **Edges:** 1:1 crops of every near silhouette at the maximum lean on DPR 2. No doubled edge, no smear.
3. **Off states:** reduced motion and touch show the plain image; no canvas loop runs (count `requestAnimationFrame`
   calls over a few seconds at rest: expect 0).
4. **Alignment of generated maps:** edges of the image overlaid on the map before use.
