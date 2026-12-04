# Production workflow for scripted motion

## Plan once

- Confirm target, channel, ratio, dimensions, frame rate, duration and delivery formats. Check the project's renderer, fonts, media and permissions before choosing tools.
- Build a treatment around the action the viewer should feel or understand. A fast detail against a stable title can make an operation vivid; a held wide shot can communicate weight or uncertainty. Try the central movement as a short preview. A cut matching direction can pull the eye across shots, while a deliberate break in direction can mark a change of idea. Time sound to the action or use silence to make the arrival felt.
- For production, capture the consequential decisions in shot timing, claims, focal points and audio cues. For diagrams, record states and a static equivalent.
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
| Assembly, animation of raster frames, re-encode and metadata | FFmpeg with a reviewed local build. Use the approved source for product shots, lock frame rate and export preset, and confirm codecs with ffprobe. |
| Browser interactive deliverable | SVG, Canvas, or the existing renderer. Review keyboard access, reduced motion and static equivalent. |
| Demo of a running web prototype | Live browser capture on a virtual clock. An init script replaces `performance.now`, `Date.now`, `requestAnimationFrame` and timers, and seeks WAAPI/CSS animations, so every frame is deterministic. Drive real pointer/touch events (Playwright/CDP) and read on-screen values from the DOM per frame for data-driven captions. Composite in an HTML timeline and encode with FFmpeg. |

- Render the shortest excerpt that exercises the hardest scene, a transition, dense text and intended audio. Capture a labeled contact sheet or representative stills. Check bounds and overlap when a permitted tool can measure them, then inspect the frames visually using product content. Check the same shots in other ratios before promising variants.
- Keep speech, music and effects separate when useful. If transcription or beat analysis is used, treat timestamps as draft evidence. Review language, names, timing, reading load, non-speech cues and speech/music balance by listening. Keep assets and raw transcripts inside the permitted workflow.
- **Post-production & FFmpeg assembly craft (calibrate to genre & channel):**
  - **Subtitles last:** apply burned-in subtitles/captions as the *final* filter stage (after overlays and graphics) so visual layers never obscure captions.
  - **Lossless segment assembly & clean cuts:** prefer per-segment extraction followed by `-c copy` concatenation to avoid generational re-encoding loss. Use brief audio edge fades (often ~`15–30ms` `afade`) across dialogue/music splices to eliminate audible clicks/pops, while preserving intentional hard cuts or percussive transients when editorial rhythm calls for them.
  - **Accurate overlay & caption timing:** shift overlay timestamps cleanly with `setpts=PTS-STARTPTS+T/TB`, and compute output SRT/subtitle timecodes strictly on the *final assembled timeline* (never raw source offsets).
  - **Word-boundary speech cuts:** snap speech edits to verified word boundaries with natural breathing room so dialogue is never clipped mid-syllable.
  - **Measured audio finishing:** measure real loudness with `ebur128=peak=true`; normalize to the **actual destination target** (e.g., around `-14 LUFS` / `≤ -1 dBTP` is a common web/social spoken baseline, whereas broadcast uses `-23`/`-24 LUFS` and dynamic trailers need wider headroom). Duck music beneath speech by ear and measurement (often ~`-10` to `-15 dB` for narration, adjusted to arrangement density), and align SFX attack transients to the visual impact frame.
  - **Deterministic browser/code renders:** assert custom webfonts have actually finished loading (`document.fonts.check(...)`) before capturing any frame, and anchor typing/reveal animations to the full final string width so live text never drifts horizontally mid-reveal.
- Record the exact composition ID, props, output settings and commands. Render the requested artifact, then hand the contract and file to `video-delivery-qa`. If export is blocked, identify the runnable preview or frames and which checks remain blocked.

## Promotional and vertical formats

- Put the hook and product or message in the opening shot. Prove the promise with a product view, action or supplied evidence. Time prices and terms to be readable in their final position and preserve the complete offer through channel variants.
- Compose each output against its crop and overlay. Check a silent playthrough, sound-on when required, a vertical grid cover and the CTA hold. Reframe from the shot list if a crop conceals a product feature or caption.
- In Remotion, keep the frame clock explicit and validate props, fonts and asset readiness. In HyperFrames, verify the local composition contract and seek behavior, then render and sample seam frames. In a frame-to-FFmpeg path, fix fps, duration and color/pixel format and decode the actual delivered streams. Use optional engines only after checking version, license, dependencies and external calls.

For vertical campaign motion, engine-specific controls and timeline acceptance, read the [vertical video engine guide](vertical-video-engines.md).

## Motion from product geometry

In the Sulco study, a record leaves its sleeve, becomes a close-up and recedes behind the offer. Rotation and grooves express the medium and preserve continuity across cuts. A stable final price leaves room for the object's quieter movement. Procedural SVG, outlined display type and PyMuPDF generated frames; FFmpeg encoded the delivery. The mechanism is useful for geometric artwork with predictable frame states. Review small type in the final raster, and use continuous playback to judge rhythm and sound. [Sulco frames](https://github.com/emanuelmaraujo/skills/blob/main/docs/examples/creative-limits/retail/quadros.png)
