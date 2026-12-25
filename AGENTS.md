# Working on this library

Instructions for any agent or person changing this repository. The [skill lifecycle](docs/skill-lifecycle.md) explains the reasons and the evidence behind them.

## One source, many agents

- `skills/` is the only source of skill content. Never copy a skill into an agent folder. Install with `python scripts/skills.py install`, which links Claude Code, Codex and Gemini CLI, and adds a manifest entry for Antigravity.
- The installer touches only links that point into this repository and its own manifest entry. It never touches a real folder, a foreign link or another entry. Keep that rule in any change to `scripts/skills.py`.
- Agents (`agents/`) are installed separately with `python scripts/agents.py install`, under the same rule: it writes and removes only files carrying its own marker for this checkout. Installed agents run only when the user asks for them by name; the five read-only reviewers marked `workflow-authorized` may also run when an active product, flagship or high-risk workflow calls for independent review. See [agents/README.md](agents/README.md) for maturity and limits.
- After any install, rename or move, run `python scripts/skills.py doctor --probe` and read every agent's *discovered* line. Installed is not the same as discovered, and name-only discovery is not full description visibility (`degraded` flags budget overflow or dropped descriptions).
- Multi-skill workflows live declaratively in `workflows/*.json` and persist compaction-resilient state via `python scripts/workflows.py` (`.skills-workflow/ACTIVE.md` + `verify`). Run `python scripts/workflows.py validate` and `python scripts/skills.py lint-references` before merging.
- `library.json` assigns each skill to exactly one competency group and defines the install profiles. `README.md` between the catalog markers is generated: run `python scripts/skills.py catalog`, never edit it by hand.
- Shared guidance is edited in `docs/` and copied into each package with `python scripts/sync_skill_references.py`, because installers copy single skill folders. The delivery guide is a core plus one family (engineering, visual, analysis); `library.json` under `guide_families` says which one each skill carries. The script reports copies nothing links to; `--prune` deletes them.

## A skill is born with

1. A folder `skills/<name>/SKILL.md`, written from the [template](docs/skill-template.md) in its group's language, that passes `scripts/validate_skills.py`, and a group in `library.json`. Whatever the skill's language, the answer follows the language of the request.
2. A description that front-loads the user's words for the job, names one responsibility and states what it is not for. Run `python scripts/skills.py lint-activation` and resolve any new overlap above 0.30 before merging. Fix an alert in the description; widen the lint only for a proven false positive, with a test.
3. Progressive disclosure: the body holds the procedure; depth goes in `references/`, linked from the step that needs it.
4. Activation cases in `evals/activation.json`: at least one prompt that should select it without naming it, and one near miss that should not.
5. An execution task in `evals/execution.json` with a hidden check whenever the skill claims to change how work is done. Without one, do not claim it improves outcomes.
6. A note in the pull request saying what changed in triggers, which evals ran, on which agents, and what was not run.

Do not add a skill whose job an existing description already covers; sharpen that skill instead. Several near-duplicate packages cost listing budget in every session and split activation.

## Verify the delivered behavior

A change is done when its observable result is checked, not when it builds. Apply [quality gates](docs/quality-gates.md) to this repository too:

- Rendered work: capture at DPR 2–3, inspect 1:1 crops and check both light and dark backgrounds when the asset can appear on either.
- Motion and media: sample frames at every transition and measure audio. Leave listening and on-device reading to a person, and say so.
- Interaction: drive real pointer, touch and keyboard events.
- Backend: exercise the public entry point, including retries and duplicate events, and inspect the resulting state.
- Cross-project content: pin the revision and compare hashes.

## Evidence rules

- Report only what ran. Unrun checks are BLOCKED or SKIP, with the reason.
- Keep eval summaries in `docs/evidence/`. Raw agent logs stay out of git: they contain local paths.
- n=1 runs are observations, not rates. Say so wherever a number is quoted.
- No effectiveness badges, reach or engagement claims without measured data.

## Boundaries

Work on a branch. Do not push, merge, publish or change production without explicit approval. Do not commit secrets, `__pycache__` or local captures excluded by `.gitignore`.
