# Laboratório Frontend V2 — Comparações Antes vs. Depois

Três interfaces reais, funcionais e renderizadas em Playwright Chrome (desktop + mobile + gravação MP4 de interações) comparando **A (skills anteriores do commit `3bc98b3`)** contra **B (skills de frontend aprimoradas V2)** sob os mesmos briefings congelados e ativos idênticos.

## 1. Caso 1 — Landing Page Premium (*Brava Torrefação* · Modo Persuade)

- **Antes vs. Depois:** [Desktop 1440×900](comparisons/case1-desktop-before-after.png) · [Mobile 390×844](comparisons/case1-mobile-before-after.png)
- **Aplicação V2 reproduzível:** [index.html](case1-landing/index.html) · [render.py](case1-landing/render.py) · [Desktop Hero](case1-landing/desktop-hero.png) · [Desktop Full](case1-landing/desktop-full.png) · [Mobile Hero](case1-landing/mobile-hero.png)
- **Diferença observada:** com a exata mesma fotografia (`brava-hero.jpg`), 1A encaixou a foto num retângulo arredondado sobre fundo escuro com eyebrow em caixa alta (`SERRA DA MANTIQUEIRA · MG · PEQUENOS LOTES`), destaque itálico laranja em uma palavra e 3 colunas de specs empurrando a foto abaixo da dobra no mobile. 1B construiu um hero editorial full-bleed (`100svh`) integrado à sombra real de pedra-sabão da foto, manchete em duas linhas (`Torrado toda segunda. / Enviado no mesmo dia.`), prancha tabular de lotes (*Roast Ledger*) sem card-soup e configurador interativo de assinatura.

## 2. Caso 2 — Dashboard Operacional SaaS (*RotaOps* · Modo Operate)

- **Antes vs. Depois:** [Desktop 1440×900](comparisons/case2-desktop-before-after.png)
- **Aplicação V2 reproduzível:** [index.html](case2-dashboard/index.html) · [render.py](case2-dashboard/render.py) · [Desktop 1440](case2-dashboard/desktop-1440.png) · [Full HD 1920](case2-dashboard/desktop-1920.png) · [Mobile 390](case2-dashboard/mobile-390.png) · [Permissão negada (403)](case2-dashboard/state-denied.png)
- **Diferença observada:** 2A caiu em *card-soup* (sidebar escura pesada + 4 KPI cards altos com badges/sombras + tabela encapsulada em card + 3 sub-cards no inspector). 2B adotou hierarquia tonal limpa com bordas hairline (`1px`), strip compacto de métricas com barra de distribuição, **11 linhas visíveis acima da dobra** (contra 8 em 2A), símbolos semânticos distintos por status, `R$ 0,00` (Cortesia) vs. `—` (Pendente tabela) com `tabular-nums`, atalhos de teclado (`/`, `j`, `k`, `Esc`), escala proporcional em `1920×1080`, mobile nativo com bottom sheet de filtros e redação completa no perfil restrito (`HTTP 403`).

## 3. Caso 3 — Experiência com Motion & Design Engineering (*Vértice Audio* · Modo Experience)

- **Antes vs. Depois:** [Desktop 1440×900](comparisons/case3-desktop-before-after.png)
- **Aplicação V2 reproduzível:** [index.html](case3-motion/index.html) · [render.py](case3-motion/render.py) · [Desktop 1440](case3-motion/desktop-1440.png) · [Mobile 390](case3-motion/mobile-390.png) · [Folha de interações (6 estados)](case3-motion/interaction-sheet.png) · [Gravação MP4 (5,58 s @ 24 fps)](case3-motion/demo.mp4)
- **Diferença observada:** 3B unificou a navegação de cenas num controle segmentado integrado ao topo com indicador por mola `rAF` interrompível, ampliou o palco visual com visualizadores autorais por ambiente (incluindo disco e braço de vinil em *Oficina de Vinil*), aplicou `popLayout` + FLIP na remoção/restauração de stems, drag 1:1 com soltura por mola alimentada por velocidade no bottom sheet, *hold-to-reset* linear assimétrico (1,2 s) com snap-back rápido (`180ms ease-out`) e colapso limpo em `Movimento Reduzido`.
