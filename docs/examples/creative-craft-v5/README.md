# Laboratório V5 / V5.1 — Evolução de Logos Existentes & Frontend Cultural com Motion

## Criação A — Evolução de Logo Existente (*SERRANA · Torrefação 1978*, atualizado V5.1)

- **Objetivo:** provar na prática a distinção rigorosa entre **Restauração Fiel**, **Refinamento Óptico** e **Brand Refresh** sobre um espécime sintético degradado de laboratório (`420×150` → `156×56` blur `0.5px` JPEG Q24 → `420×150` JPEG Q32), em apresentação **100% nua e equivalente** (zero mockups mascarando defeitos).
- **Rigor vetorial V5.1:**
  - **0 nós `<text>`** em todos os masters de distribuição (`serrana-restored.svg`, `serrana-refined.svg`, `serrana-refresh.svg`, `serrana-monogram-16px.svg`, `serrana-monogram-24px.svg`, `serrana-monogram-1color.svg`), 100% em curvas Bézier `<path>` puras; versões editáveis preservadas separadamente em `*-editable.svg`.
  - **Modo 3 (*Brand Refresh*)** redesenhado como emblema aberto de cumeeiras duplas sobre linha de horizonte + sol terracota (sem contêiner de ícone de aplicativo).
  - **Sobreposição literal por arquivo:** carrega diretamente `serrana-original-flawed.svg` × `serrana-refined.svg` na mesma escala.
  - **Contraste WCAG 2.1 recalculado exatamente:** `#181412/#FFFFFF = 18,30:1 (AAA)`, `#9A3B1B/#FFFFFF = 6,96:1 (AA)`, `#544C46/#FFFFFF = 8,40:1 (AAA)`, `#F5F2EB/#181412 = 16,37:1 (AAA)`, `#E07346/#181412 = 5,85:1 (AA)`.
  - **Corte 16px conferido em escala real (execução criativa V5.1):**
    - Rasterizado em DPR 1, o corte anterior estava fora da grade. A base e a barra do horizonte fundiam numa faixa cinza, e o sol ficava a menos de 1 px dos picos.
    - O corte foi reajustado à grade de 8 unidades (1 px em 16 px): 1 px de respiro limpo, barra de 2 px e sol de 4 px com folga de pelo menos 1,4 px.
    - Em 16 e 32 px fica nítido.
    - A sobreposição foi conferida e já carrega os dois masters reais.
    - Prova histórica: [corte-16px-grade.png](creation-a-logo-evolution/corte-16px-grade.png).
  - **Corte 24px dedicado (revisão V5.1):**
    - Em 24 px (fator 1,5×), o corte 16 borrava a fronteira entre base e horizonte: 20 pixels cinza na região do horizonte, contra 3 em 16 px.
    - O novo `serrana-monogram-24px.svg` usa a própria grade (4 unidades por px num viewBox 96): base em 19 px, 1 px de respiro, barra de 2 px, sol de 6 px com folga mínima de 1,7 px e entalhes de 5,5 px, que continuam abertos em 1×.
    - Medido em DPR 1: o corte 24 tem 5 pixels cinza em 24 px. Em 32 px ele piora para 31 e em 48 px fica com 7, contra 3 e 2 do corte 16. Por isso ele não substitui o corte 16.
    - Regra de uso, pelo menor número de pixels cinza: corte 24 em 24 px; corte 16 em 16, 32 e 48 px. A prancha aplica essa regra na linha de escala (48, 24 e 16 px). Os 5 modos não mudaram.
    - Prova, com os dois cortes nos 4 tamanhos, ampliada 8× sem interpolação: [corte-optico-grade.png](creation-a-logo-evolution/corte-optico-grade.png).
- **Artefatos:** [Prancha HTML](creation-a-logo-evolution/index.html) · [Prancha PNG Completa](creation-a-logo-evolution/serrana-evolution-plate.png) · [Espécime Degradado JPG](creation-a-logo-evolution/serrana-original-degraded.jpg) · [Restauração SVG](creation-a-logo-evolution/serrana-restored.svg) · [Refinamento SVG](creation-a-logo-evolution/serrana-refined.svg) · [Refresh SVG](creation-a-logo-evolution/serrana-refresh.svg) · [Corte 16px](creation-a-logo-evolution/serrana-monogram-16px.svg) · [Corte 24px](creation-a-logo-evolution/serrana-monogram-24px.svg) · [Prova dos cortes](creation-a-logo-evolution/corte-optico-grade.png) · [1 Cor / Carimbo](creation-a-logo-evolution/serrana-monogram-1color.svg)

## Criação B — Frontend Cultural Cromático + Motion Contínuo (*Bienal de Som & Espaço · SP 2026*, atualizado V5.1)

- **Direção cultural:** pôster expositivo cromático (Índigo `#0D1E3C` + Citrino `#EBD957` + Osso `#F5F1E6` + Vermelhão `#C43A21`) com textura sutil de papel/concreto e alternância rítmica de polaridade.
- **Engenharia de motion e mobile V5.1:**
  - **Morphing geométrico contínuo de 32 entidades unificadas** diretamente entre `fromPav → toPav` — saltar de `01 → 03` nunca atravessa o Pavilhão `02` (comprovado em [morph-0-to-2-mid.png](creation-b-frontend-motion/morph-0-to-2-mid.png)).
  - **Paridade exata com o texto:** Pavilhão 01 = `32` transdutores radiais (2 anéis de 16); Pavilhão 02 = `16` defletores inclinados a 18° + `16` nós de reflexão; Pavilhão 03 = `24` colunas ópticas + `8` trilhos de fase.
  - **Performance e acessibilidade:** física com `dt` independente de taxa de quadros, pausa automática via `IntersectionObserver` fora da viewport, `prefers-reduced-motion`, arraste por toque + controle deslizante `Foco & Fase` + barra inferior fixa no mobile (`390×844`, `mobile_overflow=False`).
  - **Transparência explícita:** rotulado na interface como representação artística/esquemática (não simulação acústica quantitativa) e formulário de reserva como simulação fictícia demonstrativa.
- **Evolução focada (execução criativa V5.1):**
  - **Programação como partitura gráfica, no lugar da tabela.** Cada linha da pauta é um espaço do parque, o comprimento é a duração, e o desenho de cada obra usa a geometria do pavilhão:
    - anel de transdutores para Ressonância;
    - defletores a 18° com reflexão para Concreto & Eco;
    - colunas harmônicas para Luz Sonora;
    - linha livre da marquise para a área externa.
  - **Notação, não decoração.** A especificidade cultural vem da tradição de notação gráfica da música experimental, não de mais efeitos.
  - **Causalidade espacial.** Escolher uma obra reconfigura o palco. O morph roda quando o palco entra na viewport, porque o progresso só avança com o loop visível. Prova: [partitura-para-palco.png](creation-b-frontend-motion/partitura-para-palco.png).
  - **Mobile.** A pauta se reorienta na vertical, com o tempo descendo e cada marca girada ao lado do texto, sem rolagem lateral. Com `prefers-reduced-motion`, nada é animado. Os rótulos que não cabem são ancorados no fim da marca ou quebram no lugar, conforme a largura medida e a vizinhança na mesma pauta.
  - **Legibilidade medida (revisão V5.1).** Contraste WCAG de cada rótulo contra o fundo real, com alfa composto, e colisões pelas caixas de cada linha de texto no DOM, em 390, 768, 1280 e 1440 px, DPR 2, nos três dias:
    - Antes: 147 problemas. As horas da pauta, em 12 px com alfa 0,5, tinham 4,46–4,47:1, abaixo do AA. Em 768 px no domingo, um rótulo quebrado subia sobre a linha das horas (2,62:1) e encostava em outra obra (6 sobreposições).
    - Agora o alfa das horas é 0,64 (mínimo de 6,38:1). Depois de quebrar os rótulos, a página confere no DOM se algum encosta na borda, na linha das horas, em outro rótulo ou em uma marca. Se encostar, a pauta inteira passa para a versão vertical naquela largura. Isso acontece em 768 px; em 1280 e 1440 px a pauta horizontal fica.
    - Resultado: 0 problemas e 0 de rolagem lateral nas 12 combinações. [Partitura desktop](creation-b-frontend-motion/partitura-desktop.png), [partitura mobile 390](creation-b-frontend-motion/partitura-mobile-390.png) [partitura-para-palco.png](creation-b-frontend-motion/partitura-para-palco.png) e a [captura completa](creation-b-frontend-motion/desktop-full.png) foram refeitas.
  - **Canvas em alta densidade.** O backing store passa a seguir tamanho CSS × `devicePixelRatio`, mantendo o espaço lógico 600×450. Antes, o canvas ficava em 1× e esticado: o mesmo defeito corrigido na SONDA.
  - **Dados de duração:** adicionados à programação fictícia.
- **Artefatos:** [Partitura desktop](creation-b-frontend-motion/partitura-desktop.png) · [Partitura mobile 390](creation-b-frontend-motion/partitura-mobile-390.png) · [index.html](creation-b-frontend-motion/index.html) · [Desktop Hero Pav 01](creation-b-frontend-motion/desktop-hero.png) · [Prova Morph Direto 0→2](creation-b-frontend-motion/morph-0-to-2-mid.png) · [Desktop Pav 02 (16+16)](creation-b-frontend-motion/desktop-pav2.png) · [Desktop Pav 03 (24+8)](creation-b-frontend-motion/desktop-pav3.png) · [Desktop Completo](creation-b-frontend-motion/desktop-full.png) · [Mobile 390](creation-b-frontend-motion/mobile-390.png) · [Mobile 390 Pav 02](creation-b-frontend-motion/mobile-390-pav2.png)
