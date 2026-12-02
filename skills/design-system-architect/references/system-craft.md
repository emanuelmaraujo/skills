# Design system craft, tokens, and component ecosystem strategy

Reference for building reusable systems that preserve visual identity and high craft across products.

## 1. How a System Encodes Brand Personality

Two systems with the exact same component API can feel worlds apart through five deliberate token axes:
- **Color temperature & neutral character:** crisp pure white + cool slate feels architectural/technical; warm off-white + charcoal feels editorial/human; rich dark graphite (`#111215`–`#18181b` with subtle hue tint, not harsh `#000` with `#fff` glare) feels focused and studio-grade. Ration the primary accent so it signals action and active state rather than painting every surface.
- **Elevation grammar:** choose ONE coherent depth language — e.g. crisp hairline borders (`0 0 0 1px rgba(0,0,0,0.08)`) + subtle tonal surface steps for operational clarity, OR soft multi-layered whisper shadows (`0 1px 2px rgba(0,0,0,0.04), 0 8px 24px rgba(0,0,0,0.06)`) for elevated popovers and modals. Avoid putting heavy drop shadows on every resting card.
- **Radius hierarchy:** match radius to component scale (tight `4–6px` on compact controls/badges, `8–12px` on cards/panels, `16–20px` on dialogs, or crisp `0–2px` everywhere for brutalist/editorial systems) — never slap one arbitrary radius on every nested box regardless of scale.
- **Typography (content + chrome):** define both display/prose scales AND explicit **UI chrome tokens** (button text, input text ≥ 16px on coarse pointers, table headers, tabular numerals, compact metadata ≥ 12px) so interactive controls never fall back to unstyled browser defaults.
- **Motion language tokens:** ship a small shared set (`--ease-out: cubic-bezier(0.23, 1, 0.32, 1)`, `--ease-in-out`, `--dur-fast: 140ms`, `--dur-base: 220ms`, `--dur-sheet: 360ms`) so every component feels like it lives in the same physical world.

## 2. Density Modes (Adapting to Surface Mode)

| Density | Typical spacing rhythm | Best suited for |
| --- | --- | --- |
| **Spacious** | Generous section breathing room (`24–96px`), open bands | Persuade / Experience landing pages, editorial showcases |
| **Standard** | Balanced rhythm (`16–48px`), comfortable tap/click targets | Consumer apps, marketing product UI, onboarding, settings |
| **Compact / Operational** | Tight aligned rhythm (`6–24px`), crisp `32–36px` desktop rows (`≥44px` touch targets on mobile) | High-frequency dashboards, data tables, triage queues, editors |

## 3. Component Ecosystem Strategy (Reuse vs. Adapt vs. Build)

| Layer | Mature examples (verify license & version before adoption) | How to use without losing visual identity |
| --- | --- | --- |
| **Accessible headless primitives** | Radix UI (MIT), Base UI (MIT), React Aria (Apache-2.0) | Prefer these for hard accessibility/interaction mechanics (focus traps, roving tabindex, popovers, drawers, comboboxes) instead of hand-rolling fragile ARIA. |
| **Owned styled starters** | shadcn/ui (MIT) | Treat as an engineering scaffold, NOT a finished look: strip default slate/ring presets and bind every primitive to your own typography, radii, borders, and press/focus states. |
| **Motion & microinteraction patterns** | Motion (`motion/react`, MIT), Motion Primitives (MIT), Magic UI (MIT), GSAP (Standard License) | Study and adapt individual interaction techniques (text morphs, shared layout indicators, magnetic controls, border beams) only where they fit the brand; avoid stacking flashy marketing effects onto operational UI. |
| **Visual catalogs with custom licenses** | React Bits (check custom license terms), Aceternity UI (check site terms) | Treat strictly as technique inspiration unless the license explicitly permits reuse for the target project. |
| **Custom original components** | Bespoke React/CSS/SVG/Canvas primitives | Author directly whenever the brand's signature moment (custom interactive demo, bespoke timeline, editorial gallery, specialized data visualizer) has no clean off-the-shelf match. |

## 4. Natural-Language `DESIGN.md` & Structure/Style Decoupling

When handing a design system across humans, multi-page builds, or coding/visual agents:
- **Pair exact values with physical language:** document tokens as both machine-exact specs AND evocative physical/functional roles (e.g., `"Deep Mineral Slate (#1E293B) — primary ink & structural anchor"`, `"Crisp 2px architectural radius — technical clarity without harshness"`). Plain token dumps drift faster than semantic descriptions tied to exact HEX/OKLCH values.
- **Decouple page structure from visual language:** treat **page archetype** (landing, pricing, portfolio, documentation, operational dashboard) and **visual system** (palette posture, typography, surface ladder, density, motion language) as two independent axes so a single brand system adapts cleanly across contrasting pages without turning every page into a cloned template.

## 5. Complete Component State Contract

Before declaring any interactive component done, design and verify every real state:
`default` · `hover` (gated to `@media (hover: hover) and (pointer: fine)`) · `active` (tactile press) · `focus-visible` (clear, non-obscured ring) · `selected / current` · `disabled` · `loading` · `error / invalid` · `empty / long-text overflow`.
