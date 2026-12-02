# Cinematic Scroll Storytelling, Feeling Curves & Scrubbed Video Engineering

On-demand craft reference for **Experience** and high-impact **Persuade** surfaces where scroll drives narrative transformation, spatial depth, or continuous media playback. Do not apply heavy scroll choreography to **Operate** dashboards or **Read** documentation.

## 1. Emotional Architecture Before Mechanics

Great scroll experiences fail when built backwards from a list of cool visual effects. Design the **emotional arc** first:

1. **Map the Feeling Curve (`emotion → visual cause`):** write out each act's intended visitor feeling (e.g., *curiosity → intimacy → awe → conviction → calm resolve*) and the *specific visual change* that produces it. If two consecutive acts aim for the same feeling, cut or merge one — flat plateaus kill momentum.
2. **Engineer the Peak-End Rule:** visitors remember the **single strongest peak** and the **closing state** disproportionately.
   - Give the peak **silence before it** (quieter pacing or generous negative space right ahead of it), the **largest scroll budget**, and the **highest visual craft investment**.
   - Never let the closing act fade out to an empty stage or a generic abrupt footer — resolve the visual world cleanly into the final decision or invitation.
3. **Run the Tell-Someone Test:** finish the sentence *"It's the site where ___"* strictly from a visitor's memory of the subject — **never** naming a dev technique (*"parallax"*, *"pinned video"*, *"3D scroll"*). If you can only describe the mechanism, the narrative concept isn't sharp yet.
4. **Calibrate pacing as emotional time:** scroll distance (`vh` or timeline span) equals subjective time. Short spans (`80–120vh`) feel brisk and decisive; long spans (`220–360vh`) feel contemplative or monumental — never assign identical scroll lengths to every section mechanically.

## 2. Dimensional Hero Layering & Embodiment Seasoning

- **True layered depth (over flat fade-ins):** when photography, illustration, or 3D assets lead the opening viewport, separate **background environment**, **primary subject**, **foreground occlusion plane**, and **atmosphere/type** onto independent layers moving at subtle differential scroll rates. Ensure the resting initial composition (`scrollY = 0`) and `prefers-reduced-motion: reduce` state already read as a complete, intentional editorial poster.
- **Embodiment seasoning (pick 1–2 subtle touches max):** make the world feel alive without distracting from content:
  - *World-level pointer parallax:* gentle multi-plane depth shift responding to cursor position (prefer subtle scene shift over cliché 3D card-tilt).
  - *Dwell detail:* a quiet secondary shift or illumination that rewards pausing on a focal moment.
  - *Scroll-velocity modulation:* subtle typographic tracking, grain, or camera lean shaped by scroll velocity and damped cleanly back to rest.
  - *Accumulating visitor trace:* a restrained visual mark left by exploration (progress spine, lit chapters, subtle trail).
  - Gate all pointer-reactive seasoning strictly to `@media (hover: hover) and (pointer: fine)` and disable motion seasoning under `prefers-reduced-motion: reduce`.

## 3. Portable Scroll-Scrubbed Video Engineering (Zero Vendor Lock-In)

When a narrative genuinely calls for scrubbed video playback tied to scroll position (e.g., product disassembly, architectural walkthrough, studio lighting sweep), avoid brittle raw `<video src="...">` streaming or bloated frame dumps:

### A. Defeat Static-Host Seek Failures with Blob URLs
Many static hosts and preview servers fail or throttle HTTP `206 Partial Content` byte-range requests, leaving `video.seekable` empty (`[0, 0]`) and causing `currentTime` writes to snap back to `0`.
- Fetch the encoded clip once (`fetch(url).then(r => r.blob())`) and bind `video.src = URL.createObjectURL(blob)` (revoking the object URL on unmount). Once buffered in memory, frame seeking is instant and host-independent.
- Show a lightweight poster frame immediately (`poster="..."`) so viewport 1 never flashes black while the clip initializes.

### B. Encode Specifically for Scrubbing (Tight GOP, Not Bloated All-Intra)
Standard web MP4s place keyframes every 2–10 seconds (`-g 250`), forcing the decoder to decode hundreds of frames on every backward scroll tick. Pure all-intra (`-g 1`) solves seek latency but inflates file sizes drastically. A **tight GOP** strikes the production sweet spot:
- **Desktop cut:** native target resolution (e.g., `1280w`–`1920w`), H.264 `yuv420p`, `-g 8` (keyframe every ~8 frames), `-an` (strip unused audio), `-movflags +faststart`, subtle `-vf "unsharp=3:3:0.3"` if softness occurs after scaling.
- **Mobile cut:** dedicated `720w` (or **native `9:16` portrait cut** rather than letterboxed/cropped `16:9`), tighter `-g 4` for fast mobile hardware-decoder seeks.

### C. Mobile Hardening & Decoder Safety
- **Seek coalescing:** never hammer `video.currentTime = target` on every raw `scroll` event. Track `pendingTime` and only issue the next seek after the previous `seeked` event resolves (or on an `rAF` guard) so rapid iOS/Android flicks never stall the hardware video decoder.
- **iOS Safari priming:** trigger a silent `play() → pause()` prime on the first user touch/pointer interaction so iOS unlocks frame rendering for scrubbed `<video muted playsinline preload="auto">`.
- **Stable mobile viewport math:** ignore height-only `resize` events triggered by mobile browser URL bars collapsing/expanding so pinned scroll ranges don't jump mid-read; use `100svh` for hero heights.
- **CSS sticky safety:** never place `overflow-x: hidden` on `html`, `body`, or any ancestor of a `position: sticky` stage — it silently breaks sticky pinning across browsers. Always use `overflow-x: clip`.

### D. Seamless Multi-Clip Camera Handoffs
- When chaining multiple clips or transitioning between rendered video and static frames, extract the **actual encoded first and last frame** of the video (via FFmpeg) rather than original pre-encode stills — encoder color matrix and compression shifts otherwise create visible seam flashes.
- For continuous spatial walkthroughs, preserve matching camera travel direction and angular velocity across clip boundaries to prevent visual "rewind stutter".

## 4. Cold Feel-Check Verification

Before shipping any scroll-driven experience, run a **Cold Feel-Check** alongside technical QA:
1. Open the built page at `1440×900` and `390×844` and scroll top-to-bottom at realistic reading pace without inspecting DevTools.
2. Jot **one honest word** for what each act actually made you feel (e.g., *"crisp"*, *"slow"*, *"repetitive"*, *"striking"*, *"abrupt"*).
3. Diff those words against your planned Feeling Curve. Fix dead zones, sluggish scroll-jacking, or unmotivated repeats before polishing micro-CSS.
4. Test `prefers-reduced-motion: reduce`: every act must remain legible, visually composed, and navigable without motion sickness or hidden opacity-0 content.
