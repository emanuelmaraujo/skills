# Lean creative skills: blind votes, December 2026

One operator voted blind on pieces made from briefs the skills had not seen. One run per arm and brief, so every line is an observation, not a rate. A model judge agreed with the operator in 2 of 6 decided comparisons and is not used as proof here.

| Round | Briefs | Winner |
|---|---|---|
| Frozen V6.1 against V6 and no skill | 8 | V6.1 4 (cinema, moqueca, pitch, mangue), no skill 3 (sangue, feira, moringa), nobody 1 (cisterna), V6 0 |
| Lean (`E`) against V6.1 and no skill, no image model | 4 | lean 2 (biblioteca, onibus), no skill 2 (relojoeiro, adubo), V6.1 0 |
| Lean with clarity first (`G`) against no skill | 3 | `G` 2 (sementes, passe), no skill 1 (afiador) |
| Product film with the corrected 3D route (`F`) against no skill | 1 | `F` (tacho) |

| Copy: the current `commercial-copywriting` against a lean version and no skill | 1 | the current one (sorvete), with the remark that none was fully good |
| Fewer steps (`H`, the bodies now in `skills/` with `arte.py`) against a clean no skill | 3 | `H` 3 (costura, mutirao, cisco) |
| Copy: the current skill, a longer "desire first" version (`K`) and no skill | 2 | the current one 2 (marmita, danca), `K` 0 and dropped; on marmita the operator preferred the WhatsApp message and caption of no skill |

## Correction: some "no skill" runs were not clean

Found on 2026-12-24. The runners passed `--setting-sources project,local`, which does not keep the operator's own `~/.claude/CLAUDE.md` out, and that file points at the installed library. The logs show which no-skill runs opened a skill file there:

| Round | Runs that read a skill | Effect on the vote |
|---|---|---|
| V6.1 | cisterna, feira, moqueca, mangue | feira: "no skill" won after reading the carousel skill, so that defeat does not count as one against no skill. The skill arm won moqueca and mangue, and nobody won cisterna |
| Lean | onibus | the skill arm won anyway |
| Clarity | passe | the skill arm won anyway |

Other runs (among them afiador and tacho) called the library's discovery command or mentioned its path without opening a skill. The instructions were in the context of every arm, so the times below carry them too. The runners now exclude that file and `run_bench.py` prints `LEAKED` when a run asks for library files by absolute path.

## Time and estimated cost, mean per piece

| Round | No skill | V6.1 | Lean |
|---|---|---|---|
| Lean, 4 briefs | 172 s, US$ 0.75 | 488 s, US$ 2.14 | 333 s, US$ 1.57 |
| Clarity, 3 briefs | 164 s, US$ 0.72 | not run | 393 s, US$ 1.65 |
| Fewer steps, 3 briefs | 196 s, US$ 0.66 | not run | 256 s, US$ 1.14 |
| Film, 1 brief | 2248 s, US$ 5.04 | not run | 2897 s, US$ 4.85 |

## Shared guide ablation, outside the creative skills

Seven tasks with hidden checks over six skills, two runs each, same model on both sides and run at the same time. The copies differ only in `references/quality-gates.md` and its link.

| | Criteria passed | Mean time | Mean cost | Mean tokens |
|---|---|---|---|---|
| With the guide | 167 of 180 | 128 s | US$ 0.55 | 319k |
| Without it | 166 of 180 | 131 s | US$ 0.54 | 293k |

- The guide was read in at least 10 of the 14 runs that had it, unlike the creative runs (1 of 38).
- Removing it saved no time and about 3% of the cost, so it is not what makes these skills slow.
- Failed criteria about invented or guessed data (money, competency ids, owners, matching a person by name): 3 with the guide, 5 without. The guide has an explicit rule against inventing. This grouping was made after seeing the results and the difference may be chance.
- Decision: keep the guide in the skills outside the creative group. Two runs per task cannot show equivalence, only a large loss, and none appeared.

## What changed because of it

- The reason the operator gave for the lean defeats was clarity: the subject was not obvious (relojoeiro) and the prettiest carousel explained worse (adubo). The poster and carousel bodies now put what it is and what the reader gains ahead of wit.
- Bodies of `graphic-design-production`, `social-content-production`, `executive-presentation-design` and `commercial-image-production` were replaced by the lean ones: mandatory routes, gates, release records and a second reviewer left the default flow; one blind reading by a fresh agent stayed.
- Added on top of the arm that was voted on, and therefore not tested: brand and rights, missing or conflicting facts, permission to publish, existing slide templates, and optional links to references the arm did not carry.

## Limits

- `G` was the only arm allowed an image model, and it delivered a generated photograph in one piece (sementes). That win does not separate the rule from the photograph, and the label on the picture weakened the blinding.
- The lean deck was slower than V6.1 on its brief (454 s against 323 s).
- In the latest round the skills took 1.3 times the time and 1.7 times the money of no skill, down from 2.4 and 2.3 on other briefs. The no-skill runs of that round had the operator's own instructions excluded and the `H` runs did not, and the briefs differ, so the ratios are not strictly comparable.
- Decks were checked in the library's own preview. PowerPoint: BLOCKED, not installed here.
- Codex and Antigravity: SKIP in the lean rounds, at the operator's request.
