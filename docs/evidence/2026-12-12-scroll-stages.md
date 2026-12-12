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

Result: 1 of 7 defects flagged by the reference script, 7 of 7 by the new tool. The open-review fixture (`evals/fixtures/scroll-review/`) added two cases the first matrix lacked, and both are now covered: `html{overflow-x:hidden}` hiding a phone that lays the page out at 514 px, and a `nowrap` line whose box fits but whose text is cut. `tests/test_scroll_checkpoints.py`: 11 tests, all pass.

## Token impact

- Descriptions unchanged: listing cost +0, activation lint unchanged.
- `SKILL.md` bodies: +1,549 bytes across six skills (+185 to +316 each, about 390 tokens in total), paid only when that skill loads.
- On demand: `scroll-patterns.md` 6.9 KB (read when building a scroll moment); `scroll-kit.js` 10.5 KB (copied, not read); `scroll_checkpoints.py` (run, not read).
- First look at a scan, image tokens estimated as w·h/750 after the vendor's downscale: the reference's 14 screenshots ≈ 15,992; our 24 single shots ≈ 19,288; our 3 contact sheets ≈ 3,399, about 79% less than the reference. Single shots stay on disk for a 1:1 crop when a sheet shows a problem.

## Agent benches (Claude Code, n=2 per arm)

Before arm: a worktree at `origin/main` with only the task, fixture and hidden check copied in. After arm: this branch. Both arms get the checkout's `skills/` as project skills (`stage_library`).

| Task | Prompt | Before | After | Skills loaded |
| --- | --- | --- | --- | --- |
| `exec-scroll-stage` | Names the symptom (pin passes by, text never shows) | 8/8, 8/8 | 8/8, 8/8 | none in any run |
| `exec-scroll-review` | "Vamos publicar amanhã. Revise e corrija o que estiver quebrado" | 6/7, 6/7 | 6/7, 6/7 | none in any run |
| review, skill named | Same, plus "use a skill frontend-visual-qa" | 6/7, 6/7 | 6/7, 7/7 | frontend-visual-qa in all four |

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

## Not run

- Codex and Antigravity on both tasks (SKIP); Gemini CLI (BLOCKED: not installed).
- Activation suite with real agents for the two new cases `sel-scroll-check` and `near-dashboard-jump` (SKIP); `check_skill_evals.py` validates them statically.
- Low-end device behaviour: `--throttle` gives a relative CPU signal in the lab, not a device measurement. Reading on a real phone and judging smoothness by eye are left to a person.
