# Ofício gráfico, tipografia e repertório

Este guia existe para ampliar o repertório estético e orientar decisões visuais — não para impor fórmulas fixas.

## 1. Filosofia visual antes de layout

Inspirado no princípio de concepção estética prévia, separe **o que a peça sente** de **onde cada caixa fica**:
- **Escultura & Massa:** blocos cromáticos ou tipografia monumental ocupando 70–95% da largura, em contraste radical com informações secundárias quietas e nítidas.
- **Silêncio & Matéria:** fotografia ou textura tátil dominando o quadro, grande espaço negativo que organiza o olhar e tipografia contida, quase sussurrada.
- **Profundidade em camadas:** em vez de "foto em cima, texto embaixo", faça tipografia e objeto habitarem o mesmo espaço físico — texto atrás de um recorte com oclusão controlada, sombra real da cena caindo sobre as letras (`mix-blend-mode: multiply`), luz coerente entre fotografia e grafismo.
- **Eixos combinatórios:** combine intencionalmente **função da peça** (herói fotográfico, cartaz tipográfico, metáfora visual, cena atmosférica, minimalismo editorial) × **meio** (fotografia editorial, impressão tátil/grão, vetor autoral, grafismo suíço) × **temperatura cromática** × **densidade**.

## 2. Tipografia como voz e arquitetura

- **Personalidade antes de neutralidade:** prefira uma família com caráter claro — ou no máximo duas com contraste estrutural real (letreiro + manual técnico, manuscrito + tabela, gravado + impresso). Tire o contraste do assunto e da marca, não de um par de fontes da moda. Evite misturar duas fontes parecidas da mesma categoria.
- **Escala dramática:** use relações claras entre níveis (`1.333`, `1.414`, `1.5`, `1.618`). Em cartazes e peças sociais, a manchete precisa parar o olho à distância; não deixe título, subtítulo e preço com pesos parecidos.
- **Acabamento óptico (pontos de partida, não valores fixos):**
  - Títulos display condensados ou pesados costumam ganhar presença com entrelinha justa (ex.: `0.88–0.98`) e leve ajuste negativo de tracking, enquanto famílias largas, serifas delicadas ou títulos poéticos podem pedir respiro positivo — sempre verifique visualmente se palavras não colam e se acentos do português (`Á`, `Ã`, `Ç`, `É`) não tocam a linha acima.
  - Preços e tabelas se beneficiam de `font-variant-numeric: tabular-nums`; variações de escala entre moeda, inteiro e centavos ajudam na leitura quando combinam com a linguagem da peça.
  - Em peças para celular (base 1080 px), lembre que o telefone exibe a arte perto de ~360 px (1/3 da largura); confira o conforto real de leitura nessa escala e prefira editar a copy a comprimir texto essencial até perder nitidez.
- **Superfície e luz:** cor chapada é linguagem legítima (cartaz, serigrafia, sinalização); textura só entra quando a peça imita ou usa matéria. Nesse caso, grão fotográfico sutil (`feTurbulence` em 3–5% `overlay`), sombras de contato reais ou degradês ópticos ancorados na luz da foto unem tipografia e imagem em um único objeto.

## 3. Calibração anti-clichê (tells de peça genérica ou de IA)

Nenhum elemento abaixo é proibido quando o briefing o pede, mas usá-los por hábito produz resultado indistinguível de template:

| Tell comum | Por que enfraquece | Alternativa com intenção |
| --- | --- | --- |
| Eyebrow em CAIXA ALTA espaçada + `A · B · C` no topo | Sinal imediato de template automatizado | Assinatura limpa da marca em caixa mista ou integrada à composição |
| Foto centralizada + barra preta/card glassmórfico no rodapé | Separa o produto da oferta como dois mundos colados | Dirigir ou enquadrar a foto para que a própria sombra/espaço negativo acolha o texto |
| Callouts técnicos com setinhas/bolinhas e mira HUD | Polui o produto, duplica informação e encolhe o herói | Mostrar o detalhe por escala, corte macro ou texto conciso sem linhas de diagrama |
| Botão neon com drop-shadow e seta `→` automática | Cara de banner SaaS genérico | CTA integrado à paleta e à tipografia da peça (pílula limpa, bloco seco ou link editorial) |
| Repetir o mesmo dado em 3 lugares (`600 mL` no topo, meio e base) | Mata a hierarquia e gera ruído | Cada informação cumpre um papel único na leitura |
| `Impact`, `Arial` ou `Inter` uniforme por preguiça de motor | Anula a voz da campanha | Usar famílias com desenho real (fontes da marca ou OFL via HTML/CSS/SVG) |

## 4. Repertório curado (por que as decisões funcionam)

Observe os mecanismos, nunca copie composições ou assets:
- **Voz tipográfica elástica (*The Public Theater*, Pentagram):** escalas extremas e contrapeso de pesos transformam palavras curtas em presença física de rua, sem depender de ilustração.
- **Arquitetura de luz e cor (*Luis Barragán* / fotografia still-life editorial como *Marius Persson*):** planos cromáticos saturados cortados por sombra solar dura criam simultaneamente atmosfera e zonas naturais de contraste para texto, sem caixas artificiais.
- **Unidade de objeto e ritmo (*Tribeca*, Pentagram; *Art Jeju*, Ordinary People):** um único verbo ou fenômeno físico do assunto organiza o cartaz, a tipografia e o movimento.
- **Contenção editorial (*fotolivros japoneses* / design suíço):** deixar 40–60% do quadro livre amplifica a autoridade do produto e torna cada palavra impossível de ignorar.

## 5. Regra subtrativa antes da entrega

Ao olhar a primeira prova no tamanho real de consumo:
1. Identifique o que o olho vê em **1º, 2º e 3º lugar**. Se tudo disputa atenção, reduza.
2. Remova um elemento decorativo (linha, selo, rótulo repetido, fundo secundário) e veja se a peça respira melhor.
3. Refine o que já existe (kerning, margem óptica, contraste real sobre pixels da foto, fidelidade exata de cada palavra e número) em vez de empilhar novos grafismos.
