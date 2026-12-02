# 3D scene craft, lighting, materials, and HTML integration

Art-direction and creative-engineering reference for Three.js, React Three Fiber, Drei, WebGL, and WebGPU browser experiences.

## 1. Camera, Framing & Optical Realism

- **Focal length shapes perception:** wide lenses (`24–28mm` / high FOV `55–70°`) create dramatic architectural space and exaggerated parallax; natural studio lenses (`40–55mm` / FOV `30–40°`) keep physical products honest and sculptural without perspective distortion.
- **Frame for the whole viewport:** compose the 3D object *with* the HTML typography — shift the camera target or object offset so headlines and CTAs breathe in planned negative space rather than colliding with the model's silhouette.
- **Camera choreography:** map scroll or pointer input through damped interpolation (`damp3`, spring smoothing) with bounded azimuth/polar angles so users never clip under the floor or get lost in empty void.

## 2. Studio Lighting & Material Honesty (What Separates Studio 3D From Plastic)

Default `ambientLight` + single `directionalLight` makes every model look like a 2005 game asset. Instead:
- **Image-Based Lighting (HDRI / `Lightformer` studio):** metallic, glass, ceramic, and satin finishes derive 80% of their realism from what they reflect. Use a subtle curated HDRI or procedural studio lightformers (overhead softbox + warm/cool edge strip) with low intensity so reflections read physical without washing out contrast.
- **Key + Rim + Grounding:** pair one directional key light with a crisp rim light separating the product's silhouette from the background, plus soft **contact shadows** (`ContactShadows` or baked AO under the base) so objects sit with physical weight rather than floating.
- **PBR material contrast:** let roughness maps and micro-texture vary across materials (matte powder-coat `roughness ~0.65–0.85` vs brushed anodized aluminum `metalness ~0.85, roughness ~0.25–0.35` vs subtle `clearcoat` on lacquered surfaces).
- **Tone mapping & color fidelity:** use `ACESFilmicToneMapping` (or `AgXToneMapping` for richer saturated highlights) and verify brand colors against the surrounding HTML palette so canvas and DOM share one color space.

## 3. Shaders, Particles & Post-Processing With Restraint

- **Custom shaders & procedural worlds:** reserve GLSL/TSL shaders, refraction, fluid/cloth displacement, or particle fields for subjects where the visual effect expresses the concept (audio, optics, climate, compute, gaming, creative studios) — never slap noisy iridescent blobs onto an unrelated consumer brand.
- **Post-processing budget:** bloom, chromatic aberration, or vignette can quickly tank mobile FPS and muddy crisp text. Measure frame time before/after each pass, use selective bloom (`luminanceThreshold > 1` with HDR emissives), and disable optional passes on constrained GPUs.

## 4. Seamless Canvas ↔ DOM Continuity

- Match the initial HTML poster image's exact camera angle, lighting, and background hex so the 3D canvas fades in invisibly when ready — zero loading spinner box jumping into place.
- Allow scroll storytelling transitions where HTML sections glide cleanly over or past a pinned 3D stage, pausing animation cleanly under `prefers-reduced-motion` while preserving an interactive scrub or crisp static composition.
