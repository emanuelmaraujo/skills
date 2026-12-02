# Tipografia Profissional, Lettering Autoral, Curvas Bézier e Lockups

Repertório profundo para wordmarks autorais, lettering, customização de glifos, ligaturas, acentuação em português e construção vetorial com rigor de fundição tipográfica (*Glyphs Handbook*, *Letterform Archive*, *Plau*, *Fabio Haag Type*, *BP&O*).

## 1. Anatomia, Esqueleto e Voz das Letras

Antes de estilizar o contorno externo, defina o **esqueleto** (a linha central que uma ferramenta de escrita percorreria) e o **modelo de contraste**:
- **Translação (pena chata / caligráfico humanista):** contraste nasce do ângulo fixo da pena — diagonais e curvas ganham calor humano, fluxo orgânico e eixo inclinado (ótimo para marcas culturais, editoriais, artesanais, gastronomia, moda autoral).
- **Expansão (pena flexível / Didone / moderno):** pressão varia nas hastes verticais — contraste alto, eixo vertical, elegância dramática e presença de luxo (atenção: fios finíssimos exigem corte óptico dedicado em escalas pequenas).
- **Modulação reversa / experimental / vernacular:** horizontais mais pesadas que verticais ou traços inspirados em letreiros populares/cartazes brasileiros (como a escola de *lettering popular* e fundições brasileiras contemporâneas) — altíssima memorabilidade quando enraizados na cultura da marca.
- **Monolinear e neo-grotesco / geométrico:** racionalidade e clareza industrial — mas exatamente por serem o padrão do mercado digital, exigem **intervenção estrutural real** (proporção, junções, terminais, ligaturas ou ritmo de contraformas) para não parecerem uma fonte genérica digitada.
- **Terminais e junções carregam a personalidade:** um corte horizontal seco, um corte angulado a 30°, um terminal em gota/lágrima, uma saída em flaire sutil ou uma *ink trap* esculpida mudam completamente o temperamento da palavra sem precisar pendurar enfeites sobre as letras.

## 2. Construção Profissional de Curvas Bézier (Princípios do Glyphs)

**Jamais confunda quantidade de paths SVG com qualidade tipográfica.** Uma letra desenhada com precisão de fundição obedece cinco leis geométricas que eliminam curvas "moles", caroços e deformações:

1. **Dois pontos de controle (alças) por segmento + "Triângulo Mágico":** cada segmento curvo usa duas alças Bézier contidas dentro do triângulo virtual formado pelos dois nós e pela interseção das extensões das alças. **Alças nunca se cruzam** nem atravessam a linha de extensão da alça oposta — cruzamentos criam dobras invisíveis, cúspides e artefatos de rasterização.
2. **Âncoras nos extremos (Extremum Points):** coloque nós sobre a curva nos pontos absolutos mais alto, mais baixo, mais à esquerda e mais à direita de cada arco, com alças estritamente horizontais ou verticais. Isso garante controle limpo de tensão, silhueta nítida em telas e compatibilidade para morphing ou interpolação de pesos.
3. **Nós obrigatórios em pontos de inflexão:** sempre que uma curva inverte de côncava para convexa (ex.: a espinha do `S`, pernas fluidas de `R`/`K`, til `~`, ligaturas sinuosas), coloque um nó sobre a curva no ponto exato de inflexão (curvatura zero). Forçar um "S" dentro de um único segmento cúbico gera instabilidade visual.
4. **Harmonia de curvatura (G2 — zero *kinks*):** mesmo em nós "suaves" (tangentes colineares), uma alça muito longa encontrando uma alça muito curta gera um calombo visual (*kink*). Equilibre a razão de comprimento das alças nos dois lados do nó — deslize o nó mantendo as alças estáveis até a aceleração da curva parecer fluida.
5. **Modulação óptica de diagonais, curvas e junções:**
   - **Horizontais ~5–12% mais finas que verticais** para empatar o peso percebido.
   - **Diagonais (`A, V, W, Y, K, N, Z`):** ajuste a espessura óptica (diagonais descendentes costumam sustentar peso cheio; ascendentes e encontros agudos aliviam na junção interna para não formar manchas escuras).
   - **Contraformas internas equilibradas:** em letras como `a, e, o, d, g, R, B`, o volume de ar interno comanda a legibilidade — uma contraforma sufocada mata a letra antes mesmo da escala de favicon.
   - **Direção consistente de contorno:** contorno externo e vazados internos em sentidos opostos (ou `fill-rule="evenodd"` limpo), com contagem de nós compatível caso o wordmark participe de morphing em `logo-animation`.

## 3. Quatro Níveis de Propriedade Tipográfica

Uma fonte de prateleira sem ajuste pode ser digitada por qualquer concorrente. Eleve a propriedade na medida certa para o projeto:
1. **Ritmo de sidebearings e kerning óptico sob medida:** equalizar o *volume visual de ar* entre cada par — letras retas (`H, I, N`) pedem mais folga que redondas (`O, C, S, e`), e diagonais abertas (`A, V, W, Y, T, L, P`) exigem compensação dedicada para não abrir buracos no meio da palavra.
2. **Intervenções cirúrgicas integradas (nunca enfeite colado):** redesenhar 1–3 letras-chave, esculpir uma **ligatura natural** (ex.: `fi`, `ra`, `st`, `oo`, `ar` compartilhando haste ou terminal), ajustar ângulos de terminais ou proporções de barra — **a intervenção deve parecer nascida da própria anatomia da letra**, nunca um bloco colorido solto acrescentado no fim.
3. **Redesenho coerente da palavra inteira:** unificar esqueleto, eixo de contraste, terminais, aberturas e ritmo em todos os glifos (com ferramentas como `OpenType.js`, `FontTools`, `Paper.js`, `Inkscape` ou desenho Bézier manual sobre fonte licenciada).
4. **Lettering autoral do zero:** construir a palavra inteira sobre uma lógica caligráfica, modular, arquitetônica ou ilustrativa irreproduzível por qualquer fonte comercial — explorando rascunhos visuais ou geração exploratória antes da reconstrução limpa em Bézier.

**Regra do eco (não da duplicação):** quando houver símbolo + wordmark, faça a tipografia *ecoar* sutilmente um DNA do símbolo (uma inclinação de terminal, o grau de contraste, o ritmo de contraforma) — nunca repita a forma literal do símbolo dentro de cada letra.

## 4. Acentuação em Português e Tamanhos Pequenos

- **Diacríticos pt-BR tratados como glifos de primeira classe:** nunca improvise retângulos soltos sobre vogais.
  - **Cedilha (`ç` / `Ç`):** ancore organicamente na base do `c`, com peso ligeiramente afinado na junção e altura controlada para não colidir com linhas inferiores.
  - **Til (`ã`, `õ`):** respeite o contraste caligráfico da fonte (extremos mais finos, centro modulado, pontos de inflexão limpos) e calibre a largura conforme a largura da vogal (`a` vs. `o`, minúscula vs. maiúscula).
  - **Agudo, grave e circunflexo (`á, é, í, ó, ú, à, â, ê, ô`):** alinhe pelo centro óptico da letra (não apenas caixa matemática), com ângulo coerente ao eixo da fonte e altura levemente compactada em caixa alta para não explodir a entrelinha.
- **Corte óptico para tamanhos pequenos:** em versões reduzidas (favicon, header mobile, selo), abra contraformas e aberturas (`c, e, s, a`), reduza o contraste extremo entre grosso e fino e solte ligeiramente o espaçamento.
- **Nunca distorça tipografia:** jamais aplique `scaleX`/`scaleY` desigual sobre letras — isso quebra instantaneamente a relação entre hastes verticais e horizontais. Evite também tracking exagerado em caixa baixa, que destrói a silhueta contínua da palavra.

## 5. Anatomia de Lockups e Licenciamento

- **Assinaturas responsivas:** horizontal (headers/sinalização), empilhada (áreas quadradas/embalagem), wordmark isolado (muitas marcas fortes — como *Collins*, *Letterform Archive* e referências brasileiras da *Plau* e *Fabio Haag* — têm no próprio wordmark o símbolo principal, dispensando um ícone à parte), símbolo/monograma isolado quando justificado (~60–70% em tiles/avatares) e corte compacto 16–24 px.
- **Licenciamento e distribuição:** confirme se a licença da fonte base autoriza modificação e uso em logo/marca registrada (OFL/Apache/MIT ou licença comercial explícita). Guarde a proveniência no master editável e entregue a distribuição final convertida em curvas puras (zero `<text>` vivo).
