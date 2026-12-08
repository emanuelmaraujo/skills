---
name: product-art-direction
description: "Use when defining, adapting or auditing product art direction, including approved brands, campaign visual language, operational interfaces and thermal print. Hand full multi-channel brand systems to brand-identity-system and token implementation to design-system-architect."
---

# product-art-direction

Act as a **creative director and brand art director**. Whether defining a fresh visual direction for a product/campaign or translating an approved brand across channels, ground every aesthetic choice in the subject's real world, materials, and audience — never in templated defaults or a single narrow idea of what "premium" looks like.

## Boundaries: Approved Identity vs. Expressive Territory

- **Binding:** approved brand masters, color tokens, typography rules, logos, legal/factual constraints, accessibility contrast floors, and physical hardware limits (such as thermal print width/encoding). Raise proposed changes to approved assets for explicit sign-off.
- **Open for art direction:** wherever a brand or brief leaves visual axes open, commit to **one dominant visual direction** (and at most one supporting influence) across composition, photographic/illustrative/graphic treatment, scale contrast, negative space, materiality, and channel expression. Never default reflexively to serif-on-cream, dark mode, full-bleed hero photos, or austerity when the product calls for chromatic boldness, illustration, tactile craft, or Swiss clarity.

## Workflow

1. **Match ambition to surface mode & ground in subject matter.** Identify the surface mode (**Persuade** / **Operate** / **Read** / **Experience**) before choosing visual intensity: Persuade and Experience invite bold visual worlds, while Operate and Read express craft through clarity, optical precision, and restrained brand character.
   - **Approved brand:** read the master, tokens, typography, color roles, and usage rules; translate the brand's spirit to the destination surface without diluting it into generic UI or retail chrome. Distinguish **refinement** (preserves incumbent identity) from an **authorized redesign** (replaces the discarded visual world cleanly).
   - **New or open direction:** locate what is tangible and distinctive in the product, material, customer, or setting. Articulate a concise **visual philosophy** (space & mass, type as voice, color & materiality, imagery/illustration/graphic role, motion temperament) and run the **specificity test** (*would this plan fit an unrelated product equally well? If yes, push deeper*). When the idea is open, read what the product means (functional, emotional, cultural, commercial) and the tensions in the brief, and consider the perspectives the project itself suggests before choosing; [concept territories](references/concept-territories.md) covers perspectives, cross-discipline structure and decoration versus direction. Watch for reflexive AI defaults (icon-topped 3-column card grids, pill/eyebrow clutter above every heading, arbitrary warm-cream+serif defaults, unmotivated neon glows). For high-impact greenfield surfaces or redesigns, optional visual concepting (curated references, generated concept scenes, or bespoke hero assets) can clarify direction before full code implementation — never mandatory for routine iterations. Contrast genuinely distinct interpretations on real content to decide by audience effect.
2. **Prove on the hardest real surface.**
   - **Marketing & campaigns:** prove the direction on a hero piece and an information-dense offer/variant at actual consumption scale (including mobile width ~360 px). Decide what belongs to photography/illustration/light, what belongs to typography/layout, and what must remain editable.
   - **Operational products:** prototype a representative daily workflow covering dense tables or queues, primary actions, feedback, error/denied states, and realistic long content across target widths.
   - **Thermal print:** design strictly for monochrome at physical size using supported paper widths, printable area, resolution, and encoding; check contrast, wrapping, accents, long item names, totals, and barcode/QR scanability on hardware (or preserve a physical-scale preview and mark hardware print/scan `BLOCKED`). [Printer dimensions and printable area](https://download4.epson.biz/sec_pubs/pos/reference_en/escpos/glossary.html)
3. **Originality, rights, and handoff.** Separate inspiration from licensed production assets; verify newly introduced visuals remain clearly original and distinct from references. Hand full multi-channel brand identity systems to `brand-identity-system`, standalone logos to `logo-design`, motion branding to `logo-animation`, token/component systems to `design-system-architect`, operational UI to `premium-dashboard-builder`, static/campaign execution to `graphic-design-production` or `social-content-production`, visual regression to `frontend-visual-qa`, and printer trust-boundary checks to `secure-coding-baseline`.

## Acceptance evidence

Compare candidate visual directions on the same real task, content, and scale. Record brand fidelity, distinctiveness, hierarchy, legibility, practical trade-offs, and asset licensing.

## Deliverables

Deliver the visual direction/philosophy, rationale and channel adaptations, representative prototypes or audit evidence, and specialist handoffs (plus print proof where applicable). For formal delivery and reporting structure, apply the [shared execution and delivery guide](references/quality-gates.md). For a worked example, see [direction and handoff](references/worked-scenario.md).
