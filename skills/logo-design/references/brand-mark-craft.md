# Ofício de Símbolos, Semiótica, Geometria e Correções Ópticas

Repertório profundo de design de marcas sintetizado de prática profissional de identidade e recuperado da referência original `kaankiziltug/logo-design-skill` (MIT). Use como instrumento de julgamento e refinamento, nunca como receita mecânica.

## 1. Modelo Mnemônico e Semiótica de Marca

As pessoas decodificam e memorizam um símbolo em uma ordem previsível:
1. **Silhueta e cor:** o primeiro gancho de memória. Um contorno singular e uma decisão cromática proprietária vencem qualquer detalhe interno complexo.
2. **Continuidade cultural / histórica:** a forma situa a marca no tempo (editorial clássico, industrial, contemporâneo, artesanal, técnico).
3. **Associações aprendidas:** signos culturais (cruz, escudo, folha, seta) leem rápido, mas exigem uma forma fresca para não virarem clichê invisível.
4. **Ressonância emocional:** construída pela consistência ao longo do tempo — o logo fornece atitude e recipiente; a experiência do produto preenche o significado.

**Princípios semióticos práticos:**
- **Relevante, não literal:** evoque o atributo, a tensão ou a consequência do negócio em vez de desenhar o objeto óbvio do setor (dente para dentista, xícara para cafeteria, globo para consultoria). Exceção legítima: quando o próprio nome é um objeto concreto e uma redução geométrica inventiva cria atalho imediato de memória.
- **Um só conceito (teste de uma frase):** se o símbolo exige um parágrafo para ser explicado, há ideias demais competindo. Um pequeno quebra-cabeça visual (figura-fundo, dupla leitura sutil) recompensa o olhar; um enigma opaco falha.
- **Simples ≠ genérico (e minimalismo geométrico ≠ lei universal):** uma marca pode ser reduzida, caligráfica, ilustrativa, emblemática, orgânica ou até um mascote icônico — o critério é *especificidade memorável e integridade na escala real*, não redução geométrica a qualquer custo.
- **Antídoto à armadilha do SVG programado:** modelos de código tendem a produzir círculos recortados, quadrados arredondados estilo ícone de app com uma inicial dentro, hexágonos e barras coloridas soltas simplesmente porque são fáceis de digitar em `<svg>`. Essas formas **não são proibidas**, mas exigem justificativa conceitual inevitável e execução suficientemente singular para se destacarem sem texto explicativo longo.
- **Critique o logo nu primeiro:** avalie a marca isolada sobre fundo neutro (P&B/alto contraste) **antes** de colocá-la em embalagens, placas de latão ou mockups — mockups sedutores frequentemente mascaram símbolos fracos ou wordmarks sem caráter.
- **Teste da familiaridade:** se a solução parece imediatamente familiar e você sabe que não a criou antes, provavelmente ecoa uma marca existente — descarte ou transforme radicalmente.

## 2. Escolha Estratégica do Tipo de Marca

| Tipo | Quando brilha | Risco principal |
| --- | --- | --- |
| **Wordmark (logotipo)** | Nome curto/distintivo (geralmente ≤ 8–10 letras), marca nova que precisa fixar o nome sem ensinar um símbolo à parte | Ficar genérico se usar fonte padrão sem customização |
| **Monograma / Lettermark** | Nomes longos, compostos ou tradicionais (moda, arquitetura, instituições) | Iniciais entrelaçadas sem significado próprio exigem muita exposição |
| **Letterform (letra-símbolo)** | Apps, tecnologia, avatares compactos e favicons | Muitas marcas dividem a mesma inicial — a distinção precisa viver na construção |
| **Pictórico** | Nome ou história com objeto/animal/forma natural icônica | Literalismo de clipart ou excesso de detalhes que morrem em 16 px |
| **Abstrato** | Negócios diversificados ou conceitos intangíveis (fluxo, precisão, conexão) | Exige repetição e contexto forte para carregar significado |
| **Espaço negativo** | Duas silhuetas simples e conceitualmente ligadas compartilhando uma borda (efeito Gestalt) | Forçar a leitura; sempre garantir que a forma principal já funcione sozinha |
| **Emblema / Selo** | Tradição, pertencimento, artesanato, clubes, instituições | Perde leitura rapidamente em tamanhos pequenos (planejar versão interna reduzida) |
| **Combinado (símbolo + wordmark)** | Maioria das novas marcas (permite separar o símbolo após ganho de reconhecimento) | Juntar um símbolo fraco com uma tipografia fraca esperando que se salvem |

*Insight empírico de repertório:* em marcas digitais com símbolo + assinatura completa, a grande maioria dos lockups horizontais é larga (> 2,5:1) enquanto ~75% dos símbolos isolados vivem próximos do quadrado (0,8:1 a 1,25:1). Em tecnologia, azul + hexágono + sans geométrica em caixa baixa é camuflagem pura — sair desse território já gera distinção imediata.

## 3. Correções Ópticas Essenciais (O que Separa o Bom do Memorável)

A matemática pura frequentemente *parece* errada ao olho humano. Aplique na fase de refinamento final:

1. **Overshoot (ultrapassagem óptica):** formas redondas e pontiagudas parecem menores que formas retas da mesma altura. Estenda arcos ~1–3% além da linha-base/altura de caixa alta, e vértices agudos (triângulos, ápices de `A`, `V`, `M`) ~3–6%.
2. **Bone effect (efeito osso em cantos arredondados):** onde um arco circular encontra uma reta tangencialmente (cápsulas, `rect rx`), o segmento reto parece "pinçado" para dentro. Substitua arcos rígidos por curvas de curvatura contínua (estilo *squircle* / superelipse com alças Bézier mais longas saindo ~1,3× antes do canto) quando a curva for protagonista.
3. **Irradiação (negativo parece mais grosso):** formas claras sobre fundo escuro "expandem" visualmente no olho e na tela. Crie uma **variante negativa ligeiramente afinada** (~2–5% de espessura) e compare lado a lado com a positiva até o peso óptico empatar.
4. **Horizontais vs. verticais e armadilhas de tinta (*ink traps*):** traços horizontais parecem mais pesados que verticais idênticos — afine horizontais em ~5–10% em letras e marcas geométricas. Onde traços se encontram em ângulos agudos, alivie ligeiramente a espessura na junção para evitar manchas escuras em tamanhos pequenos.
5. **Centro óptico e massa visual:** o centro percebido fica ligeiramente acima do centro geométrico. Formas assimétricas (triângulo apontando à direita, curvas pesadas de um lado) devem ser centralizadas pelo **centro de massa visual**, não pela bounding box.
6. **Equivalência de área:** círculos, quadrados e triângulos com a mesma caixa não parecem do mesmo tamanho — ajuste a olho (círculo ligeiramente maior que quadrado; triângulo ainda maior).

## 4. Dinâmica Formal, Espaço Negativo e Dimensão

- **Equilíbrio e tensão intencional:** simetria espelhada transmite estabilidade institucional, mas pode parecer mecânica; uma assimetria controlada (um corte, uma mudança de ritmo ou cor) cria movimento. Ângulos limpos e intencionais (`0°`, `15°`, `30°`, `45°`, `60°`, `90°`) evitam aparência de erro acidental (`1–2°` fora do eixo lê como desalinhamento).
- **Desenhe o espaço negativo primeiro:** em marcas de figura-fundo, resolva primeiro a silhueta escondida (seta, letra, objeto) e construa as massas positivas ao redor dela. Garanta aberturas/vãos mínimos (~≥ 1/32 da largura do símbolo) para não fecharem em 16–32 px.
- **Paradoxos visuais e profundidade plana:** figuras impossíveis, dobras isométricas, 2–3 planos tonais planos ou sobreposição de camadas criam volume sem depender de efeitos 3D fotorrealistas que falham em impressão ou monocromático. Sempre prove uma versão plana em 1 cor.
- **Dispositivos de visibilidade:** quando o símbolo não inverte bem ou precisa viver sobre fotografia/fundos ruidosos, defina um dispositivo gráfico proporcional ao logo (contorno externo limpo ou contêiner quadrado/circular proporcional à forma do símbolo).
- **Revisão com olhos frescos (método dialético):** salve iterações lado a lado sem sobrescrever; compare pares; espelhe horizontalmente; gire 90°/180°; borre (squint test) e reduza a 16 px para caçar proporções frouxas e leituras indesejadas.

## 5. Construção Vetorial Limpa (SVG de Produção)

- **Canvas e precisão:** trabalhe em `viewBox` inteiro limpo (ex.: `0 0 256 256` ou `0 0 512 512` para símbolos; altura consistente para lockups), com coordenadas inteiras ou 1–2 casas decimais e unidade de grade coerente para acabamento — lembrando que **a grade serve para refinar a ideia, nunca para engessar uma curva orgânica que já está certa**.
- **Poucos nós, âncoras nos extremos:** coloque âncoras Bézier nos extremos horizontais/verticais das curvas (alças ortogonais) e use arcos `A` para segmentos circulares exatos. Excesso de pontos cria ondulações.
- **Vazados reais e contornos fundidos:** construa vazados com `fill-rule="evenodd"` (ou subpaths em sentido inverso) em um único `<path>` em vez de pintar formas brancas por cima; evite `<mask>` e `<filter>` no master final para compatibilidade com recorte, bordado e impressão.
- **Traços e fontes no master final:** converta/expanda traços para formas preenchidas quando o destino exigir fidelidade absoluta de escala, e **nunca entregue `<text>` vivo no master de distribuição final** (use paths/curvas desenhadas ou convertidas).
- **Passada de ofício (onde marcas geradas por IA mais falham):** (1) *Teste da letra* — toda letra modificada continua legível de imediato? (2) *Junções* — zero entalhes, caroços ou fendas acidentais onde traços se encontram. (3) *Teste de pares* — coloque o símbolo ao lado de 3–4 marcas exemplares na mesma escala e avalie se possui o mesmo nível de resolução formal.
