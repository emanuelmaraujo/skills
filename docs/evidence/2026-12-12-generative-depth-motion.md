# Generative plates, depth from stills and motion runtime

Date: 2026-12-12. Windows 11. Source delivery: the portfolio branch `feat/cinematic-depth` (emanuelmaraujo/portifolio), which added a 2.5D depth lean to a Blender-rendered scroll sequence, a sleeping render loop, frugal frame loading and a generated 404 plate. This cycle turns what that delivery needed into skill guidance. No agent eval was run (see the end).

## What changed in the library

| Skill | Change | Why (from the delivery) |
| --- | --- | --- |
| `web-motion-engineer` | New `references/depth-from-stills.md`; `scroll-patterns.md` gains a depth-lean row, "the loop sleeps" and frugal sequence loading; `SKILL.md` links both | The lean needed fixed-scale depth, edge dilation, a focus plane under the HTML buttons and an amplitude cap found by 1:1 crops. The loop drew ~120 frames/s at rest |
| `web-performance-engineer` | New `references/motion-runtime-audit.md`; `SKILL.md` links it and asks for Save-Data and a sleeping loop | Idle rAF, bytes at 4 s and the LCP element were what moved; Lighthouse-style load metrics alone missed them. Two LCP traps and a stale-server trap were hit |
| `commercial-image-production` | New `references/generative-pipeline.md`; `SKILL.md` links it | Generation had to start from what the subscription already covers, one generation per request, a style lock from the project's own frames, native-resolution truth (1344 px delivered as "1920"), an alignment check on a model-made depth map and a provenance record |

No new skill: each job already had an owner, and descriptions were not changed (no trigger change). `lint-activation` reports the same three confusable pairs as `main` (0.38, 0.31, 0.30), none involving these skills.

Vendor skill decision: `google-gemini/demolab` `nano-banana-parallax` (Apache-2.0) is referenced, not vendored. It requires a paid Gemini API key and one model family; its procedure ideas (alpha planes, fixed stage with overscan, `?p=` QA hooks, contrast checker) are cited in `generative-pipeline.md` §6.

## Measured in the source delivery (Chromium 1194 headless, localhost, n=1 unless noted)

| Signal | Before | After |
| --- | --- | --- |
| rAF calls/s at rest, after all frames loaded (desktop, phone, reduced motion) | ~120 | 0, 0, 0 |
| Bytes at 4 s, desktop / phone | 27.8 / 24.7 MB | 4.7 / 4.2 MB |
| Total bytes after a full scroll, desktop | 28.6 MB | 28.6 MB |
| LCP (desktop / phone) | 160 / 132 ms (poster) | 136 / 96 ms (H1); an opacity entrance had pushed it to ~1.3 s before the fix |
| CLS desktop | 0.0025 | 0.0112 (under 0.1) |
| 404 page | framework default | generated plate, LCP 52–80 ms (H1), CLS ≤ 0.0012, 79–89 KB |

WebKit 2215: four viewports, no errors, no overflow; it exposes no LCP/CLS to these observers. Firefox 1495: BLOCKED, the OS refused to start the binary.

## Execution task added

`exec-idle-hero`: a landing whose canvas hero leans with the pointer and never stops requesting frames. The prompt describes the symptom (laptop hot, fan on while nobody touches the page) and names no technique. The hidden check scores five criteria at DPR 2 on desktop and phone: no frames at rest, the scene still follows the pointer after resting, sharp canvas, no script errors, direction preserved.

Check validated against three workspaces (Chromium 1194):

| Workspace | Result |
| --- | --- |
| Fixture as shipped | 4/5: `sleeps_at_rest` FAIL (56.8 frames/s on both views) |
| Reference fix (wake on input, stop when settled) | 5/5 |
| Loop deleted outright | 4/5: `wakes_on_pointer` FAIL |

## Activation cases added

`sel-depth-lean` → web-motion-engineer, `sel-idle-heat` → web-performance-engineer, `sel-generated-plate` → commercial-image-production; near misses `near-orbit-scene` → web-3d-experience-builder and `near-favicon-vector` → vector-asset-production.

## Not run

- Activation suite and `exec-idle-hero` on Claude Code, Codex, Gemini CLI and Antigravity: SKIP. Agent runs spend tokens and the request was to avoid extra cost without approval. Without a run, this cycle does not claim the new references change outcomes.
- `doctor --probe`: SKIP. Nothing was installed, renamed or moved.
- Real-device thermals, battery and on-device reading of the portfolio: need a person and a device.
