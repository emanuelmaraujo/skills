# Production workflow for scripted motion

## Plan once

- Confirm target, channel, ratio, dimensions, frame rate, duration and delivery formats. Check the project's renderer, fonts, media and permissions before choosing tools.
- Create a shot list with time or frame range, factual claim and source when applicable, visual subject, attention point, transition and audio cue. Define what the viewer should understand before each cut. For diagrams, define states and a static equivalent.
- Give each composition a stable ID. Record props, source assets and versions, font fallback, seed and frame/time origin. Convert time to frames using the declared frame rate and verify the last valid frame. Drive exported scenes from time or frame and seed. Expose a deterministic seek or render path if the engine supports it. Keep interactive state out of the export path unless captured as reproducible inputs.

## Reusable tracks

- For diagrams, name states and transitions in a table with source, destination, trigger, viewer explanation and static equivalent. Verify a straight run and a replay/seek when the chosen format supports them.
- For captions and audio finishing, keep dialogue, timing and final mix editable. Validate language, norms for sound cues, accents, speaker names and intended delivery (burned-in or sidecar). Record a concise note per manual correction. Check an excerpt with dense captioning and one with music/cue overlap.
- For scale-out, keep output data, template and asset references separate. Archive a known-good render sample with composition ID, frames, settings, attribution and destination. Export an editable timeline only if the receiving editor and format are part of scope. Verify reimport and preserve supported editability independently of the flattened MP4.

## Render a representative excerpt

| Requirement | Candidate when supported |
| --- | --- |
| Parameterized, editable React video | Remotion. Confirm project licensing, renderer and dependencies. [Agent Skills](https://www.remotion.dev/docs/agents/skills) |
| HTML/CSS composition with exported video | HyperFrames. Validate the actual render path, local asset resolution and any browser requirement. [HyperFrames](https://github.com/heygen-com/hyperframes) |
| Vector explainer or mathematical visualization | Motion Canvas or Manim, based on the stack and what must remain editable. [Motion Canvas](https://github.com/motion-canvas/motion-canvas) · [Manim](https://github.com/ManimCommunity/manim) |
| Browser interactive deliverable | SVG, Canvas, or the existing renderer. Review keyboard access, reduced motion and static equivalent. |

- Render the shortest excerpt that exercises the hardest scene, a transition, dense text and intended audio. Capture a labeled contact sheet or representative stills. Check bounds and overlap when a permitted tool can measure them, then inspect the frames visually using product content. Check the same shots in other ratios before promising variants.
- Keep speech, music and effects separate when useful. If transcription or beat analysis is used, treat timestamps as draft evidence. Review language, names, timing, reading load, non-speech cues and speech/music balance by listening. Keep assets and raw transcripts inside the permitted workflow.
- Record the exact composition ID, props, output settings and commands. Render the requested artifact, then hand the contract and file to `video-delivery-qa`. If export is blocked, identify the runnable preview or frames and which checks remain blocked.
