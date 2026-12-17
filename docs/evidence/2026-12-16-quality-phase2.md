# Phase 2 measurements (2026-12-16 and 2026-12-17)

**Two skills pass the decision rule: `identity-access-governance` and `ai-governance`.** The other ten stay on `quality/phase2a`.

The account's usage limit stopped the first batch at about 23:14 (Brasília) on 2026-12-16: of 120 execution runs, 41 finished and 79 ended with HTTP 429. Nine more runs, one at a time, completed the two skills on 2026-12-17. The rule was committed before those nine runs: a gain is more than 1 criterion of mean on the holdout, with no worsening on the tuning task.

## Method

Hidden checks frozen by commit before the first run; arms "no skill" and "new"; 3 runs per task; one tuning task (a, Portuguese) and one holdout (b, English) per skill; Claude only, one fixed model. Every skill listed as reviewed was read by a reviewer that did not write it. n=3 is an observation, not a rate.

## Complete cells

Mean criteria passed, individual runs in brackets. "cut" means at least one of the three runs was blocked, so the cell has no valid mean.

| Skill | Task | No skill | New | Reading |
| --- | --- | --- | --- | --- |
| ai-agent-hardening | tuning | 14.3/16 [15, 14, 14] | 15.0/16 [15, 15, 15] | within noise |
| ai-agent-hardening | holdout | 14.3/16 [14, 14, 15] | 15.3/16 [15, 16, 15] | holdout saturated at 90%: not valid evidence |
| identity-access-governance | tuning | 12.3/16 [13, 13, 11] | 12.7/16 [12, 13, 13] | within noise |
| identity-access-governance | holdout | 12.0/16 [11, 13, 12] | 14.0/16 [15, 13, 14] | **gain**: +2.0 on a valid holdout (75%) |
| security-incident-response | tuning | 13.7/16 [13, 14, 14] | cut | |
| security-incident-response | holdout | 13.3/16 [15, 12, 13] | cut | holdout at 83%: too easy |
| business-continuity-planning | tuning | 13.7/16 [13, 14, 14] | cut | |
| business-continuity-planning | holdout | 13.7/16 [14, 14, 13] | cut | holdout at 85%: too easy |
| ai-governance | tuning | 11.0/16 [10, 12, 11] | 10.7/16 [10, 11, 11] | within noise, slightly lower |
| ai-governance | holdout | 11.7/16 [13, 12, 10] | 13.7/16 [14, 13, 14] | **gain**: +2.0 on a valid holdout (73%) |

`cybersecurity-baseline`, `devsecops-pipeline-hardening`, `ai-evaluation`, `ai-solution-design` and `pentest-governance-remediation`: no complete cell in either arm. `security-control-assurance` and `third-party-security-assessment`: not run.

The partial scores of blocked runs are not quoted: they measure where the run was cut.

### Limits of the two gains

- Both gains are on one holdout task each, in English, with n=3. On the tuning tasks, in Portuguese, neither skill moved the score by more than noise.
- The two arms ran hours apart, with the same checks, model alias and skill text.
- Access: "result checked after the change" was missed in 5 of 6 runs without the skill and in none of 6 with it. "A way back if the job stops" was missed in all 12 runs.
- AI governance: "measurable stop trigger" was missed in all 12 runs, and "harmful uses held and rated high" in all 6 tuning runs. They read prose or labels and were not checked by hand, so they may be defects of the check. Both arms missed them equally, so they do not explain the difference.

## Second round, 2026-12-17 (standing authorisation)

Claude only, one fixed model, n=3 per cell, one run at a time, checks frozen by commit before the first run. Holdout `c` is the single harder holdout allowed per skill.

| Skill | Holdout without | Harder holdout without | Holdout with | Result | Spend (US$) |
| --- | --- | --- | --- | --- | --- |
| cybersecurity-baseline | 12.67/16 [12, 13, 13] 79% | not needed | 13.00/16 [14, 13, 12] | no gain (+0.33) | 2.72 |
| security-incident-response | 83% (first round) | 14.33/16 [14, 14, 15] 90% | not run | not measurable | 0.87 |
| business-continuity-planning | 85% (first round) | 14.67/16 [16, 14, 14] 92% | not run | not measurable | 2.86 |
| ai-agent-hardening | 90% (first round) | 15.33/16 [15, 16, 15] 96% | not run | not measurable | 1.00 |
| devsecops-pipeline-hardening | 13.33/15 [13, 14, 13] 89% | 13.00/16 [13, 13, 13] 81% | not run | not measurable, 0.2 criterion above the line | 1.90 |
| ai-evaluation | 11.00/16 [9, 13, 11] 69% | not needed | 11.67/16 [13, 11, 11] | no gain (+0.67); tuning incomplete, skill cap reached | 4.07 |
| ai-solution-design | 16.00/16 [16, 16, 16] 100% | 10.00/16 [9, 9, 12] 62% | [9, 9], third run not started | incomplete, skill cap reached; only 16/16 in the third run would have been a gain | 3.46 |
| pentest-governance-remediation | 12.67/16 [13, 13, 12] 79% | not needed | **13.33/16 [14, 13, 13]** corrected (frozen check: 10.67 [6, 13, 13]) | no gain (+0.67 corrected; -2.0 frozen) | 1.90 |
| security-control-assurance, third-party-security-assessment | not run | | | not measured: US$ 1.22 left, less than one comparison costs | 0 |

Total: US$ 18.78 of 20 for the measurement runs, as reported by the runner. The five agents that wrote the harder holdouts cost about US$ 8.09 more, estimated from their token counts at the published rates of the model they ran on (cache writes priced at 1.25 times input), so the round cost about US$ 26.87. The orchestrating session is not in either figure.

Timing: every run of this round finished between 09:29 and 12:17 (local time, UTC-3). Incident ran 09:52-09:58, pentest 11:56-12:17. Each run copies the skills from this branch's checkout into its own workspace and reads no installed skill (`--setting-sources project,local`), so a later change to `D:\Dev\skills` could not reach them. No skill gained, so nothing from this round goes to main.

- **Change made during the round, after ai-evaluation:** the tuning task is skipped when the holdout shows no gain, because it cannot change the decision. Baseline had already been stopped at that point for the same reason. So "worse on tuning" was not tested for these skills.
- **ai-evaluation, tuning without the skill:** 7.67/14 [8, 8, 7]. The arm with the skill was not run.
- **ai-evaluation, doubt about the check:** `same_fresh_cases_only` accepts only n = 81 or 77 and failed in 3 of 3 runs with the skill and 0 of 3 without. The runs with the skill reported the rate over 93 or 89 cases, leaked examples removed and unanswered questions counted as failures, which looks defensible. `unanswered_counted_in_rate` failed in all six runs for a related reason. The frozen score stands; accepting those denominators after seeing the answers would be choosing the rule by its result. A new measurement needs a corrected check, frozen first.
- **Same defect, other runs:** every workspace still on disk from 16/12 12:00 to 17/12 12:30 (173 runs, every task) was rescored on a copy with identifiers reduced to the bare code. Only two scores changed: this one, and a pentest run without the skill on 16/12 at 23:14 (8 to 12), which was cut by the usage limit and never entered a mean. The runs without the skill behind the two merged gains (access, AI governance) did not change. This tests one kind of misreading only; the other two doubts below remain.
- **pentest, defect in the check:** the 6/16 is an artefact. The check only finds a row when the identifier is alone in the cell (`P-1`); that run wrote `P-1 partner-portal: ...`, which the prompt allows. Rescored on a copy with short identifiers it gets 14/16, which makes the mean 13.33 (+0.67): still no gain. The frozen score stays in the table.
- **ai-solution-design:** four criteria failed in all five runs of the harder holdout (`ready_steps_use_a_model_in_february`, `approval_before_only_where_needed`, `smallest_model_that_is_good_enough`, `narrow_access_is_the_right_one`). They need whole sets to be exactly right and were not checked by hand, so they may be too strict.
- The harder holdouts were written by agents that did not open the skills. They tested fairness only with their own sample answers.

## Defect found in the harness

The runner recorded a run cut by the provider as `observed` and scored the half-written workspace, so a usage limit looked like a collapse in quality. `run_agents.py` now marks it `blocked-api` and leaves it out of the mean (`tests/test_blocked_runs.py`). Rechecked with the new rule: none of the 26 pilot and activation logs still in the work folder was blocked.

## Activation

Three runs per case with the Phase 1 descriptions, staged library:

| Case | Right skill | Note |
| --- | --- | --- |
| sel-icons, sel-graphic, sel-brand-recognition | 3/3 each | |
| sel-diagram | 1/3 with an empty folder, 3/3 with a small fixture | the empty workspace was the cause |
| sel-canvas-dpr, sel-browser-token, near-object-access | 0/3 each, also with fixtures | the agent solved the task without opening any skill; no wrong skill was opened |

This refutes, for the last three, the Phase 1 explanation that the empty workspace caused the miss.

## Disclosures

- Ten of the twelve task authors saw the published version of the skill they were testing, most of them before reading the rule against it: access, incident, baseline, AI governance, pipeline, pentest, AI design, supplier, assurance and agent hardening. The criteria were written from the fixtures, but independence is weaker than planned.
- The authors of `cybersecurity-baseline` and `pentest-governance-remediation` saw activation prompts of their own skill.
- Both merged skills are in the first group: their task authors had seen the old version, not the new one.
- Good answers used in the self-tests were written together with the regexes. Read real misses by hand before trusting a criterion that reads prose.

## Not run

Any measurement on Codex, Gemini or Antigravity; corrections; activation of `business-continuity-planning`.
