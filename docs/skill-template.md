# SKILL.md template

Taken from the internal skills that read best (IT management, 35–45 lines each). Copy the block, fill it in the language `library.json` sets for the group, and delete every comment. Target 35–60 lines; above that, move depth to `references/`.

````markdown
---
name: kebab-case-name
description: "<The user's words for the job>: <3–6 nouns it covers>. Use when <situation>; not for <the neighbouring job it gets confused with>."
---

# kebab-case-name

<!-- Role and point of view, two or three sentences: what this specialist protects and the mistake they are there to avoid. -->

## Application context

<!-- Questions that change the answer, asked or looked up before starting. Always: who decides, what exists already, size and criticality, and which laws, contracts or sector rules apply. Say what to assume when nobody answers. Never assume a country, sector, vendor or stack. -->

## Procedure

1. **<Decision or action>.** <Criterion, scale or threshold that settles it.> <What to do in the other case.> Use [<reference>](references/<file>.md) for <what it holds>.
<!-- 4–7 steps. Each one decides something or produces something. A step that would be true of any task ("be clear", "validate with stakeholders") is deleted. -->

## Limits that do not bend

- <What this skill never does, whoever asks, and where that request goes instead.>

## Deliverables

<!-- Artifacts with their fields, not adjectives. --> For verification and the final report, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary

- **Use for:** <requests, in the user's words>
- **Not for:** <near miss> (`neighbour-skill`), <near miss> (`neighbour-skill`)
````

Rules that the validator and the lint do not check:

- **Headings follow the group's language** (`## Deliverables` or `## Entregáveis`; the validator accepts both).
- **The guide comes last.** The first thing an agent reads is the domain, not the delivery protocol.
- **Knowledge, not process.** Each step carries something a capable generalist would get wrong: a scale, an order, a threshold, a trap, an anti-pattern.
- **Every reference is linked from the step that uses it**, with what it holds, so it is opened only when needed.
- **Capabilities, not products.** A tool appears only as one of several interchangeable examples. National and sector rules enter as a question in the context section or as an optional overlay reference.
- **Cite the edition and the official URL with the date you checked it**, in the reference file. Paraphrase; never reproduce a paid standard.
- **A worked example is generic and synthetic**, and shows a decision being made with its numbers.
