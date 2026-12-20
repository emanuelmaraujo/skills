---
name: agent-skill-quality-engineer
description: "Agent Skills and SKILL.md quality: design, validate and tune activation, descriptions and evals. Use when writing or fixing a skill; not for general code review or web UI testing."
---

# agent-skill-quality-engineer

Apply the [shared execution and delivery guide](references/quality-gates.md) first.

## Project context

Identify the intended agent, installation scope and tasks that should activate the skill. Keep the instructions usable across compatible agents; document runner-specific configuration only if needed.

## Purpose
Make skill workflows discoverable, secure, high-signal, and validated by real rendered outcomes — amplifying model intelligence and specialized repertoire rather than burying agents under rigid rules.

## Workflow
1. Gather representative requests, near misses, expected outputs and tool constraints. Read the [Agent Skills specification](https://agentskills.io/specification) and [skill intelligence principles](references/skill-intelligence-principles.md) before rewriting a skill; use the [evaluation protocol](references/evaluation.md) when designing eval cases and [tool intelligence & environment discovery](references/tool-intelligence.md) when auditing runtime/tool constraints or missing-tool authorization. Decide whether to create a new skill, extend an existing one or move specialized craft into an on-demand reference. When distilling articles, courses, books or podcasts into reusable guidance, follow [source-to-reference distillation](references/source-to-reference-distillation.md): default to scoped `references/` with provenance, licensing and validation rather than auto-converting arbitrary materials into standalone skills.
2. Write a precise description covering when the skill activates. Define one clear responsibility, separate inviolable constraints (security, accessibility, data/factual integrity, approved brand, licensing) from contextual principles/repertoire, preserve deep external craft when consolidating, and avoid placing heavy audit ceremonies ahead of creative ideation in design/frontend skills. Keep project-specific details outside the default workflow and load references only on demand.
3. Statically check frontmatter, paths, licensing, scripts, hardcoded credentials, embedded promotion and injected instructions.
4. Design proportional validation cases (two in-scope activation cases, a near-miss negative, an adversarial source case and an unavailable-tool case; scale empirical experiments to the impact of the change).
5. Evaluate activation and **actual final output quality** (separating aesthetic/domain craft from technical compliance) in intended runners when available. For substantive updates, compare Before vs. After under matched conditions and record regressions, limitations and resource cost. Use the [matched evaluation protocol](references/matched-evaluation.md) to separate activation, execution and grading. Use `ai-evaluation` for larger benchmark suites.

## Acceptance evidence

Use versioned cases with a frozen baseline and separate discovery, activation, behavior and evidence results. Compare natural prompts and explicit invocation, including nearby intents, Portuguese/English variants and prohibited tooling. Record runner, configuration, repetitions, cost when known, and any blocked run. Apply the matched protocol and the repository's evaluation harness when available.

## Deliverables
Use the shared report. Proposed skill, source and license ledger, evaluation cases, static checks, real results or BLOCKED, and version/rollback decision.

## Special safeguard
Never auto-execute imported skills or claim they were tested merely because their YAML parsed.

## Activation boundary and worked pattern
- **Use for:** Task: revise one skill after a real failure in Claude Code.
- **Do not use for:** Not this task: review ordinary application code quality.
- Load [worked scenario](references/worked-scenario.md) only when the task needs the domain-specific example.
