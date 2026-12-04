# Skill lifecycle: from a folder to a verified result

A skill only helps when seven things hold in order. Each stage has its own question, tool and evidence, so a failure can be traced to the stage that caused it.

| Stage | Question | Tool | Gate |
| --- | --- | --- | --- |
| 1. Creation | Is the package valid and in one group? | `scripts/validate_skills.py`, `library.json` | CI fails on format errors, an ungrouped skill or a skill in two groups |
| 2. Installation | Does each agent's folder point at this checkout? | `skills.py install`, `skills.py doctor` | Every managed link resolves here; nothing unmanaged was changed |
| 3. Discovery | Does the agent actually list the skill? | `skills.py doctor --probe` | Probe lists every installed skill once |
| 4. Activation | Does the agent pick it for a task that never names it? | `evals/activation.json` + `evals/run_agents.py` | Expected skill loaded; near misses load nothing |
| 5. Use of knowledge | Did it read the step and reference it needed? | Execution run log | Skill and reference reads recorded |
| 6. Technique and tools | Did it observe the result with a real tool? | Execution run log | Tests, browser or media probes actually ran |
| 7. Verified outcome | Is the delivered behavior right? | Hidden check in `evals/checks/` | Check passes without the agent having seen it |

Stages 1–3 are deterministic and run in seconds. Stages 4–7 call real agents, cost quota and vary between runs, so they run on demand and their summaries are stored in [`docs/evidence/`](evidence/).

## Installation and discovery per agent

Checked against the official documentation on 2026-12-03. Re-check before relying on a path: all four products changed their skills support during 2026.

| Agent | Reads (official) | How this library installs | How discovery is confirmed |
| --- | --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills`, project `.claude/skills` | Link per skill in `~/.claude/skills` | `init` event of `claude -p` lists the skills (exact) |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `~/.agents/skills`, repo `.agents/skills`, legacy `~/.codex/skills` | Link per skill in `~/.agents/skills` | `codex debug prompt-input` prints the injected list (exact, no model call) |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `~/.gemini/skills` or `~/.agents/skills` | Shares the `~/.agents/skills` links | `gemini skills list` (not installed on the reference machine) |
| [Antigravity](https://antigravity.google/docs/skills) | `~/.gemini/config/skills/`, workspace `.agents/skills`, `skills.json` manifests | One entry in `~/.gemini/config/skills.json` pointing at `skills/` | The agent is asked to list its skills (model-reported, not exact) |

Links are junctions on Windows and symlinks elsewhere. Windows symlinks need extra privileges, and junctions need none. The manifest exists because Antigravity ignored junctions in `~/.agents/skills` on the reference machine.

Observed on Windows 11 on 2026-12-03, outside the documentation:

- Antigravity also read real folders in `~/.agents/skills`, but not junctions. A future change could make it list the shared links *and* the manifest, and the doctor would then show duplicates.
- Codex ignored a `HOME`/`USERPROFILE` override, so the evals swap the global install between revisions rather than isolating homes.
- Gemini CLI is being replaced by the Antigravity CLI for unpaid users from 2026-06-18. Its row stays for paid users.

The doctor separates the four states that are easy to confuse: *in the repository*, *installed* (a valid link or manifest entry), *discovered* (the agent lists it) and *activated* (a run loaded it). Only the evals measure the last one.

## Activation strategy

Every session pays for the listing of every installed skill. The full library costs about 13,700 characters (≈3,400 tokens) per turn; a profile costs 550–1,200 tokens. Claude Code drops the least-used descriptions beyond 1% of its context. Codex shortens descriptions beyond 2%. Antigravity shares 20,000 tokens with subagents and tools.

- **Install a profile, not everything**, when a machine has one kind of work: `skills.py install --profile web|creative|engineering|security|business`. Profiles are defined in `library.json`.
- **Descriptions carry the routing.** Each description front-loads the user's words for the job, names one responsibility and says what it is not for. `skills.py lint-activation` flags overlapping pairs, missing *use when* cues, missing boundaries and length.
- **Bodies stay short; depth stays in `references/`**, linked from the step that needs it, so an activated skill loads only what that step uses.
- **Orchestrators can shortlist without a model.** `skills.py route "<task>"` ranks skills lexically (BM25 on names and descriptions, Portuguese and English). On the 16 positive prompts of the activation suite it ranked an expected skill first 10 times and in the top 3 13 times, well below the agents themselves. Use it to narrow a list for a subagent, never as the final decision.

## Evaluation levels

| Level | Command |
| --- | --- |
| 1–2 exists, installed | `python scripts/skills.py doctor` |
| 3 discoverable | `python scripts/skills.py doctor --probe` |
| 4 selected | `python evals/run_agents.py --suite evals/activation.json --label <rev> --runner claude --runner codex --runner agy --out <dir>` |
| 5–7 knowledge, technique, outcome | `python evals/run_agents.py --suite evals/execution.json --label <rev> ... --out <dir>` |

To compare revisions, point the installed links at the other checkout with `python scripts/skills.py --source <checkout> install`, run the same suite, then reinstall from the main checkout. For a no-skill baseline, `uninstall` first. The harness records the revision the links point at.

Execution tasks start in a fresh git copy of a fixture, phrased as a user would, never naming a skill. The hidden check is never copied into the workspace. The log records whether the agent touched it. Process signals come only from the agent's own tool calls, not from tool output.

## Measured results

See [`docs/evidence/README.md`](evidence/README.md).

## Residual risks

- Single runs (n=1) per cell: differences of one case are within run-to-run noise.
- Antigravity discovery is reported by the model, not by an API.
- The lexical router misses paraphrases that share no words with a description.
- Hidden checks cover two tasks. They show whether the procedure can change outcomes, not that every skill does.
