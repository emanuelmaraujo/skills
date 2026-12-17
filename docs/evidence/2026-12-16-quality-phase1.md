# Quality uplift, Phase 1: foundation

Date: 2026-12-16. Plan and decisions: [state file](../proposals/2026-12-quality-uplift.md). Machine: Windows 11, Claude Code 2.1.317, with the model fixed to control cost, so earlier activation numbers, taken on other settings, are not comparable.

## What changed

- **Guide by family.** A core plus engineering, visual or analysis parts, assembled per skill. The analysis guide asks for traceability, coherence, authority and a second reader, with no browser or viewport.
- **Descriptions.** 38 reworded: 23 for a missing boundary or when-cue, the rest shortened to pay for them.
- **Tooling.** `sync_skill_references.py` never writes on `--help` or unknown arguments, reports orphans and deletes them only with `--prune`. 11 stale orphan copies of `evaluation.md` removed. The validator and the doctor share that logic.
- **Standards.** [SKILL.md template](../skill-template.md), one language per group in `library.json`.
- **Evals.** 31 new activation cases. Security, AI and business had none of their own. Selection runs can now measure a checkout without touching the installed links (`--staged`) and stop at a spend limit (`--stop-at-usd`).

## Deterministic checks

| Measure | main | Phase 1 |
| --- | --- | --- |
| Listing | 19,095 chars | 19,094 chars |
| Skills with a lint alert | 27 | 2 (both in files reserved for another session's edits) |
| Of the 27: cleared by the lint rule / by new text / still open | — | 2 / 23 / 2 |
| Description pairs at 0.30 or more | 3 | 3 (the same, for Phase 5) |
| Offline tests | 134 | 152, 16 skipped |
| Guide words (engineering / visual / analysis) | 1,536 for all | 1,449 / 1,583 / 1,358 |

The rule accepts only exclusions: a cue such as "not for", "for X, use <neighbour>", or "not as ...". "use <skill>" alone still alerts, because it may name a companion. It cleared `premium-landing-builder` and `web-accessibility-audit`.

## Activation, Claude only

Only this checkout's skills, no MCP servers and no user settings. One run per case, so these are observations, not rates.

| Set | main's descriptions | Phase 1 |
| --- | --- | --- |
| All 80 cases | 73 | not run in full |
| 42 cases whose skill changed or that had missed | 38 | 36 |
| 2 new cases without a "before" | — | 2 |
| Wrong skill activated | 0 | 0 |

- **The two-case difference is not a proven regression, nor is it disproven.** `sel-canvas-dpr` and `near-object-access` passed on main and missed here. Repeated once more on each version, both missed on both: main 1 of 2, Phase 1 0 of 2, for each case.
- **All misses but one share a cause in the harness** (checked in the logs). The workspace is empty. When a prompt talks about existing code or an attachment, the agent searches for it, finds nothing and answers without choosing a skill. Phase 2 should give those cases a small fixture before their result is used. The exception is `sel-browser-token`: the agent answered the question directly, without loading a skill, on both versions.
- **No activation gain is claimed.** On main, 27 of the 29 new cases already selected the right skill. The weakness of those skills is content, not selection.
- Text that changed after the measured run: `logo-animation` and `cybersecurity-baseline` were rerun and passed. `vector-asset-production`, `editorial-diagram-design`, `graphic-design-production` and `product-art-direction` were not rerun in their final text; they are measured in Phase 2.

Spend reported by the agent: US$ 11.93 of the US$ 15 cap (pilot 0.17, before 7.24, after 4.03, repeats and final text 0.49).

## Independent review

An agent session that did not write the change reviewed the diff and proved seven findings, all fixed. The main ones: timed-out runs escaped the spend limit; the split had dropped the privacy and accessibility rows from engineering; `--prune` could delete a skill's own file that shared a name; the validator refused the Portuguese deliverables heading. A second reviewer, who wrote neither the change nor the fixes, then checked only those seven: five fixed, two partial (`--prune`, evidence numbers), plus seven new defects of medium or low severity. Six were fixed with tests. Not fixed: exclusions written with "e.g.", backticks or an article still alert in the lint, which errs on the safe side. The fixes from the second round were checked by tests only.

## Not run

- SKIP: activation on Antigravity (Claude only in this phase); execution evals (no body was rewritten); discovery probe (nothing was installed from this branch).
- BLOCKED: Codex and Gemini CLI, not found on this machine.
- Whether the new guide changes results is not measured.
