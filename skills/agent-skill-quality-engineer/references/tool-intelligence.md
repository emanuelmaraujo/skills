# Tool Intelligence, Environment Discovery & Creative Freedom

> **Core Principle:** The tool must serve creative intent — never let whichever tool happens to be easiest dictate an inferior aesthetic or technical result.

Different machines have different capabilities. Never assume that a tool missing on one notebook is permanently unavailable across machines, and never silently degrade a deliverable (for example, turning a product launch film into a silent static-PNG slideshow) when stronger local runtimes or better engines exist.

## 1. Proportional Environment Discovery

Before complex creative, visual, motion, vector, or media production, run a **brief, read-only capability check proportional to the task** (skip for trivial edits or pure text questions):

- **Runtimes & browsers:** Node/npm/npx, Python, Chromium/Playwright, GPU/WebGL availability.
- **Media & vector tools:** FFmpeg/ffprobe, ImageMagick, Inkscape, resvg/CairoSVG, FontTools, Potrace/VTracer, Blender.
- **Motion & UI engines:** local project packages (`gsap`, `motion`, `three`, `rive`, `remotion`, `hyperframes`, `manim`, `motion-canvas`) and installed system/web fonts.
- **Native model & host capabilities:** image generation/editing, interactive browser capture, vision inspection of rendered pixels, audio synthesis/measurement.
- **Skill visibility:** confirm the skills the task depends on are installed where the host agent discovers them. A skill that exists in the repository but is not installed never activates; report the gap instead of assuming its guidance was applied.

Keep discovery **portable**: never hardcode machine-specific absolute paths inside reusable skills, configs, or templates.

## 2. Combine Native Capabilities with Specialized Tools

Choose the combination that delivers the strongest real artifact rather than forcing everything into one hammer:

| Creative Intent | Prefer | Avoid as a lazy default |
| --- | --- | --- |
| Product / UI launch video | Live Chromium capture of real interactions + kinetic HTML/CSS/SVG or Remotion/HyperFrames + synchronized audio mixed & measured via FFmpeg | Static PNG slides with linear opacity crossfades and no audio |
| Illustrated film or character | `motion.js` + `film.py` (`code-driven-motion-storytelling`), sound cued from exported events (`soundkit.py`) | Cut-outs that slide and fade; a whoosh for each movement |
| Product, matter, light, physics | Blender headless through `studio.py` (`3d-scene-and-motion-production`) | CSS gradients and drop shadows imitating objects |
| Short versions, captions, grade | Edit list with `edit.py` (`video-editing-and-post-production`), or the user's own editor | Speeding the whole film up |
| Deck without an office suite | `python-pptx` + `pptx_preview.py` (`executive-presentation-design`), every page opened | Declaring the visual check impossible |
| Brand mark & logo evolution | Outlined pure Bézier `<path>` SVG masters (zero `<text>` dependencies in distribution files) + optical B&W naked review + separate editable source | Rasterized logos or distribution SVGs dependent on external fonts |
| Photographic art direction | Native image generation/editing or verified real photography calibrated to lighting/materiality | Generic stock placeholders or CSS gradients pretending to be photography |
| Interactive spatial/data motion | Real continuous geometric morphing (`from → to`), delta-time (`dt`), viewport-gated `rAF`, touch/scrubber parity | Crossfading disconnected layers or hover-only physics |
| Visual & media QA | Inspecting actual rendered PNGs, multi-frame transition stills, `ffprobe`, `ffmpeg -xerror`, `ebur128` | Relying solely on YAML/schema validators or tiny contact sheets |

## 3. Missing-Tool Authorization Protocol

When the ideal tool for a high-craft deliverable is not currently available:

1. **Check outside `PATH` first** (standard install directories, local project `node_modules`, virtual environments, browsers already installed) in read-only mode. This library once reported Blender as absent on a machine where it was installed: `blender_run.py where` in `3d-scene-and-motion-production` looks in the usual places.
2. **Evaluate strong already-installed alternatives** (e.g., live Playwright Chromium + FFmpeg + `numpy` audio synthesis when Remotion/HyperFrames is absent) and verify whether they achieve the target craft without compromise.
3. **Weigh real benefit vs. overhead:** only propose installing a new tool when it materially improves visual quality, fidelity, or workflow velocity.
4. **Research before proposing:** confirm the official source/maintainer, **exact license** (OSI open source vs. source-available/company-licensed tools such as Remotion vs. proprietary), whether a local project install suffices vs. global install, disk/system impact, and any API/service cost. Never mislabel source-available or commercially restricted tools as open source.
5. **Never install silently.** Never install global software, system packages, paid services, or external CLIs without explicit user authorization.
6. **Propose transparently** with: tool name, exact creative gain, official source/license, local vs. global impact, and a ready fallback if the user prefers not to install.
7. **Install only after explicit approval** from the official source.
8. **Validate installation** (version check + minimal smoke test) before building the final deliverable.

## 4. Honest Reporting of Verification & Limits

Always distinguish three separate levels of evidence when delivering creative artifacts:
- **Automated tool checks:** schema/SVG assertions, `ffprobe`, `ffmpeg -v error -xerror`, `ebur128` loudness, overflow checks.
- **Model visual review:** direct inspection of rendered PNGs, mobile views, and intermediate/transition video frames.
- **Human review (still required when applicable):** subjective listening to final audio playback, real-device touch feel, and brand taste sign-off.
