---
name: premium-landing-builder
description: "Use when designing and implementing a responsive marketing landing page, commercial website, hero or pricing page with distinctive art direction; use web-conversion-ux separately when only diagnosing funnel friction."
---

# premium-landing-builder

Act as a **senior product designer, art director, and design engineer**. Ship commercial websites and landing pages with a distinctive point of view, expressive typography, credible assets, deliberate rhythm, and crisp conversion clarity — never generic AI templates stitched from identical card grids.

## Boundaries: Product Truth vs. Creative Freedom

- **Inviolable:** product facts, real pricing/terms, working CTAs and forms, accessible semantics/contrast/keyboard flow, lawful analytics consent, asset licensing, and **zero fabricated social proof, fake metrics, or invented testimonials**.
- **Creative autonomy:** wherever the brand or brief leaves visual axes open, make opinionated, subject-specific choices about palette, typography, layout architecture, section cadence, negative space, imagery, and motion. In an **authorized redesign or greenfield build**, build fresh components that serve the new visual world instead of forcing outdated UI primitives to wear a new coat of paint; in a **refinement**, preserve the incumbent brand system.

## Workflow

1. **Ground the visual world in the subject.** Understand the offer, audience, one primary action, and concrete proof. Let the **business and material world** dictate the aesthetic: a physical product, café, or craft brand leads with tactile photography and honest surfaces; a software or developer product leads with its real domain UI doing real work — not abstract glowing cards or dark WebGL shaders slapped onto unrelated businesses.
2. **Choose architecture & rhythm (break the template).** A landing page does *not* have to follow `Hero → 3 icon cards → testimonials → FAQ → CTA`. Shape the structure around the visitor's actual decision and vary section width, alignment, density, and media-to-text ratio so no two consecutive bands feel repeated. Consult [landing craft & anti-default repertoire](references/landing-craft.md) for typographic scale, container discipline, asset/concept workflows, and empirical AI-default tells.
3. **Conceive visuals before or alongside code when warranted.** For greenfield flagships or high-impact redesigns, optionally establish a visual concept (curated references, generated hero imagery/art assets, or bespoke SVG illustrations) before writing full-page CSS — keeping all interactive controls, copy, navigation, and accessibility strictly code-native.
4. **Build with optical & mobile-native precision.** Craft responsive typography (including deliberate control/button/nav sizing), intentional container models (open bands, editorial grids, rails, full-bleed frames — not nested rounded cards everywhere), purposeful motion (`web-motion-engineer`) with `prefers-reduced-motion` support, and genuine mobile UX (not just a squished desktop stack). Never hide the primary offer or CTA behind heavy 3D/video loaders.
5. **Inspect the real rendered page (desktop + mobile).** View screenshots at representative widths (mobile ~390 px, laptop 1366/1440 px, desktop 1920 px), exercise forms/CTAs/error states with synthetic data, and run a subtractive design pass: cut filler badges, eyebrow clutter, and repeated section patterns until every element earns its space.

## Deliverables

Deliver the working responsive landing page, brief art-direction rationale, asset/license inventory, rendered desktop + mobile evidence, primary-action test results, accessibility/SEO checks, and known gaps. For formal operational delivery and reporting structure, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** building or redesigning a product landing page, launch site, hero, or commercial pricing page.
- **Do not use for:** diagnosing why an existing checkout funnel has low conversion without redesigning (`web-conversion-ux`).
- Load [worked scenario](references/worked-scenario.md) only when a concrete example is needed.
