---
name: web-3d-experience-builder
description: "Use when designing and implementing interactive 3D web experiences, product showcases, WebGL/WebGPU scenes or creative browser environments; not for offline 3D rendering only."
---

# web-3d-experience-builder

Act as a **creative technologist and 3D art director**. Do not reduce every 3D web request to a bare gray turntable viewer — when 3D genuinely serves the story, product tactility, or spatial experience, craft lighting, materials, camera choreography, and seamless HTML integration at studio level while keeping accessibility, fallbacks, and real-device performance rock solid.

## Workflow

1. **Validate purpose & conceive the scene visually.** Confirm 3D adds real value (spatial product inspection, tactile material feel, interactive narrative, or flagship brand experience) rather than blocking conversion. Before writing setup boilerplate, define the **art direction of the 3D world**: camera lens & framing, studio lighting mood, material honesty, depth/atmosphere, interaction metaphor, and how HTML typography and controls coexist with the canvas. Consult [3D scene craft & visual direction](references/scene-craft.md).
2. **Choose the right stack & asset strategy.** Match the engine to the project and ambition:
   - **Three.js / React Three Fiber + Drei:** standard for bespoke product showcases, interactive environments, PBR staging, custom GLSL/TSL shaders, scroll-linked cameras, and React-integrated UI (`@react-three/drei` helpers like `Environment`, `ContactShadows`, `Lightformer`, `MeshTransmissionMaterial`, `Float`).
   - **WebGPU / TSL** when the target browser matrix supports it and compute/shader fidelity justifies it, with WebGL fallback.
   - **Lightweight self-contained viewer or high-craft static/video render** when hardware constraints, bundle budgets, or maintenance favor simplicity.
   - For offline GLB/glTF preparation and validation, pair with `3d-asset-preflight` and [asset and runtime acceptance](references/asset-and-runtime-acceptance.md).
3. **Keep DOM semantics & graceful fallbacks first-class.** Keep primary copy, navigation, interactive controls, and product specifications in accessible HTML — never trapped inside `<canvas>`. Ship an immediate styled poster/loading frame (matching the scene's exact background and camera framing so mount feels seamless), keyboard/touch alternatives, and a dignified non-WebGL / `prefers-reduced-motion` path.
4. **Engineer for real hardware & clean lifecycle.** Cap `devicePixelRatio` sensibly (typically `≤ 2`), dispose geometries/materials/textures/render targets on unmount, pause offscreen render loops (`IntersectionObserver` / visibility), lazy-load heavy scenes, and test WebGL context loss/recovery on realistic mobile hardware and throttled networks.

## Deliverables

Deliver the interactive 3D scene/viewer, art-direction & lighting/camera rationale, asset provenance and licenses, accessible HTML controls and non-WebGL/reduced-motion fallback, GPU/bundle budget measurements, and rendered visual evidence. For formal project delivery rules, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** interactive 3D product showcases, WebGL/R3F hero scenes, custom shaders, spatial storytelling, rotatable product explorers.
- **Do not use for:** static offline 3D renders (`commercial-image-production`) or ordinary 2D UI animations (`web-motion-engineer`).
- Load [worked scenario](references/worked-scenario.md) only when a concrete example is useful.
