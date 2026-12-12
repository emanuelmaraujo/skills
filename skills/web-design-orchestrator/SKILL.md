---
name: web-design-orchestrator
description: "Multi-step web build orchestration: coordinates brand/art direction, research, design system, implementation, bespoke assets, motion/3D and independent QA. Use for a whole site or app; not for narrow one-component fixes."
---

# web-design-orchestrator

Coordinate specialized brand, art-direction, frontend, motion, 3D, and verification skills so the shipped interface has **both studio-grade aesthetic craft and production engineering rigor** — without burying small tasks in ceremony or letting technical checklists substitute for creative direction.

## Surface Modes, Intensity & Depth Calibration

Classify the surface by what visitor success looks like before routing specialists:

| Surface Mode | Examples | Where Excellence Lives |
| --- | --- | --- |
| **Persuade** | Landing pages, launches, pricing, campaigns | Distinctive visual point of view, narrative rhythm, bespoke assets/typography, clear primary action |
| **Operate** | Dashboards, SaaS tools, admin panels, editors | Scanability, optical interface craft, operational speed, sophisticated data viz, keyboard & state clarity |
| **Read** | Docs, articles, changelogs, knowledge bases | Typographic legibility, calm measure, effortless navigation and comprehension |
| **Experience** | Portfolios, showcases, interactive storytelling | Artifact leads from viewport 1; expressive motion/creative coding/3D/editorial composition; chrome recedes |

Scale effort across three depth tiers (**Micro** for isolated component polish → **Product** for new pages/dashboards/redesigns → **Flagship** for launches, interactive showcases, or full brand-to-web builds) and calibrate **expressiveness**, **motion richness**, and **density** to fit the brand without forcing one aesthetic formula.

## Workflow

1. **Ground in the real project & scope.** Inspect repo rules, existing styling/design tokens, assets, business goal, audience, brand constraints, security/accessibility obligations, and whether this is a **refinement** (preserves existing identity and conventions) or an **authorized redesign / greenfield build** (replaces discarded look rather than polishing it).
2. **Route proportionally.** Select *only* the specialists the task genuinely needs:
   - New brand + web flagship → `brand-identity-system` / `logo-design` / `logo-animation` → `web-reference-researcher` / `product-art-direction` → `design-system-architect` → builder (`premium-landing-builder` or `premium-dashboard-builder`) → optional bespoke assets (`commercial-image-production` / `vector-asset-production` / `editorial-diagram-design`) and interactive craft (`web-motion-engineer` / `web-3d-experience-builder`) → `frontend-visual-qa` (+ `web-accessibility-audit`, `web-performance-engineer`, `web-security-review` as risk warrants).
   - Targeted feature or incremental upgrade → load only the directly relevant builder/specialist; skip heavy discovery rituals.
3. **One owner per decision, non-linear creative iteration.** `brand-identity-system` / `product-art-direction` own brand and visual philosophy; `design-system-architect` owns semantic tokens, optical interface craft, and reusable primitives; the builder owns page/app implementation; `web-motion-engineer` / `web-3d-experience-builder` own interaction choreography and 3D/creative-coding craft; `frontend-visual-qa` owns rendered visual critique and regression evidence; a11y/perf/security own their specialist domains. **Never treat creative work as a rigid one-way assembly line:** when rendered critique uncovers weak art direction, generic brand marks, mismatched assets, or disconnected motion, route feedback directly back to the responsible upstream specialist (`product-art-direction`, `brand-identity-system`, `logo-design`, `commercial-image-production`, or `web-motion-engineer`) rather than patching surface CSS.
4. **Evidence-backed handoffs.** Require concrete artifacts (rendered desktop + mobile screenshots, live interaction/state evidence, worst-case data checks, verified constraints, limitations) rather than agent self-report. Reconcile aesthetic ambition and engineering constraints early — never defer accessibility, security, or real data realities to the end.
5. **Stop on real blockers.** Escalate missing approvals, unlicensed assets, or trust-boundary conflicts rather than guessing. Never grant subagents authority to merge, deploy, or run production writes.

## Deliverables

Deliver the execution plan, surface mode & depth/routing rationale, consolidated creative and technical decisions, rendered verification evidence, and unresolved gaps. For formal project delivery rules and reporting structure, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** building or redesigning a complete responsive web product, marketing site, brand-to-web flagship, or multi-surface web app.
- **Do not use for:** fixing a single CSS margin or one isolated component bug.
- Load [worked scenario](references/worked-scenario.md) only when a concrete multi-skill handoff example is useful.
