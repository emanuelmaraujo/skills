# 3D Scene Craft, WebGPU/TSL Shaders, and Creative Coding (V3)

Art-direction and creative-engineering reference for Three.js, React Three Fiber, Drei, WebGL, WebGPU/TSL, Spline, and lighter Canvas/SVG creative-coding alternatives.

## 1. Camera, Framing & HTML Typography Coexistence

- **Focal length shapes emotion:** wide lenses (`24–28mm`, FOV `55–70°`) exaggerate architectural depth and parallax; studio lenses (`40–55mm`, FOV `30–40°`) render physical products honestly without perspective warping; long telephoto lenses (`70–100mm`, FOV `18–26°`) flatten space into sculptural graphic compositions.
- **Compose 3D and HTML as one poster:** offset the camera target or object center dynamically by viewport aspect ratio so HTML headlines, specs, and CTAs sit in intentional negative space (or interact cleanly with the silhouette's depth) rather than colliding awkwardly on laptop or mobile screens.
- **Damped, bounded camera choreography:** smooth scroll and pointer targets with exponential damping (`damp3` / spring smoothing) and clamp azimuth/polar limits so users never clip through floors or drift into empty void.

## 2. Studio Lighting, Procedural Light & Physical Materials

Default `ambientLight` + single `directionalLight` produces flat plastic renders. Achieve studio realism through:
- **Image-Based Lighting (HDRI & procedural `Lightformer` rigs):** metallic, glass, ceramic, satin, and liquid materials take most of their visual truth from reflections. Build lightweight procedural studio rigs (overhead softbox + grazing warm/cool edge strips via Drei `<Environment>` + `<Lightformer>`) when heavy `.hdr` downloads hurt load time.
- **Key + Rim + Grounding:** pair a sculpted key light with a tight rim light carving the silhouette from the ground, plus soft **contact shadows** (`ContactShadows` or subtle baked AO) so objects carry physical weight.
- **Material honesty & roughness contrast:** vary micro-roughness, subtle bump/normal detail, `metalness`, `clearcoat`, `sheen` (fabric/velvet), or `transmission`/`ior` (optical glass) across parts so materials read distinctly without noisy textures.
- **Color management & tone mapping:** use `ACESFilmicToneMapping` or `AgXToneMapping` (richer saturated highlights without hue skew) and calibrate canvas ground colors against surrounding CSS tokens so Canvas and DOM share one perceptual space.

## 3. Shaders (GLSL & TSL), WebGPU, Procedural Geometry & Particles

- **WebGPU + Three.js Shading Language (TSL):** for new Three.js/R3F projects needing custom shaders, prefer TSL (`three/tsl` + `three/webgpu` `WebGPURenderer` with automatic WebGL 2 fallback). Author shaders as composable node graphs (`MeshStandardNodeMaterial`, `color`, `uv`, `time`, `mix`, `normalLocal`) instead of fragile string concatenation. Keep node graphs memoized (`useMemo` / `@react-three/tsl` `useNodes`) and push changing pointer/scroll/state values exclusively via uniforms (`useUniforms`) so shaders never recompile per frame.
- **Procedural geometry & instancing:** lathe/extrude/parametric surfaces, signed-distance fields (SDFs), and `InstancedMesh` (or WebGPU compute buffers) let a few kilobytes of math create sculptural forms, architectural ribs, or thousands of particles in a single draw call — zero multi-megabyte GLB downloads.
- **Concept-driven particles & post-processing:** deploy particles, fluid/cloth displacement, or selective HDR bloom (`luminanceThreshold > 1`) only when they express the subject (acoustics, optics, physics, climate, audio, data). Measure frame time before/after each post-processing pass and disable costly passes on low-tier GPUs.

## 4. Scroll Storytelling 3D & Interactive Product Presentations

- Map scroll progress (`0 → 1`) to meaningful camera/object keyframes (e.g., Hero silhouette → Exploded mechanical view → Material close-up → Specification resting angle) while HTML narrative chapters scroll naturally in sync (`ScrollTrigger` / `useScroll`).
- Pair scroll storytelling with direct interactive inspection (subtle pointer tilt, click-to-focus hotspots with accessible HTML buttons, or mode toggles that smoothly damp the camera to the selected detail).
- Under `prefers-reduced-motion: reduce`, jump cleanly to discrete chapter angles or crisp static compositions while keeping all controls and specs interactive.

## 5. Choosing Alternatives: When 2D Canvas, SVG, or Spline Wins

| Approach | Choose when | Watch out for |
| --- | --- | --- |
| **Three.js / R3F + TSL/GLSL** | Full control over PBR lighting, custom shaders, procedural 3D, tight React/DOM state sync | Bundle weight (~150KB+ gz) — always lazy-load and dispose cleanly |
| **Lightweight Fragment Shader / 2D Canvas** (raw WebGL2, Canvas 2D, Paper Shaders) | Atmospheric light, grain, liquid/refraction backgrounds, kinetic generative visuals, data physics | Ensure crisp DPR scaling and zero main-thread jank |
| **Editorial SVG + CSS / Motion** | Crisp geometric illustrations, architectural diagrams, isometric product cuts, kinetic brand systems | Infinitely sharp, tiny payload, trivially accessible — often beats heavy 3D! |
| **Spline** | Designer already sculpted an interactive 3D asset visually and wants rapid embed | Audit `.splinecode` payload size, runtime CPU/GPU impact on mobile, watermark/commercial tier |

## 6. Seamless Canvas ↔ DOM Continuity & Hardware Resilience

- Match the initial HTML/SVG poster frame's exact background, framing, and lighting so canvas hydration fades in seamlessly with zero boxed spinner flash.
- Pause `requestAnimationFrame` / set R3F `frameloop="demand"` whenever the scene is static or scrolled out of view.
- Always implement `webglcontextlost` recovery and verify a graceful static fallback when WebGL/WebGPU is unavailable or blocked.
