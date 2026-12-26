---
name: growth-experiment-designer
description: "A/B tests and experiments: design, randomization, sample planning, guardrails and statistical decision rules. Use when planning a test; not for a general usability review."
---

# growth-experiment-designer

Apply the [shared execution and delivery guide](references/quality-gates.md) first.

## Project context

Identify the decision, eligible population and assignment unit. Adapt the experiment to the channel, traffic and risk of interference.

## Purpose
Measure causal impact with predeclared hypotheses and fair comparisons.

## Workflow
1. Record user problem, observation, segment, primary outcome, baseline and realistic traffic.
2. Pre-register hypothesis, unit of randomization, expected effect, duration, guardrails and stopping rules.
3. Plan sticky variant assignment, exposure events and exclusions; validate both variants and data consistency.
4. Evaluate with real closed-window data, checking sample-ratio mismatch, uncertainty and harms. Offer alternatives if traffic is insufficient.

For multi-tenant products, keep merchant acquisition separate from consumer activity. Link exposure, qualified inquiry, attended demo and first successful operation with an explicit attribution window. Record missing and zero separately. Treat blind creative votes as preference data. To measure uplift, isolate a single change, deduplicate at the assignment unit and predefine how to handle insufficient traffic.

## Acceptance evidence

Specify the minimum detectable effect, statistical power or decision model and planned handling of early stopping. Compare assigned and exposed samples separately. If exposure or allocation fails an agreed check, pause the decision and identify the data that must be recollected.

## Deliverables
Use the shared report. Experiment design, sample assumptions, event specifications, guardrails, quality checks, analysis and go/no-go evidence.

## Special safeguard
No fabricated lift or premature stopping based on a temporary significant result.

## Activation boundary and worked pattern
- **Use for:** Task: determine whether CTA A beats CTA B with limited traffic.
- **Do not use for:** Not this task: list visual problems in a landing page.
- Load [worked scenario](references/worked-scenario.md) only when the task needs the domain-specific example.
