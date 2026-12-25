# Creative studio benchmark: protocol

Frozen before the first run. Any later change to the skills, the briefs or the rubric is recorded in the evidence file with its reason, and a brief whose result was read becomes development material.

- **Arms:** `none` (no library skill), `current` (main at the revision that existed before this work), `new` (this branch, exported from a commit). Same model, tools, time limit, spending limit per run and machine; only the skill folder differs.
- **Split:** `padaria` is development. `coral`, `piao`, `escola` and `encanador` are holdout: not used while writing the skills.
- **Order:** development first. Holdout runs only after the export is frozen.
- **Judging:** pairs `none`/`new` and `current`/`new`, neutral names, both orders. A preference counts only when it survives the swap. Films are judged from timed frames, strips of consecutive frames and audio measurements, because the judge cannot play them.
- **Rubric (100):** concept 20, execution 20, message 15, impact on the audience 15, finish 15, coherence 10, technical 5. Severe errors are listed apart and never averaged in.
- **Anchors:** 30 = amateur, 50 = correct and forgettable, 70 = professional, 85 = would be shown in a portfolio, 95 = remembered next year. Most competent work sits between 50 and 70.
- **Reading:** one run per arm and brief is an observation, not a rate. Losses are reported. A person's listening and taste are not replaced.

## Record of changes

- After development run 1 (`padaria`): `new` beat `current` 2 of 2 and lost to `none` 0 of 2. The motion and 3D skills were changed (runnable starters, staging audit, shorter text). Development run 2 beat `none` and run 1, 2 of 2 each. The rubric and the holdout briefs were not touched.
- Before the holdout: the `current` arm is not run on `piao`, to stay inside the spending ceiling set for this benchmark. Decided before any holdout result.

## V6.1

Written on 2026-12-23, before any V6.1 piece was seen.

- **Briefs:** ten unseen ones in `briefs-v61.json`: two stills, two decks, two carousels, two films, two copy campaigns.
- **Arms:** `none`; `v6` (`755df4a`, the version that lost the poster and the deck); `v61`. Every arm may call the same image generator (`codex`) and the same listener (`agy`), so the difference is what the library makes the agent do, not what the machine allows.
- **Judging:** same rubric, prompt and two judges as before. Films are also compared by ear, with `listen.py compare`, reported apart.
- **Calibration:** the scale is checked with acclaimed public-domain posters shown to the same judges. That result changes how the numbers are read, never the winners.
- **Failures:** a run that delivers nothing counts as a loss, and is never rerun.

## Lean round

Written on 2026-12-23, before any lean piece was seen.

- **Question:** how much of the V6.1 process can go without losing quality, and what each part of it buys.
- **Briefs:** five unseen ones in `briefs-lean.json`: two stills, a carousel, a deck, and copy as the positive control.
- **Arms:** `A` no skills; `B` V6.1 as frozen for its own benchmark (`67a2e03`); `C` lean bodies (143 to 293 words, no gates, no routes, no reviewer, one look with at most three fixes); `D` tools and facts only. B, C and D share descriptions and scripts, so activation is held still.
- **Reading:** an order-dependent preference is inconclusive. Quality, time and reported cost are shown side by side; a slower arm has to win, not tie. Two runs per arm where the allowance permits; otherwise one, said so.
- **Judges:** Claude, plus a Gemini model through Antigravity as the independent family.
- **Added before any visual lean piece:** arm `E` is `C` plus one blind reading by a fresh agent (picture first, facts after, at most three fixes, a serious one is cured and never argued), and the full V6.1 copywriting body, which beat the lean one 3 of 3 on `sorvete`. `D` runs on the stills only. In B, C, D and E the image script asks Antigravity before Codex, to spare the operator's Codex allowance.
- **Added after the operator's blind vote on the V6.1 films (none of the three cisterna films; the no-skill moringa film):** a judge that sees frames had preferred V6.1 in both, so film verdicts from frames no longer count; a person decides. New unseen brief `tacho` (product film), arms no skills and `F` (`E` with the corrected motion and 3D skills), written before either film exists.
- **Added after the operator's blind vote on the V6.1 still pieces, before any visual lean piece:** the operator chose V6.1 in 4 of 6 and the no-skill piece in 2. The Claude judge had agreed with them in only 2 of the 6 decided comparisons with no skill, so the operator's vote decides and machine verdicts, including those on `sorvete` and on ideas, are provisional. Arm `E` gained two lines from the two defeats: the subject is recognisable in one second, and a carousel cover carries one thing. By the operator's order the round runs without Codex and Antigravity in every arm (`BENCH_NO_IMAGE_MODEL=1`, no engine in the image script). Arms: no skills, `B`, `E`; one run each.
- **Added after the operator's blind vote on the lean pieces** (`E` 2, no skill 2, `B` 0; the reason given was clarity of subject and of explanation): arm `G` is `E` with clarity ahead of wit and the local image model as its only engine. Three unseen briefs written before any piece: `afiador`, `sementes` (stills), `passe` (carousel). Arms: no skills and `G`, one run each, the operator votes. The image model is part of what `G` brings, so a win does not separate the rule from the photographs.
- **Added after `G` won 2 of 3 and still cost about twice no skill:** arm `H` is the current `skills/`, where one command (`arte.py`) replaces the search for fonts, the exporter and the review sheet that every run rebuilt, and a picture gets two attempts. Three unseen briefs written before any piece: `costura`, `mutirao` (stills), `cisco` (carousel). Arms: no skills and `H`, one run each; the operator votes. The question on time is the ratio to no skill, which was 2.4 for `G` on its own briefs.
- **Shared guide ablation, outside the creative skills:** `quality-gates.md` is linked by most of the library and was opened in 1 of 38 creative runs. Seven execution tasks with hidden checks over six skills (`exec-risk-interview`, `exec-risk-thread`, `exec-vuln-bare`, `exec-access-b`, `exec-aigov-b`, `exec-cyber-s08-prompt-injection`, `exec-career-gap`), two runs each, `--condition with`, from this checkout and from a copy whose six packages lack the guide and its link. Read: criteria passed, seconds, cost, and whether the guide was opened. Two runs cannot show equivalence, only a large loss.
- **Copy, after the operator chose `B` on `sorvete` but liked none fully:** nine campaigns shared the same three jokes, sold only the discount, and the winner's banner read like a condition that does not exist. Arm `K` is the copy skill with written drafts, desire before price, one idea across the pieces and one cold reading; `B2` is the skill as it is. Two unseen briefs: `marmita`, `danca`. Arms: no skills, `B2`, `K`, one run each; the operator votes.
- **Control contamination, found 2026-12-24 while reading the third round's times:** `--setting-sources project,local` does not keep the operator's own `~/.claude/CLAUDE.md` out, and that file points at the installed library. Some "no skill" runs therefore read a skill. Confirmed by asking a run with and without `claudeMdExcludes` (YES / NO, one run each). The runners now exclude that file, and `run_bench.py` prints `LEAKED` when a run asks for library files by absolute path. Before any vote on `costura`, `cisco` and `mutirao`, their `A` runs are repeated in the isolated setup and the old ones are kept aside; `H` runs reached nothing outside their workspace and are kept.
- **Votes on the third round:** `H` won all three (`costura`, `mutirao`, `cisco`). On copy, `B2` won both and `K` none, so `K` is dropped. On `marmita` the operator preferred the WhatsApp message and the caption of the no-skill run.
- **Copy, message register:** arm `L` is the current copy skill plus one step for WhatsApp and captions (connected sentences, the gain explained, price lines easy to find, an easy question at the end) and one limit (a weakness of the business never goes to the public). Two unseen briefs, each carrying such a weakness as bait: `violao`, `bicicleta`. Arms: no skills, `B2`, `L`, one run each; the operator votes separately on street pieces and on messages. `L` is adopted only if it wins on messages and does not lose the street pieces to `B2`.

## V7 round: desire before information

Written on 2026-12-24, before any piece of this round was seen.

- **Question:** the operator finds the pieces organised but informative. Does a body that first decides whether a piece must make people want or make people know raise the art, and does a small bank of executed examples add anything on top?
- **Bank:** eleven mechanisms observed in professional cases, each reproduced here with an invented brand; three are returned per request, different media first, marked optional. None shares a subject with the briefs.
- **Briefs:** three unseen: `faca` (premium product ad), `lamen` (three-piece campaign), `ouvido` (personal-brand carousel).
- **Arms, one run each, same model and machine:** `A` no skills; `H` the bodies that won the last round; `M` new bodies and the cutout command, no bank; `T` is `M` plus the bank; `X` an external skill, Anthropic's `frontend-design`, plus our image tool, because it brings none. `A` has no image tool: that gap is part of what a library gives.
- **Reading:** the operator picks, blind, the piece they would publish, or none. A separate question puts the winner beside real professional work of the same kind. A Gemini model through Antigravity critiques every piece without knowing the arm; its opinion is reported, never counted as a vote. The bank stays only if `T` beats `M`; copying one of the bank's scenes counts against it.
- **Stopped early, 2026-12-24:** after all five arms of `faca` and `A` and `H` of `lamen`. Every piece, whatever the arm, had the same look: a spaced capital label on top, a title with an italic or coloured half, a paragraph of specifications, a row of data over a hairline. The external skill forbids most of that in words and produced it too; the same signature was then found in the three pieces that won the previous round. Instructions did not beat the habit, so a vote between these pieces would have measured nothing. No winner is declared; `faca` and `lamen` become development material.
- **Correction, 2026-12-24:** the logs of both `X` runs show that `frontend-design` was never opened; the agent opened our own image skill. The two sentences above about the external skill are therefore wrong: those runs show non-activation, not that its instructions fail. No valid comparison with an external skill exists yet; the next one must check in the log that the skill was opened before its piece is counted.

## V7, second round: the habit is measured

Written on 2026-12-24, before any piece of this round was seen.

- **Change:** `arte.py ver` now reports the signature as a finding (label, split title, dotted data, hairlines) and counts the words in the frame. The bodies say that the warning asks for another composition, not for a change of case or colour.
- **Briefs:** `ouvido` (written before, no piece of it seen), and two new ones, `queijo` (premium product) and `salao` (software launch, three pieces).
- **Arms, one run each:** `A` no skills; `H` last round's winner; `W` new bodies and the check, no bank; `V` is `W` plus the bank.
- **Reading:** as above. The bank stays only if `V` beats `W`. The signature is also counted in every piece; removing it is a means, and the operator's vote decides whether the piece got better.
- **Votes, 2026-12-24, blind:** `ouvido` W ("B, C and D are good", the title of the chosen one weak), `queijo` H, `salao` W. W 2, H 1, V 0, no skills 0. **The bank leaves the bodies**, by the rule above; it stays as an optional command until a round where its picture is really seen. Means of the three briefs: no skills 240 s / $0.99, H 316 / 1.20, W 345 / 1.18, V 465 / 1.43.
- **What the check is worth:** the chosen `queijo` carries every habit the check complains about (spaced labels, split title, a row of data between hairlines). The signs are not what makes a piece lose, so `arte.py ver` now asks about them instead of failing the piece.

## Phase 2: where the sameness comes from

- **Text-only probe, 2026-12-24:** four new briefs, three instructions, four fresh runs each, 48 ideas. The maker of the test grouped them by main scene with the labels hidden and saved the grouping before opening the key. Distinct scenes out of 16: no instruction 7, our current scene step 5, ten ideas then ten bolder ones starting from one ordinary person 13. Our own step narrowed the ideas. One reader did the grouping, quality was not judged, and on one brief the new instruction still repeated a scene four times.
- **Registered before any piece:** three unseen briefs (`conta`, `cesta`, `gota`), one run each: `A` no skills, `N0` the current library, `I` the same with only the scene step of `graphic-design-production` rewritten. The operator picks, blind, the best or none, and says whether they would publish it. `I` enters if it wins at least two of three against `N0`, or if `N0` wins none and at least one `I` piece is called publishable. Different but worse means out. The log must show the skill was opened, or the run does not count for its arm.
- **The bank was never seen, 2026-12-24:** in all seven logged runs that called `arte.py repertorio` the agent read its text and never opened the picture. Whatever the second V7 round says about the bank is about a text card, not a visual reference. The command now returns two contrasting cards and puts the picture first; in three fresh scene-only sessions per version the picture was opened 0 of 3 times before and 3 of 3 after. That is exposure, not benefit: whether seeing it improves a piece is still untested. The running round uses frozen copies and is not affected. `run_bench.py` now records `repertoire: called, seen` for every run.
- **Void before any vote, 2026-12-24:** the three `I` runs opened `social-content-production` (the briefs say Instagram) and the rewritten step was only in `graphic-design-production`, so `I` received the same text as `N0`. Nobody had looked at or voted on the pieces. The step was added to both skills (`I2`, otherwise identical to `I`) and only that arm runs again; `A` and `N0` stand. The rule above applies to `I2`, and a run counts only if its log shows the written lists of ideas.
- **`I3`:** the first `I2` run read the step and wrote no ideas, so it did not count. The step now asks for a file, `ideias.md`, and is otherwise the same. `I3` takes the place of `I` in the vote.
- **Votes, 2026-12-24, blind:** `conta` N0, `cesta` N0, `gota` I3; the operator would publish all three winners. N0 2, I3 1, no skills 0. **The twenty-idea step does not enter**, by the rule above. More distinct scenes on paper did not become better pieces more often. Means: no skills 147 s / $0.60, N0 337 / 1.06, I3 297 / 1.11. The brands are invented, so this is willingness to publish, not a published piece.
- **Limit:** `N0` is the library before the bank left the bodies. The current bodies equal it minus that call and the new wording about habit signs; they have not been voted on in this exact form.
