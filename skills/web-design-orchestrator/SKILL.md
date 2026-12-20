---
name: web-design-orchestrator
description: "Multi-step web app and site orchestration: routes art direction, research, design tokens, specialized builders, QA and independent review. Use for full sites, SaaS, educational or mobile-first apps; not for isolated CSS fixes."
---

# web-design-orchestrator

Coordinate specialized art-direction, design-system, builder, motion, and verification skills so the shipped web product has **both studio-grade aesthetic craft and production engineering rigor** — proportionally calibrated to task risk so micro fixes stay fast while full products never skip critical decisions or independent verification.

## Surface Modes, Product Types & Depth Tiers

Classify the surface and depth tier **before writing tokens or UI code**:

| Surface Mode | Product Types Covered | Default Builder | Companion Skills (When Applicable) |
| --- | --- | --- | --- |
| **Persuade** | Landing pages, product launches, pricing, marketing sites | `premium-landing-builder` | `product-art-direction`, `web-reference-researcher`, `web-conversion-ux` |
| **Operate** | Analytical dashboards, operational apps, SaaS workspaces, productivity tools, mobile-first web apps | `premium-dashboard-builder` | `product-art-direction`, `web-motion-engineer` |
| **Learn** | Educational apps, learning OS, interactive study/practice workspaces, flashcard/course apps | `premium-dashboard-builder` | `instructional-design`, `adaptive-learning-tutor`, `product-art-direction` |
| **Read** | Documentation portals, knowledge bases, editorial reading experiences, changelogs | `premium-landing-builder` (editorial/docs) or `premium-dashboard-builder` (searchable workspace) | `design-system-architect` |
| **Experience** | Portfolios, showcases, interactive storytelling, 3D product stages | `premium-landing-builder` | `web-motion-engineer`, `web-3d-experience-builder`, `product-art-direction` |

Choose one proportional depth tier (`workflows/web-product.json`):
- **Micro** (single CSS bug, isolated copy or 1-component fix): skip heavy orchestration and workflow state; apply the minimal fix and verify the changed spot.
- **Standard** (targeted feature or new view inside an existing design system): classify → surface builder → `frontend-visual-qa`.
- **Product** (complete web app, educational app, dashboard, SaaS workspace, or multi-route redesign): persist workflow state → `design-system-architect` → surface builder → `frontend-visual-qa` → independent review (`visual-critic`) → refine & re-verify.
- **Flagship** (greenfield launch, brand-to-web flagship, or high-risk authenticated app): persist workflow state → `web-reference-researcher` / `product-art-direction` → `design-system-architect` → surface builder (+ optional bespoke assets/motion/3D) → `frontend-visual-qa` + specialist audits (`web-accessibility-audit`, `web-performance-engineer`, `web-security-review`) → independent review (`visual-critic` + `independent-reviewer` if auth/data/money) → refine & final validate.

## Workflow

1. **Ground in the real project & initialize persistent state.** Inspect repo rules, existing design tokens, assets, auth/data constraints, and whether this is a **refinement** or **greenfield/redesign**. For **Product** and **Flagship** tiers, **persist the plan on disk before authoring tokens or UI code** using `scripts/workflows.py init --workflow web-product --tier <product|flagship> --surface <mode> --goal "<goal>"` (creating `.skills-workflow/ACTIVE.md` and JSON state) so required skills, references, decisions, and review gates survive context compaction, session restarts, and provider handoffs.
2. **Execute mandatory upstream skills progressively — never dump all design skills or references upfront.** Load only the skill(s) and **at most 1–2 essential references** for the current stage so context stays focused and responsive:
   - Load `product-art-direction` (and `web-reference-researcher` when benchmarks clarify direction) **only** when visual direction is open (`Flagship` or greenfield without an approved design system).
   - Never create or overhaul CSS variables, typography scales, themes, or core UI primitives without loading `design-system-architect` and reading its essential craft reference (`interface-craft.md`, plus `system-craft.md` when authoring a full token architecture).
   - Load the surface's specialized builder (`premium-dashboard-builder` for **Operate**/**Learn**/mobile-first workspaces; `premium-landing-builder` for **Persuade**/**Read**/**Experience**) and read its required craft reference (`operational-craft.md` or `landing-craft.md`) before writing components.
3. **One owner per decision, non-linear creative iteration.** `product-art-direction` owns visual philosophy; `design-system-architect` owns semantic tokens and optical interface craft; the builder owns modular app/page implementation; `frontend-visual-qa` owns rendered visual critique; a11y/perf/security own their specialist domains. When rendered critique uncovers weak art direction, generic defaults, or broken token hierarchy, route feedback back to the upstream owner rather than patching surface CSS.
4. **Verify rendered reality, run specialist audits & independent review.** Never declare a **Product** or **Flagship** workflow complete on self-report or a passing build alone:
   - Run `frontend-visual-qa` on real desktop + mobile (`~390px`) captures at 1:1 crop (plus `web-accessibility-audit`, `web-performance-engineer`, or `web-security-review` as risk warrants).
   - Route independent critique to `visual-critic` (or a diff-scoped cross-AI read-only review via `scripts/workflows.py review-packet` / `/codex:review`) when workflow policy/runtime permits; cap automated review-fix cycles at **1–2 passes** before escalating to the user. If delegation is unavailable, mark the review stage `BLOCKED` with reason rather than `PASS`.
   - Record stage evidence paths and run `scripts/workflows.py verify` before delivering the final report. After any compaction or interruption, re-read `.skills-workflow/ACTIVE.md` first and resume from `## Next Action`.
5. **Stop on real blockers.** Escalate missing approvals, unlicensed assets, or trust-boundary conflicts rather than guessing. Never grant subagents authority to merge, deploy, or run production writes.

## Deliverables

Deliver the persisted workflow state & verification verdict (`.skills-workflow/ACTIVE.md` + `workflows.py verify` output for Product/Flagship), surface mode & tier rationale, consolidated creative and technical decisions, rendered desktop + mobile evidence, independent review findings/resolutions, and unresolved gaps. For formal project delivery rules and reporting structure, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** building or redesigning a complete responsive web product, educational app, SaaS workspace, marketing site, or multi-surface web app.
- **Do not use for:** fixing a single CSS margin or one isolated component bug.
- Load [worked scenario](references/worked-scenario.md) only when a concrete multi-skill handoff example is useful.
