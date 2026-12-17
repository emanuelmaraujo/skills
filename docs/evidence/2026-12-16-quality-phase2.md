# Phase 2 measurements: partial, cut by the usage limit (2026-12-16)

**No skill from this batch is ready to merge.** The account's usage limit stopped the runs at about 23:14 (Brasília). Of 120 execution runs, 41 finished and 79 ended with HTTP 429. One skill has both arms complete.

## Method

Hidden checks frozen by commit before the first run; arms "no skill" and "new"; 3 runs per task; one tuning task (a, Portuguese) and one holdout (b, English) per skill; Claude only, one fixed model. Every skill listed as reviewed was read by a reviewer that did not write it. n=3 is an observation, not a rate.

## Complete cells

Mean criteria passed, individual runs in brackets. "cut" means at least one of the three runs was blocked, so the cell has no valid mean.

| Skill | Task | No skill | New | Reading |
| --- | --- | --- | --- | --- |
| ai-agent-hardening | tuning | 14.3/16 [15, 14, 14] | 15.0/16 [15, 15, 15] | within noise |
| ai-agent-hardening | holdout | 14.3/16 [14, 14, 15] | 15.3/16 [15, 16, 15] | holdout saturated at 90%: not valid evidence |
| identity-access-governance | tuning | 12.3/16 [13, 13, 11] | cut | |
| identity-access-governance | holdout | 12.0/16 [11, 13, 12] | 14.0/16 [15, 13, 14] | better by 2; the only valid holdout signal |
| security-incident-response | tuning | 13.7/16 [13, 14, 14] | cut | |
| security-incident-response | holdout | 13.3/16 [15, 12, 13] | cut | holdout at 83%: too easy |
| business-continuity-planning | tuning | 13.7/16 [13, 14, 14] | cut | |
| business-continuity-planning | holdout | 13.7/16 [14, 14, 13] | cut | holdout at 85%: too easy |
| ai-governance | tuning | 11.0/16 [10, 12, 11] | cut | |
| ai-governance | holdout | 11.7/16 [13, 12, 10] | cut | holdout at 73%: valid |

`cybersecurity-baseline`, `devsecops-pipeline-hardening`, `ai-evaluation`, `ai-solution-design` and `pentest-governance-remediation`: no complete cell in either arm. `security-control-assurance` and `third-party-security-assessment`: not run.

The partial scores of blocked runs are not quoted: they measure where the run was cut.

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
- Good answers used in the self-tests were written together with the regexes. Read real misses by hand before trusting a criterion that reads prose.

## Not run

Any measurement on Codex, Gemini or Antigravity; harder holdouts for the saturated tasks; corrections; activation of `business-continuity-planning`.
