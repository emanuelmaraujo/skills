# Scroll stages: executable kit, checkpoint QA and two benches

Date: 2026-12-12. Windows 11, Chromium headless shell 1248, Claude Code only. Codex and Antigravity were not run (SKIP: budget for this cycle); Gemini CLI is not installed (BLOCKED). Every agent number below is n=2 per arm: observations, not rates.

## What was compared

Reference: `scrolltide/ai-studio-skill` at `c8f31ea93ee2`. The fork `0xGoldTooth/ai-studio-skill` has the same HEAD. Licence: MIT for `SKILL.md`, patterns, checks and scripts; `library/*.md` builds are all rights reserved and were not read into this repository.

| Area | Reference | This library before | Decision |
| --- | --- | --- | --- |
| Scroll engine | Vanilla rAF loop, sticky stages, beat windows, monotone time remap, frame streaming | Strategy and pitfalls in prose (feeling curve, scrubbed video, iOS priming), no runnable kit | Adopted, rewritten: `web-motion-engineer/assets/scroll-kit.js`, measure-then-render across all stages |
| Scroll QA | `scrollshot.mjs`: forward screenshots per checkpoint | `layout_stability.py`, dual-lens QA, no scroll pass | Replaced with `frontend-visual-qa/scripts/scroll_checkpoints.py` (below) |
| Method | Rebuild a library build exactly, then rebrand | Surface modes, peak-end, art direction from the subject | Rejected: template copying, and it imposes an identity |
| House style | Fonts, palette and spacing measured from 317 builds | None imposed | Rejected: imposed identity |
| Promotion | "Mentioning Scrolltide" section with UTM links | n/a | Rejected |

The library already did better on: surface modes that keep cinematic scroll off dashboards and productivity UIs, the feeling curve and peak-end rule, scrubbed-video engineering (GOP, range requests, iOS priming) and two-lens QA.

## Tool detection matrix

Eight fixtures in `evals/fixtures/scroll-checkpoints/`, one defect each, scanned on desktop 1440×900, phone 390×844 and phone with reduced motion, all at DPR 2.

| Fixture | Defect | `scrollshot.mjs` | `scroll_checkpoints.py` |
| --- | --- | --- | --- |
| stage-good | none | clean | clean (0 false positives) |
| stuck-sticky | `overflow:hidden` on an ancestor breaks the pin | missed | blocking, names the ancestor |
| reduced-hidden | copy never shown under reduced motion | missed (no reduced pass) | blocking in the reduced pass only |
| mobile-overflow | 120vw marquee | missed (emulated `scrollX` stays 0) | blocking on phone only, with culprit and cut copy |
| mobile-media | phone-only image 404, dead video | flagged | blocking |
| jank | 45 ms work per scroll frame | missed | note: dropped frames vs estimated vsync |
| lowres-canvas | canvas without DPR | missed | blocking |
| one-way | stage does not rewind | missed (no reverse pass) | note: reverse pass differs |

Result: 1 of 7 defects flagged by the reference script, 7 of 7 by the new tool. The open-review fixture (`evals/fixtures/scroll-review/`) added two cases the first matrix lacked, and both are now covered: `html{overflow-x:hidden}` hiding a phone that lays the page out at 514 px, and a `nowrap` line whose box fits but whose text is cut. `tests/test_scroll_checkpoints.py`: 13 tests, all pass (see the consolidation section for the two added).

## Token impact

- First cycle: descriptions unchanged. Consolidation: one description changed (`frontend-visual-qa`, 251 → 270 chars, +19 chars in every listing), activation lint has no new pair.
- `SKILL.md` bodies: +1,549 bytes across six skills (+185 to +316 each, about 390 tokens in total), paid only when that skill loads.
- On demand: `scroll-patterns.md` 6.9 KB (read when building a scroll moment); `scroll-kit.js` 10.5 KB (copied, not read); `scroll_checkpoints.py` (run, not read).
- First look at a scan, image tokens estimated as w·h/750 after the vendor's downscale: the reference's 14 screenshots ≈ 15,992; our 24 single shots ≈ 19,288; our 3 contact sheets ≈ 3,399, about 79% less than the reference. Single shots stay on disk for a 1:1 crop when a sheet shows a problem.

## Agent benches (Claude Code, n=2 per arm)

Before arm: a worktree at `origin/main` with only the task, fixture and hidden check copied in. After arm: this branch. Both arms get the checkout's `skills/` as project skills (`stage_library`).

| Task | Prompt | Before | After | Skills loaded |
| --- | --- | --- | --- | --- |
| `exec-scroll-stage` | Names the symptom (pin passes by, text never shows) | 8/8, 8/8 | 8/8, 8/8 | none in any run |
| `exec-scroll-review` | "Vamos publicar amanhã. Revise e corrija o que estiver quebrado" | 6/7, 6/7 (6/6, 6/6 rescored) | 6/7, 6/7 (6/6, 6/6 rescored) | none in any run |
| review, skill named | Same, plus "use a skill frontend-visual-qa" | 6/7, 6/7 (6/6, 6/6 rescored) | 6/7, 7/7 (6/6, 6/6 rescored) | frontend-visual-qa in all four |

Time, tokens and cost per run (Claude's own accounting):

| Run | Before | After |
| --- | --- | --- |
| stage r1 / r2 | 77.9 s, 1.26 M / 64.6 s, 0.80 M | 59.6 s, 0.59 M / 67.5 s, 0.63 M |
| review r1 / r2 | 70.1 s, 0.70 M, $0.87 / 83.6 s, 1.17 M, $1.01 | 64.5 s, 0.62 M, $0.81 / 64.9 s, 0.61 M, $0.83 |
| review named r1 / r2 | 264.0 s, 1.97 M, $1.56 / 97.5 s, 1.04 M, $1.03 | 166.0 s, 1.24 M, $1.08 / 172.1 s, 1.47 M, $1.15 |

Reading:

- With no skill named, Claude never loaded a skill in either arm, so the first two rows compare the same behaviour and their time and token differences are noise. They do not measure this change. Triggering was not changed in this cycle, because descriptions were left alone on purpose.
- Every review run fixed pin, canvas, reduced motion, phone layout, errors and direction, by reading source. Every run missed the stage that does not rewind. That latch is commented as intended in the fixture (`keep the roast from "un-roasting"`), so the criterion is debatable, and the tool reports it as a note, not as blocking. No run in the first two rows checked the phone in a browser (`checked_phone` false in all four review runs).
- With the skill named, both arms loaded `frontend-visual-qa`. Both new-skill runs ran `scroll_checkpoints.py` and checked the phone in a browser; one of the two old-skill runs did not check the phone. The tool's reverse-pass note ("way back up… a bug for a scrubbed stage") reached both new-skill runs. One removed the latch (7/7); the other named the fix in its report but left the code as commented (6/7). Mean 0.93 vs 0.86 is one criterion in one run: an observation, not an effect size.
- Cost per run with the skill named: $1.03–1.56 before, $1.08–1.15 after. The new arm was not more expensive, and its spread was narrower, at n=2.
- What this supports: once the skill is loaded, the new step puts the hard-to-see defect (direction of scroll) in front of the agent. What it does not support: that agents will load the skill on their own for this kind of request. They did not, before or after.

## Consolidation: why the skill was not selected, and what changed

### Diagnosis

| Suspect | Finding | How it was checked |
| --- | --- | --- |
| Runner | Not the cause for the review task: the init event lists 104 skills, `frontend-visual-qa` among them. It was the cause for one activation case: the activation runner starts in an empty workspace, so a prompt about "esta landing" makes the agent look, find nothing and stop before choosing a skill (2 of 2 misses read this way). That case was dropped; such prompts belong in execution tasks. | `system/init` event of the bench logs; the agent's own words in the two miss logs |
| Discovery | Works: installed 84/84 and discovered 84/84 on Claude Code and Codex (exact probes), 79/84 on Antigravity (model-reported) | `skills.py doctor --probe` |
| Description | The cause. The old text ("Use when evaluating rendered web interfaces…") had none of the requester's words: review, publish, broken, mobile, scroll, sticky. The offline router put `frontend-visual-qa` in no top-3, not even for its own four cases | `skills.py route`, over all activation cases |
| Agent configuration | Not the cause: same `--setting-sources project,local` in both arms, and the skill loaded whenever it was named | bench 3 |

### Structural finding for the whole library (no audit of the 84)

- The listing is about 19,350 chars. Claude Code's budget is 1% of the context window, about 8,000 chars at 200k. In this session's own listing, many descriptions were cut at about 60 chars, so the opening words do the routing. `lint-activation` now says so when a library passes 8,000 chars.
- Codex: in the exact prompt that `codex debug prompt-input` renders, all 108 listed skills (84 ours, 24 external) show their name and path only. Not one description survives. A real session with a known model window was not measured. Fewer installed skills per agent, through the existing install profiles, is the lever. Not changed in this cycle.
- Antigravity: the five skills it did not list are the five longest descriptions (296–472 chars); 294 and shorter were listed. `lint-activation` now flags descriptions over 295 chars (5 skills, advisory only). They were not edited in this cycle.

### Change

- `frontend-visual-qa` description: "Use to review a built web page or app in a real browser before you publish it: broken or overflowing mobile layout, scroll and sticky sections that stall, blurry HiDPI canvases, colliding labels, and craft against its own direction. Not for static files or API-only PRs." (270 chars, opening 60 chars name the job.)
- The router's Portuguese bridge gained `rolag→scrol`, `celul→mobil`, `quebr→broke`, `presa→stick`. With the old description these change nothing (35/45 both ways), so they do not explain the gain.

### Results

| Check | Before | After | Kind |
| --- | --- | --- | --- |
| Offline router, 45 positive cases, expected skill first | 29 | 32 | deterministic proxy |
| Offline router, expected skill in top 3 | 35 | 38 | deterministic proxy, no new miss |
| `lint-activation` pairs ≥ 0.30 involving `frontend-visual-qa` | 0 | 0 | deterministic |
| Activation, `sel-scroll-check` (Claude) | miss (n=1) | selected, 2 of 2 wordings tried | real agent, observation |
| Activation, `sel-static-qa`, must stay with `visual-delivery-qa` | correct (n=1) | correct, 2 of 2 | real agent, no stealing seen |
| `exec-scroll-review`, prompt names no skill (Claude) | skill loaded 0 of 4; phone checked 0 of 4 | skill loaded 2 of 2; phone checked 2 of 2 | real agent, n=2 |
| `exec-scroll-review` score (6 criteria) | 6/6 in all 4 | 6/6, 6/6 | the hidden check no longer separates the arms |
| `exec-scroll-review` time, tokens, cost | 64.5–83.6 s, 0.61–1.17 M, $0.81–1.01 | 162.9–331.4 s, 0.94 M, $1.00 each | Claude's own accounting |

Reading: the skill is now chosen for an unprompted pre-launch review, and it makes the agent look at the phone in a browser. On this fixture, that did not change the outcome score, and it cost two to four times the wall time. A second wording (246 chars) was tried and dropped: one miss, which the log shows was the empty-workspace artefact above. Real-agent cost in this consolidation was $7.70 by Claude's accounting: ten activation runs and two execution runs.

### Benchmark criterion

`stage_rewinds` is no longer scored. The fixture's author latches the stage on purpose ("keep the roast from un-roasting"), so keeping the latch respects "sem mudar a direção visual". The check reports it under `informational`. Rescored from the recorded criteria, without new runs: every one of the eight earlier review runs is 6/6, including the one that removed the latch. The earlier "0.93 vs 0.86" was that one criterion only, and it no longer stands. Unfixed fixture: 2/6. Reference fix: 6/6.

### Tool and kit review

| Area | Finding | Change |
| --- | --- | --- |
| False positives | A closed menu (`role=menu`, opacity 0, visibility hidden), a moving logo ticker, pixel-art canvas and a 3D canvas capped at 1.5× were 8 blocking items across 3 views | Closed overlays and `[inert]` skipped; moving copy past the edge is a note; `image-rendering: pixelated` skipped; a 1.5–2× cap is a note. New fixture `intended-hidden.html`: 0 blocking. All 8 earlier defect fixtures still caught |
| Silent degradation | Without Pillow: no sheets, blank-band, hold or reverse checks, and no word about it | A note says what did not run |
| Local server | A malformed, multi or suffix `Range` header raised an error or sent a wrong length | Falls back to the whole file; unit test |
| Performance | Text probe read every ancestor's computed style per element | One read per element per probe (cached) |
| Kit `fitText` | Its ResizeObserver reacted to the height its own fit changes: risk of a "ResizeObserver loop" error, which the QA tool would flag | Refits on width only; late font callback ignored after cleanup |
| Kit `loadFrames` | A count of 0 loaded `urlFor(undefined)` | Returns a no-op cancel |
| Portability | Kit imports in Node without touching `window` (SSR-safe), no dependency; tool needs Python, Playwright and optional Pillow, exits 3 (BLOCKED) without a browser | No change |
| Security | Server binds 127.0.0.1 on a random port; reports carry selector paths, never page text; credentials only through a saved storage state | No change |

### Contact sheets and aesthetic review

The sheets stay the first layer, and their cost estimate is unchanged. The guidance in `frontend-visual-qa` and `scroll-patterns.md` used to say "open single shots only where flagged". It now says to judge type, sharpness and craft on `--full-res` shots of the key beats and of every flagged stop, at 1:1 crops. A sheet is a map, not the review.

### Compatibility

| Agent | Structural (this cycle) | Effectively tested |
| --- | --- | --- |
| Claude Code | installed 84/84, discovered 84/84 (exact) | activation and execution runs above |
| Codex | installed 84/84, discovered 84/84 (exact); descriptions dropped in the rendered listing | not run (SKIP: no paid bench repeated) |
| Antigravity | manifest entry current, 79/84 listed; the five missing are the longest descriptions | not run (SKIP) |
| Gemini CLI | links installed 84/84 | BLOCKED: CLI not installed |

The kit is plain ES modules and the tool a plain Python script, so neither depends on the agent.

## Not run

- Codex and Antigravity on both tasks (SKIP); Gemini CLI (BLOCKED: not installed).
- Activation suite with real agents: run only for `sel-scroll-check` and `sel-static-qa` on Claude (above); `near-dashboard-jump` and the rest of the suite were not run (SKIP).
- Execution benches were not repeated on the other tasks; earlier results stand.
- Low-end device behaviour: `--throttle` gives a relative CPU signal in the lab, not a device measurement. Reading on a real phone and judging smoothness by eye are left to a person.
