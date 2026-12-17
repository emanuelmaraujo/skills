# Quality uplift, Phase 2 pilot: two skills

Skills: `information-security-risk-management` and `vulnerability-triage-remediation`. Claude only, one fixed model, n=3 per cell, no MCP servers and no user settings. These are observations, not rates. Dates: 2026-12-16.

## Method

1. Hidden-check tasks were written first and run without any skill. The first vulnerability tasks were perfect without it, so they were hardened; one was replaced.
2. The new texts were written by two authors who were told not to open the evals. Two other reviewers checked the texts and the official sources (9 and 13 findings, all addressed).
3. The first version was measured, diagnosed and corrected (v2), so `risk-register`, `risk-interview` and `vuln-triage` count as development tasks. `risk-thread` was written and frozen before the correction and is the fresh holdout. `vuln-bare` did not guide the correction.
4. A fifth agent checked the corrections (11 findings, all addressed). **Those last edits are not measured.**

## Result (criteria met, mean of 3)

| Task | Role | No skill | Old skill | New v1 | New v2 |
| --- | --- | --- | --- | --- | --- |
| risk-register (21) | development | 16.0 | 16.3 | 17.7 | **18.0** |
| risk-interview (19) | development | 14.3 | 16.3 | 12.7 | **17.7** |
| vuln-triage (23) | development | 22.3 | 21.7 | 21.0 | **23.0** |
| vuln-bare (12) | holdout | **12.0** | 10.7 | 11.7 | 11.7 |
| risk-thread (16) | fresh holdout | 15.3 | 15.0 | not run | 15.7 |

- **The gain appears only in the tasks that guided the correction.** On the two holdouts the new text ties with no skill. Both are close to the ceiling, so they cannot show a gain; they also do not confirm one.
- **The old vulnerability skill did not beat having no skill.** With it, 3 of 3 runs on `vuln-bare` left out the search for compromise on a host exposed to a critical flaw. The new text brings it back.
- **Version 1 made `risk-interview` worse.** It asked for range, basis and confidence everywhere, and the agent put that prose into table cells, which broke the file. One run also delivered an empty table; that came from the agent's own last command, not from an instruction. Version 2 says the requested format prevails.
- **Version 1 lowered a probable exploitation (EPSS 0.92, exposed, critical) to the second priority** in 2 of 3 runs, because its top band required confirmed exploitation. Version 2 fixes the band.
- **References are often not opened.** In v2: 0 of 3 runs on `risk-interview`, 1 of 3 on `risk-thread` and `vuln-bare`, 2 of 3 on `vuln-triage`, 3 of 3 on `risk-register`. What decides the result has to be in the body.
- **Cost.** A run with v2 cost about 1.6 to 2.4 times a run without a skill, depending on the task (US$ 0.24–0.38 against 0.10–0.24).

## Changes to the checks after seeing results

Wrong negatives were fixed and the rule applied to every arm by rescoring the saved deliveries: hyphenated "false-positive", owners named by role, a percentage scale over 12 months, and an acceptance cut back to the allowed 12 months. Two criteria still do not separate anything: `weakness_rewritten_as_scenario` fails in every arm (asking the owner to rewrite may be the better answer) and `committee_gets_recommendations` counts words.

## Spend

US$ 15.18 of the US$ 40 Phase 2 cap, as reported by the runner. Writers and reviewers ran as subagents and are not in that figure.

## Not run

- SKIP: repetition on other agents, until the pattern is approved; activation, because neither description changed.
- Not covered by any task: exceptions over time, closure, recurrence, indicators, treatment comparison with money. No effect is claimed there.
- BLOCKED: full text of ISO 31000 and ISO/IEC 27005 (paid); no content is attributed to them.
