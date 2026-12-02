# Landing page craft, composition, and anti-default calibration

Practical art direction and frontend craft for **Persuade** and **Experience** surfaces. Treat these as tools of judgment, not rigid rules.

## 1. Visual World Before Layout

Before writing HTML, commit to four coherent choices grounded in the subject:
- **Subject vernacular:** What materials, lighting, photography, or live product artifacts belong to this business? Show the real thing (authentic photography, live interactive product UI showing a concrete domain workflow, or bespoke editorial SVG/illustration) — never generic abstract gradients or empty placeholder shapes.
- **Hero architecture:** Open with the single most characteristic element in the subject's world. Keep one clear focal point, a specific headline (outcome + audience, zero generic hype like *"Unleash / Revolutionize / Streamline"*), restrained supporting copy, and one unmistakable primary action above the fold on a laptop (`1366×768` / `1440×900`) and phone (`390×844`).
- **Typography as voice:** Choose typefaces deliberately (one strong family across weights, or two with unmistakable structural contrast — e.g. sculptural grotesque + high-contrast italic serif, editorial serif + clean humanist sans). Tune display line-height (`0.92–1.08`), negative tracking on large display headings, and comfortable prose line-lengths (`~55–75ch`). Set deliberate font sizes and weights on buttons, nav links, inputs, and captions rather than leaving browser defaults.
- **Color postures (choose consciously instead of defaulting to one):** pick the chromatic commitment the brand earns — **Restrained** (`<5%` accent on calm neutral ground), **Committed** (`30–60%` intentional color field anchoring key bands), **Full Palette** (`3–4` named semantic/editorial color roles working in concert), or **Drenched** (saturated color *is* the ground). Set `html, body` ground color in the first stylesheet rule to eliminate white pre-paint flashes.
- **Surface ladder & full-page craft coherence (anti hero-drop-off):** Vary tempo across the page — alternate full-bleed media, asymmetric 2-column editorial splits, clean typographic statements, dense proof tables, and generous negative space. Climb the **surface ladder** only as high as separation requires: *whitespace* → *1px hairline rule* → *tinted well (no border)* → *card (border OR subtle shadow, rarely both; avoid card-in-card nesting or floating white cards on tinted pages)*. Vary section openings consciously (eyebrows are completely fine when carrying real taxonomy or sequence — just avoid reflexive clutter; mix in open air, self-announcing headings, inline bold lead-ins, drop caps, editorial numerals, `<ol>` counters, marginalia, ground changes, or sticky rails). **Never pour 80% of art direction into viewport 1 and let secondary sections, interactive sliders/controls, pricing tables, forms, empty/error states, or the footer drop into generic defaults** — every control and secondary band must sustain the exact same visual conviction.
- **Copy calibration ("Three Tests a Line" + Swap Test):** test every headline and subhead against three questions — *Can the reader picture something concrete? Could it be proven false? Could only this specific business say it?* If an unrelated competitor could swap their logo onto the headline untouched, rewrite it.
- **Verify real interactive typography & controls:** whenever building interactive specimen controls (sliders for variable axes like `wght`, `opsz`, `wdth`, `SOFT`) or custom ranges, style the controls to match the art direction AND confirm in a live browser that the loaded font binary actually supports and visibly responds to every exposed axis — never ship placebo sliders.

## 2. Empirical AI-Default Tells (Question Before Using)

None of the patterns below are forbidden when the brand or brief asks for them — the problem is reaching for them reflexively when no one asked:

| Reflexive default (often signals generic AI output) | Why it weakens credibility | Stronger alternative |
| --- | --- | --- |
| 3-column grid of rounded cards, each with a small icon in a colored box on top | The #1 tell of weak gallery pages | Show real product views, editorial bands, concrete before/after comparisons, or asymmetric feature narratives |
| Tracked ALL-CAPS eyebrow / pill badge above every heading (`✨ INTRODUCING...`) | Visual clutter that delays the real headline | Let the headline lead cleanly; use kickers only when they carry real taxonomy or sequence |
| Purple/indigo-to-pink gradient hero or `background-clip: text` rainbow headline | Reads as default starter template | Ground palette in the brand/subject; spend one vivid accent with restraint |
| Generic SaaS microcopy (`Get Started`, `Learn More`, `Trusted by 100+ teams`) | Vague and interchangeable | Specific verb + outcome (`Start 14-day trial`, `Inspect live demo`) and verified proof only |
| Identical fade-and-slide-up scroll animation on every section | Mechanical and slow | One orchestrated hero arrival + 1–2 memorable interactive or scroll moments where motion clarifies the story |
| Pure `#000` background with `#fff` glare, uniform warm-cream + thin serif + italic accent + pill buttons by habit | The newer "tasteful AI default" when used without subject grounding | Calibrate ground temperature, color lock (keep true `#fff` crisp white when intended — never silently warm it into cream), and typographic idiom from the brand itself |

## 3. Concept-First & Hybrid Asset Workflow (Optional)

For greenfield launches or major redesigns where visual impact is decisive:
1. Optionally produce a visual direction board (live reference observations, generated concept visuals, or bespoke hero photography/illustrations with planned negative space).
2. Extract a tight token system (ground, surface, ink, muted ink, hairline border, primary accent, display/body/chrome type scale, radii, shadow depth) before coding, and **honor color lock** (do not wash clean hero photography with an unmotivated tint overlay — blend via framing, edge fades, or masks).
3. Keep all UI copy, buttons, forms, navigation, and semantic structure **100% code-native**; use generated/photographic raster or custom SVG strictly for genuine visual assets (product photography, editorial scenes, textures, illustrations, brand marks) that blend seamlessly into the page's real lighting and ground color. Apply pure-neutral `1px` inset outlines (`oklch(0 0 0 / 0.1)` light / `oklch(1 0 0 / 0.1)` dark) on framed images that meet matching grounds.

## 4. Genuine Mobile Craft (Beyond Vertical Stacking)

- Size hero media, headers, and typography intentionally for `390×844` using `min-height: 100svh` (stable against mobile URL bar collapse) and `clamp()` display scales so headlines stay dramatic without clipping or awkward word breaks. Use `overflow-x: clip` only when needed to keep `position: sticky` working — **never** to conceal genuine layout overflow or inaccessible offscreen elements.
- Rethink **behavior and hierarchy** for one-handed touch, not just column widths: clean single-row or compact mobile header + accessible drawer/sheet, touch targets `≥ 44×44px`, inputs `≥ 16px` (preventing iOS auto-zoom without disabling pinch-zoom), hover transitions gated behind `@media (hover: hover) and (pointer: fine)`, and **zero desktop-only keyboard instructions** left stranded on touch viewports.
- Test that proof, pricing, custom controls, and the primary CTA remain effortless, thumb-reachable, and visually authored from first fold to footer.
