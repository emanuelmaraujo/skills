---
name: growth-experiment-designer
description: "Use for A/B test design, randomization, sample planning, guardrails and statistical decision rules; not for a general usability review."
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

## Deliverables
Use the shared report. Experiment design, sample assumptions, event specifications, guardrails, quality checks, analysis and go/no-go evidence.

## Special safeguard
No fabricated lift or premature stopping based on a temporary significant result.

## Activation boundary and worked pattern
- **Use for:** Task: determine whether CTA A beats CTA B with limited traffic.
- **Do not use for:** Not this task: list visual problems in a landing page.
- Load [worked scenario](references/worked-scenario.md) only when the task needs the domain-specific example.

## Experimentos em Reels orgânicos

Escolha público, objetivo, um CTA e uma variável de teste. Compare séries por objetivo, audiência, duração e janela após publicação. Alterne horários ou ordem ao testar ganchos. Compare taxas com denominadores explícitos e mantenha sinais comerciais e de atenção lado a lado. Trate distribuições não randomizadas como observacionais e preserve incerteza quando os números forem baixos.
