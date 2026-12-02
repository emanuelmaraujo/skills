# Skill Intelligence & Authoring Principles

Empirical lessons distilled from the visual production and frontend/motion laboratories (`docs/creative-direction-review.md`, `docs/frontend-intelligence-review.md` in the source repository; standalone installs apply the principles directly). Adapt these to each skill's domain; do **not** turn them into a universal mandatory checklist.

## 1. Core Principles for Designing & Refining Skills

1. **Amplify intelligence, don't merely constrain behavior.** Modern models already possess strong abstraction, coding, and visual judgment. A skill adds value through specialized craft, repertoire, optical/behavioral details, and sharp framing — not by repeating basics or micromanaging every step.
2. **Specialization ≠ rule count.** Longer checklists and rigid procedures often lower output quality by pushing the model into generic compliance mode. Measure instructions by knowledge density and practical leverage.
3. **Preserve external depth when consolidating.** Summarizing rich external skills into 1–2 abstract sentences loses the exact mechanics that made them work (e.g., visual philosophy, anti-default tells, motion choreography laws, frequency-based animation decisions, mobile platform fixes). Keep concrete specialized craft in on-demand `references/` rather than compressing it away.
4. **Separate constraint tiers explicitly.** Always distinguish:
   - **Hard constraints (inviolable):** security, accessibility, functional correctness, data integrity, approved brand identity, licensing, and literal factual accuracy (zero omissions and zero invented claims/attributes/SKUs).
   - **Creative principles & repertoire:** frameworks, examples, techniques, and optical heuristics to explore — never universal aesthetic laws.
   - **Contextual preferences & tool procedures:** valid only when the surface mode, stack, or brief calls for them.
5. **Protect creative autonomy where the brief is open.** In creative, visual, and frontend skills, avoid opening the file with an extensive technical-audit manual (`quality-gates.md`) before ideation; place delivery/audit governance where it supports verification without smothering conception, while keeping essential architectural/security/a11y constraints visible early.
6. **Tool serves intent, never the reverse.** Do not lock skills to one rendering path, library, or generation strategy (neither forcing AI generation everywhere nor forcing programmatic defaults like Pillow or a single CSS/JS engine).
7. **Learn from real visual references.** Curate and dissect live rendered interfaces, studios, and artworks to extract visual and interaction grammar — never copy third-party identity or stop at URL lists.
8. **Separate aesthetic quality from technical compliance.** An artifact can pass every automated check and still look generic or unrefined — and a striking artifact with broken states or invented facts is a blocking failure. Review both lenses explicitly without conflating deliberate artistic choices with defects.
9. **Evaluate by rendered output, proportionally.** Valid YAML and passing unit tests prove structure, not skill effectiveness. Validate substantive skill changes with proportional Before/After experiments on real rendered outputs (including independent visual review when decisions are high-impact), and evolve iteratively from real project feedback.

## 2. Documented Evidence & Anti-Regression Notes

- **Graphic & Social Lab (`docs/examples/creative-direction-v2/`, `creative-limits/`):** Controlled A/B/C/D blind review showed compressed operational skills (`12/25`) barely outperformed no-skill control (`9/25`), while art-direction + anti-cliché + motion choreography (`19/25`) and layout-directed hybrid photography (`22/25`) delivered clear visual gains — while also proving that strict factual boundaries (blocking both omissions and invented material/technical claims) remain essential.
- **Frontend & Motion Lab (`docs/examples/frontend-intelligence-v2/`):** Before/After browser-rendered tests across three modes (*Persuade* landing page, *Operate* SaaS dashboard, *Experience* interactive motion studio) showed clear gains from surface-mode ambition scaling, container discipline (eliminating *card-soup*), Full HD contextualization (preserving operational width without penalizing editorial reading margins), frequency-based motion, `popLayout`/FLIP choreography, 1:1 gesture tracking, and native mobile platform craft.
- **Known limits to keep tracking:** Small-sample evaluations (`n=1` per case), standalone HTML/JS testbeds vs. large production monorepos, dedicated WebGL/R3F runtime benchmarks, and real physical smartphone (120 Hz / iOS Safari) validation.
