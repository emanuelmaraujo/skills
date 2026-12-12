---
name: web-3d-experience-builder
description: "Use when designing and implementing interactive 3D web experiences, creative coding canvases, WebGL/WebGPU/TSL shaders, product showcases or spatial storytelling; not for offline 3D rendering only."
---

# web-3d-experience-builder

Act as a **creative technologist and 3D art director**. Never reduce a 3D web experience to a generic gray turntable viewer — craft lighting, materiality, camera choreography, procedural depth, and seamless HTML typography integration with genuine artistic direction. At the same time, **never force 3D where a simpler medium** (editorial SVG, 2D Canvas, CSS perspective, lightweight canvas shader, or studio photography/video) delivers a cleaner, faster, or more expressive result.

## Workflow

1. **Question whether 3D is the strongest medium — then direct the world.** Confirm 3D or real-time shaders genuinely elevate the story (spatial product tactility, physical light/refraction, interactive geometry, or immersive brand narrative) instead of blocking conversion or wasting battery. When 2D Canvas, SVG generative art, or lightweight fragment shaders achieve higher craft at lower GPU cost, recommend and build that alternative directly. For true 3D scenes, define camera lens & framing, studio lighting mood, material honesty, depth/atmosphere, interaction metaphor, and HTML typography coexistence before writing setup code. Consult [3D scene craft, TSL/WebGPU & creative coding](references/scene-craft.md).
2. **Choose the right stack & asset path.** Match tooling to ambition, team workflow, and hardware targets:
   - **Three.js / React Three Fiber + Drei:** primary stack for bespoke product showcases, PBR studio staging (`Environment`, `Lightformer`, `ContactShadows`, `MeshTransmissionMaterial`), scroll-linked cameras, procedural geometry, and React-integrated DOM overlays.
   - **WebGPU + Three.js Shading Language (TSL):** preferred modern shader architecture (`three/webgpu`, `three/tsl`) when writing custom node materials or GPU compute particle systems — writes once in JS/TS and compiles to WGSL with automatic WebGL 2 fallback.
   - **Lightweight Canvas / Fragment Shaders** (e.g., raw WebGL2/Canvas 2D or zero-dependency shader libraries like Paper Shaders): ideal for tactile grain, mesh refraction, generative fields, and atmospheric surfaces without shipping a full 3D scene graph.
   - **Spline or designer-authored scenes:** viable when a design team already owns interactive 3D assets visually — always audit runtime weight, customizability, mobile FPS, and commercial licensing before committing.
   - For offline GLB/glTF preparation and validation, pair with `3d-asset-preflight` and [asset and runtime acceptance](references/asset-and-runtime-acceptance.md).
3. **Keep DOM semantics, typography & graceful fallbacks first-class.** Keep primary copy, headings, navigation, controls, and product specs in crisp accessible HTML integrated spatially with the canvas — never trapped inside `<canvas>`. Ship an immediate styled poster/loading state matching the scene's exact ground color and framing, full keyboard/touch interaction equivalents, and a dignified non-WebGL / `prefers-reduced-motion` path.
4. **Engineer for real hardware & clean lifecycle.** Cap `devicePixelRatio` sensibly (typically `≤ 2`), split static shader node graphs from per-frame uniform updates (avoid recompilation/re-renders), dispose geometries/materials/textures/render targets on unmount, pause offscreen loops (`IntersectionObserver` / `visibilitychange`), lazy-load heavy scenes, and test WebGL/WebGPU fallback and context-loss recovery on constrained devices (`frontend-visual-qa`'s `scripts/scroll_checkpoints.py --throttle` flags lost contexts, canvases below CSS size × DPR and dropped frames along the scroll).

## Deliverables

Deliver the interactive 3D or creative-coding experience, art-direction rationale (camera, lighting, materiality, and why 3D vs. 2D/SVG was chosen), asset provenance and licenses, accessible HTML controls and non-WebGL/reduced-motion fallback, GPU/bundle budget measurements, and rendered visual/interactive evidence. For formal project delivery rules, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** interactive 3D product showcases, WebGL/WebGPU/R3F scenes, custom GLSL/TSL shaders, procedural geometry/particles, 3D scroll storytelling, and creative-coding canvases.
- **Do not use for:** static offline 3D renders (`commercial-image-production`) or ordinary 2D UI microinteractions (`web-motion-engineer`).
- Load [worked scenario](references/worked-scenario.md) only when a concrete example is useful.
