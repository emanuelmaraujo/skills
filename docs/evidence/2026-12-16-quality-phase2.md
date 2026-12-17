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

Any measurement on Codex, Gemini or Antigravity; harder holdouts for the saturated tasks; corrections; activation of `business-continuity-planning`.
