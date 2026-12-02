# Laboratório V5 / V5.1 — Evolução de Logos Existentes & Frontend Cultural com Motion

## Criação A — Evolução de Logo Existente (*SERRANA · Torrefação 1978*, atualizado V5.1)

- **Objetivo:** provar na prática a distinção rigorosa entre **Restauração Fiel**, **Refinamento Óptico** e **Brand Refresh** sobre um espécime sintético degradado de laboratório (`420×150` → `156×56` blur `0.5px` JPEG Q24 → `420×150` JPEG Q32), em apresentação **100% nua e equivalente** (zero mockups mascarando defeitos).
- **Rigor vetorial V5.1:**
  - **0 nós `<text>`** em todos os masters de distribuição (`serrana-restored.svg`, `serrana-refined.svg`, `serrana-refresh.svg`, `serrana-monogram-16px.svg`, `serrana-monogram-1color.svg`), 100% em curvas Bézier `<path>` puras; versões editáveis preservadas separadamente em `*-editable.svg`.
  - **Modo 3 (*Brand Refresh*)** redesenhado como emblema aberto de cumeeiras duplas sobre linha de horizonte + sol terracota (sem contêiner de ícone de aplicativo).
  - **Sobreposição literal por arquivo:** carrega diretamente `serrana-original-flawed.svg` × `serrana-refined.svg` na mesma escala.
  - **Contraste WCAG 2.1 recalculado exatamente:** `#181412/#FFFFFF = 18,30:1 (AAA)`, `#9A3B1B/#FFFFFF = 6,96:1 (AA)`, `#544C46/#FFFFFF = 8,40:1 (AAA)`, `#F5F2EB/#181412 = 16,37:1 (AAA)`, `#E07346/#181412 = 5,85:1 (AA)`.
- **Artefatos:** [Prancha HTML](creation-a-logo-evolution/index.html) · [Prancha PNG Completa](creation-a-logo-evolution/serrana-evolution-plate.png) · [Espécime Degradado JPG](creation-a-logo-evolution/serrana-original-degraded.jpg) · [Restauração SVG](creation-a-logo-evolution/serrana-restored.svg) · [Refinamento SVG](creation-a-logo-evolution/serrana-refined.svg) · [Refresh SVG](creation-a-logo-evolution/serrana-refresh.svg) · [Corte 16px](creation-a-logo-evolution/serrana-monogram-16px.svg) · [1 Cor / Carimbo](creation-a-logo-evolution/serrana-monogram-1color.svg)

## Criação B — Frontend Cultural Cromático + Motion Contínuo (*Bienal de Som & Espaço · SP 2026*, atualizado V5.1)

- **Direção cultural:** pôster expositivo cromático (Índigo `#0D1E3C` + Citrino `#EBD957` + Osso `#F5F1E6` + Vermelhão `#C43A21`) com textura sutil de papel/concreto e alternância rítmica de polaridade.
- **Engenharia de motion e mobile V5.1:**
  - **Morphing geométrico contínuo de 32 entidades unificadas** diretamente entre `fromPav → toPav` — saltar de `01 → 03` nunca atravessa o Pavilhão `02` (comprovado em [morph-0-to-2-mid.png](creation-b-frontend-motion/morph-0-to-2-mid.png)).
  - **Paridade exata com o texto:** Pavilhão 01 = `32` transdutores radiais (2 anéis de 16); Pavilhão 02 = `16` defletores inclinados a 18° + `16` nós de reflexão; Pavilhão 03 = `24` colunas ópticas + `8` trilhos de fase.
  - **Performance e acessibilidade:** física com `dt` independente de taxa de quadros, pausa automática via `IntersectionObserver` fora da viewport, `prefers-reduced-motion`, arraste por toque + controle deslizante `Foco & Fase` + barra inferior fixa no mobile (`390×844`, `mobile_overflow=False`).
  - **Transparência explícita:** rotulado na interface como representação artística/esquemática (não simulação acústica quantitativa) e formulário de reserva como simulação fictícia demonstrativa.
- **Artefatos:** [index.html](creation-b-frontend-motion/index.html) · [Desktop Hero Pav 01](creation-b-frontend-motion/desktop-hero.png) · [Prova Morph Direto 0→2](creation-b-frontend-motion/morph-0-to-2-mid.png) · [Desktop Pav 02 (16+16)](creation-b-frontend-motion/desktop-pav2.png) · [Desktop Pav 03 (24+8)](creation-b-frontend-motion/desktop-pav3.png) · [Desktop Completo](creation-b-frontend-motion/desktop-full.png) · [Mobile 390](creation-b-frontend-motion/mobile-390.png) · [Mobile 390 Pav 02](creation-b-frontend-motion/mobile-390-pav2.png)
