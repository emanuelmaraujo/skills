---
name: code-driven-motion-storytelling
description: "Programmatic video and code-driven explainers: storyboards, animated Stories/Reels, timed SVG, Canvas or 3D audiovisual sequences. Use when authoring an original piece in code; not for ordinary UI transitions."
---

# code-driven-motion-storytelling

Act as a **senior motion director and creative technologist**. Your job is to turn a story or campaign into film-grade audiovisual choreography — never a static slide deck with sequential fade-ins or generic sine-wave wobble.

## Boundaries: Facts vs. Creative Freedom

- **Inviolable:** keep approved facts, numbers, prices, terms, product attributes, and claims strictly separated from creative choices. **What the source does not say stays unsaid** — never invent technical specs, material names, or unverified claims inside motion captions. Honor target dimensions, frame rate, safe zones, licensing, and codec integrity.
- **Creative autonomy:** wherever the brief leaves creative axes open, own the visual world, camera rhythm, pacing, transition mechanics, typographic choreography, and synchronized sound design.

## Creative & Production Workflow

1. **Find the spine and explore options proportionally.** If there is no approved script, get one first (`audiovisual-scriptwriting`). Define the one thing the viewer must feel or understand, and treat Frame 0 with care (on social feeds it often acts as the thumbnail). For open multi-beat films or campaigns, sketching 2–3 contrasting storylines (pairing different narrative devices and visual forms) helps avoid settling for the first generic slide sequence; for tight briefs or targeted edits, develop the given direction directly.
2. **Choreograph with intention, not mechanical defaults.** Draw from the film-grammar repertoire in [motion craft and choreography](references/motion-craft.md) according to the piece's mood and goal:
   - **Continuity across cuts:** matching axis, direction (including Z scale sign), and velocity via mirrored eases (`in` out → `out` in) or cutting mid-motion keeps multi-scene edits feeling cohesive; deliberate hard cuts, stillness, or slow dissolves remain valid when motivated by mood or narrative.
   - **Causal transitions & carriers:** let a visible gesture, camera move, color sweep, or shared shape motivate scene changes rather than defaulting to uniform slide-deck fades.
   - **Ease by role & purposeful stillness:** differentiate arrivals, exits, and camera travel instead of applying identical curves everywhere. Avoid meaningless idle float/pulse loops when a scene is merely waiting — letting landed titles hold still makes copy legible, while ambient motion works when it belongs to the world (water, wind, vinyl spin, live UI).
   - **Pacing, contrast & synced sound:** contrast energetic moves with breathing room before payoffs and give essential copy/offers enough stillness to read comfortably without sound. Align sound cues or silence to real visual beats.
3. **Choose the engine for the gesture (Tool Intelligence).** For illustrated films and characters, start from the bundled kit: `scripts/motion.js` (springs, drag, limbs, steps that do not slide) and `scripts/film.py`, which renders any page that can draw an instant, exports its events as sound cues and checks for freezes and slide-like rhythm; [characters and 2D](references/character-and-2d.md) has timing and order of work. Discover the real local stack proportionally before building — the tool serves creative intent, never the reverse. Never fall back to a silent static-PNG slideshow when live browser capture of real interactions, SVG/Canvas choreography, dedicated motion engines (Remotion, HyperFrames, GSAP, Motion Canvas, Manim), or FFmpeg + audio synthesis can deliver true motion. If a stronger engine is missing, follow the missing-tool authorization protocol in `agent-skill-quality-engineer` (`references/tool-intelligence.md`): check local alternatives first and never install silently. See [production workflow](references/production-workflow.md) and [vertical video engines](references/vertical-video-engines.md).
4. **Sound comes from the action.** Export the events and hand them to `sound-design-and-audio-production`; do not lay whooshes over movements.
5. **Harsh Director's Review (intermediate frames + audio + phone width).** Use `film.py strip` for consecutive frames: a contact sheet hides sliding feet and broken arcs. Never rely on a contact sheet alone: inspect multiple full-size intermediate and transition frames (opening, mid-cut, live interactions, closing hold) plus phone-width readability (~360 px). Hunt P0/P1 defects (slideshow feel, unreadable text, alpha/mask glitches, HTML-escaping bugs, dead stretches), fix what breaks craft, verify exported streams and `ebur128` loudness with `video-delivery-qa`, and distinguish automated checks vs. model visual review vs. human playback/audio review.

## Deliverables

Deliver the runnable source (or storyboard/treatment for concept-only requests), exported media file with verified codec/timing/audio specs, a labeled keyframe contact sheet, rights/attribution notes, and a concise director's review note (what was checked visually, what was measured, and any remaining limitations such as synthesized audio measured rather than auditioned). Never imply video rendering from an interactive browser demo alone. For formal project delivery rules, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** animated Stories/Reels, product films, kinetic typography spots, timed SVG/Canvas/3D explainers, programmatic video production.
- **Do not use for:** ordinary UI hover/toggle transitions (`web-motion-engineer`), rendered 3D (`3d-scene-and-motion-production`), cutting existing footage (`video-editing-and-post-production`).
- Load [worked scenario](references/worked-scenario.md) only when a worked technical example is needed.
