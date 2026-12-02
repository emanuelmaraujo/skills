# Laboratório V3 — Evidências Visuais, Interativas, WebGL, React e Identidade Visual

Quatro desafios focados de alta exigência, renderizados e exercitados em Playwright Chrome (desktop, Full HD, mobile 390px, stress-test `break-ui` e gravações MP4 verificadas por `ffmpeg -v error -xerror`), validando na prática as novas capacidades da V3.

## Desafio 1 — Frontend Autoral (*LINHA SECA · Seca Variable*)

- **Direção explorada:** pôster gráfico suíço-cromático em branco puro (`#FFFFFF` com color lock) + vermelhão sinal + azul cobalto — **zero fotografia full-bleed**, rompendo deliberadamente o molde da *Brava Torrefação* (V2) para provar amplitude estética.
- **Capacidades V3 exercitadas:** espécime interativo de **fonte variável** (`wght`, `opsz`, `SOFT`) editável no hero, diagrama **SVG vetorial autoral** da anatomia óptica (*overshoot*, *ink trap*, contraste), matriz real de **tipografia orientada a contêiner (`@container` + `font-optical-sizing: auto`)**, tabela tabular de licenças sem card-soup e formulário funcional.
- **Artefatos:** [index.html](challenge1-authorial-landing/index.html) · [Desktop Hero 1440×900](challenge1-authorial-landing/desktop-hero.png) · [Desktop Completo](challenge1-authorial-landing/desktop-full.png) · [Mobile 390×844](challenge1-authorial-landing/mobile-hero.png)

## Desafio 2 — Interface Craft em React 19 + Vite + TypeScript (*Pulso*)

- **Stack real:** aplicativo React modular (`src/components/`, `src/data/`, `src/styles/tokens.css`, `src/App.tsx`), compilado com `tsc -b && vite build` (0 erros).
- **Capacidades V3 exercitadas:** raios concêntricos (`outer = inner + padding`), sombras 3-camadas no tema claro vs. elevação tonal + anel `oklch(1 0 0 / 0.1)` no tema escuro, outlines puros em avatares (`oklch(0 0 0 / 0.1)` / `oklch(1 0 0 / 0.1)`), alinhamento óptico de botões/ícones `currentColor`, warm-up tooltip na barra superior, popover ancorado, cross-filtering na visualização horária, atalhos `/ · j · k · x · Esc`, zero explícito (`0 ms` / `R$ 0,00`) vs. ausente (`—`), modo **stress-test `break-ui`** (strings de 60 caracteres sem espaço, nomes de 1 letra, milhões) e **bottom sheet mobile 1:1** com rubber-band e projeção de momento.
- **Defeito real detectado e corrigido na inspeção:** o teste mobile 390px capturou colisão de `::after` hit-area no cabeçalho em linha única, corrigida com layout mobile em 2 linhas e colunas alargadas para valores milionários no `break-ui`.
- **Artefatos:** [Código React + Vite](challenge2-interface-craft-react/) · [Desktop 1440 Claro](challenge2-interface-craft-react/desktop-1440-light.png) · [Desktop 1440 Escuro + Bulk Bar + Tooltip](challenge2-interface-craft-react/desktop-1440-dark.png) · [Full HD 1920×1080](challenge2-interface-craft-react/desktop-1920-fhd.png) · [Stress Test `break-ui`](challenge2-interface-craft-react/desktop-stress-break-ui.png) · [Mobile 390](challenge2-interface-craft-react/mobile-390.png) · [Mobile 390 Bottom Sheet](challenge2-interface-craft-react/mobile-390-sheet.png)

## Desafio 3 — Motion Avançado & Experiência WebGL (*LENTE 04*)

- **Avanço sobre o *Vértice Audio* (V2):** sai de 2D Canvas/CSS para uma **escultura óptica procedural em WebGL 2 (GLSL raymarching SDF)** com iluminação 3 pontos de estúdio, dispersão cromática de Fresnel, granulação anti-banding e 3 presets ópticos com interpolação por molas, integrada à tipografia HTML deslocada em espaço negativo planejado, **scrubber tátil com projeção exponencial de momento (`project(v)`) + rubber-banding**, botão de **inspeção em câmera lenta (10% Slow-Mo)**, `prefers-reduced-motion` e fallback SVG estático.
- **Artefatos:** [index.html](challenge3-webgl-motion/index.html) · [Modo Refração](challenge3-webgl-motion/desktop-mode0-refracao.png) · [Modo Dispersão após flick](challenge3-webgl-motion/desktop-mode1-dispersao.png) · [Modo Estúdio](challenge3-webgl-motion/desktop-mode2-estudio.png) · [Mobile 390](challenge3-webgl-motion/mobile-390.png) · [Folha de Interações (3 estados)](challenge3-webgl-motion/interaction-sheet.png) · [Gravação MP4](challenge3-webgl-motion/demo.mp4)

## Desafio 4 — Logo Óptico, Identidade Visual Completa & Motion Branding (*KORA*)

- **Comparação direta V2 vs. V3:** contrasta lado a lado uma assinatura estilo V2 (círculo geométrico genérico + `<text>` padrão) com o sistema completo V3 da marca fictícia **KORA — Oficina Cerâmica & Acústica**:
  - **Símbolo e wordmark em curvas puras** (`kora-symbol.svg`, `kora-lockup.svg`, `kora-small-16px.svg`, `kora-symbol-reversed.svg`): arco contínuo sem *bone effect*, K em espaço negativo (`fill-rule="evenodd"`), overshoot óptico no O/A, horizontais afinadas, variante negativa compensada contra irradiação e corte 16 px simplificado.
  - **Sistema derivado sem duplicar o logo:** paleta mineral, padrão modular em malha de arcos, iconografia 2px `currentColor`, embalagem kraft, placa em latão gravado e superfície web coerente.
  - **Motion branding:** desenho do arco construtivo + encaixe da cunha de 30° + assentamento criticamente amortecido do wordmark, com modo 25% Slow-Mo e respeito a `prefers-reduced-motion`.
- **Nota de correção metodológica e factual (V4):** o bloco à esquerda em `index.html` é um **anti-padrão ilustrativo** (não uma execução independente da V2), e os pares `#FFFFFF` sobre `#C85A32` (`4,23:1`) e `#F4F1EA` sobre `#C85A32` (`3,75:1`) atendem apenas texto grande/grafismos (`≥ 3:1`), não texto comum (`4,5:1`). A prancha HTML foi corrigida para registrar esses valores exatos.
- **Artefatos:** [index.html](challenge4-brand-identity/index.html) · [Master Symbol](challenge4-brand-identity/kora-symbol.svg) · [Master Lockup](challenge4-brand-identity/kora-lockup.svg) · [Corte 16px](challenge4-brand-identity/kora-small-16px.svg) · [Negativo Afinado](challenge4-brand-identity/kora-symbol-reversed.svg) · [Prancha Topo](challenge4-brand-identity/desktop-top.png) · [Prancha Completa](challenge4-brand-identity/desktop-full.png) · [Folha de Motion (4 quadros)](challenge4-brand-identity/motion-sheet.png) · [Gravação MP4](challenge4-brand-identity/kora-logo-motion.mp4)

## Prova Complementar — Diagrama Editorial (`editorial-diagram-design`)

- **Escopo pontual:** validação visual da nova skill **`editorial-diagram-design`** com um diagrama arquitetural HTML+SVG autocontido mapeando o próprio ecossistema V3+ em 7 nós, 3 zonas horizontais, roteamento ortogonal com cotovelos de `8px`, `mask rects` sob rótulos de arestas, filtro interativo progressivo (*All layers / Brand → Build / QA loop*) com quadro estático completo sem JS e contêiner `overflow-x: auto` no mobile 390px.
- **Defeito real detectado e corrigido na inspeção visual (render-and-look):** a primeira renderização revelou cruzamento de conectores verticais sobre os títulos das zonas `02` e `03` e leve sobreposição do `mask rect` no cotovelo de `rendered build` — corrigidos com realinhamento das colunas de saída, rótulos concisos de zona e ampliação da seção reta horizontal, confirmados na segunda captura.
- **Artefatos:** [v3-ecosystem.html](diagram-proof/v3-ecosystem.html) · [Desktop 1440](diagram-proof/v3-ecosystem-desktop.png) · [Filtro Interativo QA](diagram-proof/v3-ecosystem-qa-filter.png) · [Mobile 390](diagram-proof/v3-ecosystem-mobile.png)

## Reprodução local

Execute `python docs/examples/aesthetic-intelligence-v3/render_all_v3.py` após rodar `npm install && npm run build` dentro de `challenge2-interface-craft-react/`.
