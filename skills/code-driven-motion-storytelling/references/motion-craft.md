# Motion craft, choreography, and director's review

Practical film and motion grammar distilled for short-form commercials, Reels, animated Stories, and code-driven explainers. Use these as instruments of judgment — a deliberate artistic moment always overrides a generic default.

## 1. The Vector Law (making cuts feel like one camera)

Most weak code-driven videos fail because each scene is animated in isolation and the viewer's eye momentum dies at every cut.
1. **Axis & direction continuity:** across a cut, preserve the axis (`x`, `y`, or `Z`) and direction. On `Z`, direction is the **sign of scale change**: pushing in (growing) followed by a pull-out (shrinking) breaks momentum unless a clear impact or chapter boundary causes the reversal.
2. **Matched velocity (mirrored eases):** exit on an accelerating curve (`power4.in` / `power3.in`) and enter on its mirrored decelerating curve (`power4.out` / `expo.out`), cutting **mid-motion** at peak speed to preserve momentum (reserve full stops before a cut for deliberate pauses or chapter breaks).
3. **Zero overlap at hard seams:** gate clips strictly (`t < cut` vs. `t >= cut`) so outgoing and incoming scenes never dissolve accidentally unless a deliberate optical transition is authored.
4. **Carriers & causal transitions:** let something visible cause the cut:
   - *Zoom through / Z-dive:* accelerate into a detail (e.g., product cap or texture) and cut mid-flight into a dedicated macro shot.
   - *Object becomes the world:* a shape or product color expands past frame boundaries to become the next stage.
   - *Colour flood:* the hero object holds while the ground sweeps cleanly (`power2.inOut`, ~0.35–0.45 s) into the next world.
   - *Whip / match cut:* brief directional smear (0.13–0.28 s) or matching silhouette across two worlds.
   - *Avoid:* crossfades between unrelated worlds, or cutting from a real photograph straight onto a flat synthetic vector backdrop with no contact shadow.

## 2. Easing, timing, and reading heuristics (calibration, not fixed formulas)

The numbers below are empirical starting points for crisp commercial pacing — bend them freely for contemplative, lyrical, or ultra-snappy pieces:
- **Ease by role:**
  - *Arrivals:* long-tailed deceleration (`expo.out`, `power4.out`, `cubic-bezier(0.16, 1, 0.3, 1)`) gives elements physical weight.
  - *Exits:* crisp acceleration (`power3.in`, `power4.in`), often 40–50% shorter than entrances so leaving never drags.
  - *Camera & colour sweeps:* symmetrical (`power2.inOut`, `expo.inOut`).
  - *Linear:* best for continuous rotation, progress indicators, or constant mechanical speed.
  - *Watch out for:* identical `smoothstep` or `power2.out` on every element, or cartoonish `bounce.out`/`elastic.out` where the tone is editorial or technical.
- **Overlap & stagger:** starting the next element around 30–50% into the previous move often feels fluid (fully sequential can feel robotic; all-at-once can feel flat). Word/line staggers around 60–140 ms are a useful baseline.
- **Reading holds (silent viewing):** as a rule of thumb, important copy needs roughly `0.5 s + 0.3 s × word_count` after landing, and final offers/CTAs usually benefit from ~2 s+ of calm stillness.
- **Dramatic stillness:** a brief still beat (often 0.3–0.75 s) before a major reveal lets the payoff land with weight.
- **Beat grids:** compute beat timestamps from `index × 60 / BPM` (avoid accumulating rounded frame counts, which drift).

## 3. Common motion tells (avoid by default, use only with real cause)

- **Gratuitous idle wobble:** floating, breathing, or pulsing loops pasted onto titles or cutouts merely to fill dead time. (Continuous motion *does* work when it belongs to the subject — spinning vinyl, flowing fabric, live UI, slow architectural light.)
- **Restless titles:** headlines that keep creeping or scaling while the viewer tries to read them.
- **One-slide animation:** keeping the exact same wide framing from start to finish while callouts and cards fade-and-slide-up sequentially.
- **Uniform fade + slide-up:** vary title entrances intentionally (masked line reveals, optical blur-in without translate, luminance steps, depth reveals behind a subject matte).
- **Dead Frame 0 on social feeds:** an empty black frame often becomes the feed thumbnail unless a cover frame is set separately.
- **H.264 banding:** full-screen shallow linear gradients on dark backgrounds frequently band under video compression; solid grounds, subtle grain, or localized radial light compress more cleanly.

## 4. Director's review protocol (no inflated /10 scores)

Never declare success with an automated pass or a generic score out of 10. Extract a 6-frame beat sheet plus seam pairs (`cut − 0.15 s` / `cut + 0.15 s`) and view them at **360 px mobile width**:
1. **Stranger test:** with words covered, do the pictures alone show a clear visual arc? With sound muted, does every line read cleanly in time?
2. **Defect triage (`P0 / P1 / P2`):**
   - **P0:** unreadable text at 360 px, factual omission or invented claim, photographic continuity break (e.g., floating cutout losing ground/shadow), broken cut/blank frame, or prominent AI-slop tell in the hero shot.
   - **P1:** dead stretch > 2.5 s with no narrative purpose, graphic colliding with typography, mechanical/awkward reveal crop, weak opening hook.
   - **P2:** kerning, subtle margin balance, fine polish.
3. Fix every P0 and high-impact P1. If a film feels busy, **cut one-third of the motion** and keep only the moves that guide the eye.

## Testing a visual reveal

When the payoff is a transformation, watch once with the explanatory line hidden. Can a viewer name both the starting object and what it became? If the line gives away the reveal, try delaying it until the silhouette reads. For a chase, use the same test on the goal and the moment of contact. Compare comprehension before changing the whole scene.

## Acting pass for short visual comedy

Use the following comparison when a gag reads clearly but feels mechanical. Duplicate the cut and lock the sound, premise, duration and main contact frame. In the alternative, choose the one thing to watch before, at and after contact. Let the actor notice the problem before moving. Test a still beat after a failed attempt, a glance toward the consequence and a blink only when the character changes plans. Keep background action quiet through the decision. Let nearby spectators react after contact and pass the reaction outwards if that helps the eye follow it.

Check the three frames around the contact and replay silently at normal speed. If the camera hides the setup or the reaction arrives before its cause, fix timing first. Compare both cuts without revealing the method. A tie favors the less costly treatment. This is an experiment, not a required sequence of gestures.

Further reading on [motion hierarchy](https://github.com/iart-ai/motion-design-skills/blob/main/skills/motion-art-direction/SKILL.md), [anticipation and follow-through](https://github.com/madersasuke/minimax-h3-video-skill/blob/main/skills/minimax-h3-local-video-generator/references/animation-principles.md) and [acting with blinks](https://www.animationmentor.com/blog/blink-for-a-reason-acting-advice-from-ilm-lead-animator-shawn-kelly/).
