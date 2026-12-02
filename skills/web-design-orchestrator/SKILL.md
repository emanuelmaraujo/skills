---
name: web-design-orchestrator
description: "Use for a multi-step web build requiring coordinated art direction, research, design system, implementation, motion/3D and independent QA; not for narrow one-component fixes."
---

# web-design-orchestrator

Coordinate specialized frontend, design, motion, and verification skills so the shipped interface has **both studio-grade aesthetic craft and production engineering rigor** — without burying small tasks in ceremony or letting technical checklists substitute for art direction.

## Surface Modes & Calibration

Classify the surface by what the visitor's success looks like (not by product category alone) before routing specialists:

| Surface Mode | Examples | Where Excellence Lives |
| --- | --- | --- |
| **Persuade** | Landing pages, launches, pricing, campaigns | Bold point of view, narrative rhythm, strong visual assets, clear primary action |
| **Operate** | Dashboards, SaaS tools, admin panels, editors | Scanability, operational speed, density discipline, refined controls, keyboard & state clarity |
| **Read** | Docs, articles, changelogs, knowledge bases | Typographic legibility, calm measure, effortless navigation and comprehension |
| **Experience** | Portfolios, showcases, interactive storytelling | Artifact leads from viewport 1; expressive motion/3D/editorial composition; chrome recedes |

Calibrate three optional design dials to fit the surface and brand: **expressiveness/variance** (minimal/centered → asymmetric/editorial), **motion richness** (quiet functional feedback → choreographed storytelling), and **density** (spacious → compact operational).

## Workflow

1. **Ground in the real project & scope.** Inspect repo rules, existing design tokens/assets, business goal, audience, brand constraints, security/accessibility obligations, and whether this is a **refinement** (preserves existing identity and patterns) or an **authorized redesign / greenfield build** (replaces discarded look rather than polishing it).
2. **Route proportionally.** Select *only* the specialists the task genuinely needs:
   - Open direction or greenfield flagship → `web-reference-researcher` / `product-art-direction` (and optional visual concepting via image generation or prototypes) → `design-system-architect` → builder (`premium-landing-builder` or `premium-dashboard-builder`) → optional `web-motion-engineer` / `web-3d-experience-builder` → `frontend-visual-qa` (+ `web-accessibility-audit`, `web-performance-engineer`, `web-security-review` as risk warrants).
   - Targeted feature or incremental upgrade → load only the directly relevant builder/specialist; skip heavy discovery rituals.
3. **One owner per decision.** `product-art-direction` owns visual philosophy and brand adaptation; `design-system-architect` owns semantic tokens and reusable primitives; the builder owns implementation; `web-motion-engineer` / `web-3d-experience-builder` own interaction choreography and 3D craft; `frontend-visual-qa` owns rendered visual critique and regression evidence; a11y/perf/security own their specialist domains.
4. **Evidence-backed handoffs.** Require concrete artifacts (rendered screenshots at desktop + mobile, live state evidence, verified constraints, limitations) rather than agent self-report. Reconcile aesthetic ambition and engineering constraints early — never defer accessibility, security, or real data realities to the end.
5. **Stop on real blockers.** Escalate missing approvals, unlicensed assets, or trust-boundary conflicts rather than guessing. Never grant subagents authority to merge, deploy, or run production writes.

## Deliverables

Deliver the execution plan, surface mode & routing rationale, consolidated creative and technical decisions, rendered verification evidence, and unresolved gaps. For formal project delivery rules and reporting structure, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** building or redesigning a complete responsive web product, marketing site, or multi-surface web app.
- **Do not use for:** fixing a single CSS margin or one isolated component bug.
- Load [worked scenario](references/worked-scenario.md) only when a concrete multi-skill handoff example is useful.
