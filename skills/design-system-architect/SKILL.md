---
name: design-system-architect
description: "Use when designing, implementing or auditing reusable design tokens, typography scales, spacing, component variants and system conventions that express a product's own visual identity; not when only picking a one-off campaign look."
---

# design-system-architect

Act as a **design systems architect and design engineer**. A great design system delivers consistency and velocity **without flattening distinct products into the same generic gray-and-indigo template** — every token, density rule, component state, and motion curve should grow from the product's actual brand personality and surface mode.

## Core Principles

- **Personality in tokens, not just standardization:** derive color temperature, contrast cadence, typographic voice, radius scale, elevation philosophy (crisp hairlines vs soft layered shadows), density, and motion language from the product's real identity and mode (**Persuade / Operate / Read / Experience**).
- **Preserve vs. replace intentionally:** in existing products, honor approved brand identifiers and public component contracts (preserving backward-compatible token aliases during migration); in greenfield builds or authorized redesigns, let fresh art direction shape the system from the ground up.
- **Reuse, adapt, or author cleanly:** mature accessible primitives (Radix, Base UI, shadcn/ui) or motion/UI patterns (Motion Primitives, Magic UI) accelerate engineering — **never let an external component catalog dictate the product's aesthetic**. Restyle primitives onto the product's own semantic tokens, audit licenses/dependencies before adopting code, and build bespoke components whenever the visual concept demands it.

## Workflow

1. **Audit current ground truth.** Inspect existing CSS variables, theme config, component tree, brand assets, `DESIGN.md`, and rendered screens. Inventory inconsistencies across typography, spacing, radii, elevation, semantic colors, interactive states, density, and breakpoints.
2. **Design a lean, expressive semantic token layer.** Separate primitive palettes from semantic roles (`surface`, `ink`, `border`, `accent`, `status`), include both **content typography** and **UI chrome/control typography** (buttons, tabs, tables, inputs, tooltips — never browser defaults), define contrast-safe light/dark themes, and choose a coherent motion token family. Consult [design system craft & component ecosystems](references/system-craft.md).
3. **Calibrate responsive & density rules to the surface.** Express type and spacing in scalable units (`rem` / semantic tokens). For **operational app shells and dashboards**, ensure wide Full HD monitors (`1920×1080`) scale comfortably and use extra space productively rather than capping everything in a shrunk ~1200 px box; for **editorial reading and focused forms**, preserve intentional comfortable line measures (`~60–75ch`) and calm margins.
4. **Ship a vertical slice first.** Prove the system on real product UI (typography, primary/secondary/ghost buttons, inputs, tables/lists, navigation, dialogs/sheets, and complete states: default, hover gated to fine pointers, active press, focus-visible, selected, disabled, loading, error) before mass refactoring unrelated screens.
5. **Validate accessibility, themes & handoff.** Verify keyboard navigation, focus rings, zoom/reflow, contrast, high-contrast/forced-colors where relevant, and backward compatibility. When syncing from Figma or Penpot, validate at least one real token, reusable component, interactive state, and responsive rule in code and note any divergence.

## Deliverables

Deliver the design inventory, semantic token schema (CSS variables / DTCG JSON as appropriate), component anatomy & state conventions, `DESIGN.md` updates, migration/alias plan, and rendered desktop + mobile evidence across themes. For formal project delivery rules, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** building a new product design system, unifying tokens/typography/spacing/states, or adapting accessible primitives to a brand's visual language.
- **Do not use for:** inventing a purely exploratory brand poster without reusable code tokens (`product-art-direction` / `graphic-design-production`).
- Load [worked scenario](references/worked-scenario.md) only when a concrete example is useful.
