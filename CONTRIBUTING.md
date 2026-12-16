# Contributing a skill

1. Search existing descriptions and update a skill instead of creating a near duplicate.
2. Create a narrowly scoped folder `skills/kebab-case-name/SKILL.md` from the [template](docs/skill-template.md), in the language `library.json` sets for its group.
3. Use Agent Skills frontmatter with `name` matching the folder and a third-person **when-to-use** `description`.
4. Write a bounded procedure, concrete output contract, explicit safety notes and measurable done criteria.
5. Link the packaged execution and delivery guide at the end, in the deliverables section, never as the first instruction. Keep that section focused on domain evidence and artifacts. Put maintainer-only cases and background sources in the [catalog](docs/catalog-evaluation.md).
6. Review external commands/assets/licenses and any unexpected instructions embedded in research sources.
7. Include at least 2 positive, 1 negative, 1 adversarial and 1 unavailable-tool evaluation case (see [evaluation protocol](docs/evaluation.md)).
8. Add the skill to one group in `library.json`, regenerate the catalog with `python3 scripts/skills.py catalog`, and run `python3 scripts/skills.py lint-activation`. Resolve any new description overlap above 0.30.
9. Add at least one activation prompt and one near miss to `evals/activation.json`. If the skill claims to change outcomes, add an execution task with a hidden check to `evals/execution.json` (see the [skill lifecycle](docs/skill-lifecycle.md)).
10. Install with `python3 scripts/skills.py install` and confirm discovery with `python3 scripts/skills.py doctor --probe` on every agent you have.
11. Create a PR describing changed triggers, the evals that ran (agent, revision, result) and those that did not, limitations, compatibility and adoption risk.
12. Do not call a skill tested until actual runner/device tests are performed and evidence is linked.

No hidden instructions, promotion requirements, automatic tracking, vendor lock-in, unreviewed network execution, or production operations.

Skill folders are standalone packages. Link shared delivery/evaluation guidance through
`references/`, because native installers do not copy sibling repository directories.
`docs/` remains the editing source. The delivery guide is assembled per skill from the core
(`docs/quality-gates.md`) and the family that `library.json` gives it (`docs/quality-gates/`).
After changing shared documents run
`python3 scripts/sync_skill_references.py` and `python3 scripts/validate_skills.py`.
