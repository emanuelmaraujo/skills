# Narrativa de Slides, Design Editorial e Engenharia PPTX

Referência sob demanda para `executive-presentation-design`.

## 1. Calibração pelo modo de uso (Apresentação falada vs. Deck de leitura)

| Dimensão | Apresentação ao vivo (sala / videoconferência) | Deck de leitura assíncrona (pre-read / conselho) |
| --- | --- | --- |
| **Densidade textual** | Baixa: título de ação + 1 visual/tabela central + poucos pontos curtos | Moderada: autoexplicativo com breves anotações e conclusões claras, ainda escaneável |
| **Papel das notas** | Ricas (fala do apresentador, transições, respostas a objeções) | Opcionais (o essencial precisa estar legível no próprio slide) |
| **Apêndice** | Slides de backup preparados para Q&A (detalhe técnico, sensibilidade financeira) | Tabelas completas e metodologia no apêndice numerado |

## 2. Teste do Título de Ação (Action Title)

- **Fraco (tópico):** *"Análise de Chamados de TI — 1º Trimestre"* (obriga a diretoria a adivinhar qual é a conclusão).
- **Forte (ação/conclusão):** *"Três causas concentraram 62% dos chamados no 1º tri; automatizá-las libera 140 h/mês da equipe"* (o visual abaixo apenas comprova o título).
- **Teste do "So What?" em 60 segundos:** leia apenas os títulos dos slides em sequência. Se o executivo entender o problema, as evidências, as opções e a decisão pedida apenas pelos títulos, a narrativa está sólida.

## 3. Variedade de composições (fim da fadiga de bullets)

Alterne layouts conforme a estrutura lógica do conteúdo:
1. **Capa / Divisória limpa:** contexto, data, autor e classificação (Confidencial / Interno).
2. **Resumo Executivo (BLUF):** decisão pedida em destaque + 3 pilares numéricos/evidências + próximos passos.
3. **Gráfico + Comentário (65% visual / 35% leitura):** gráfico nativo decluttered à esquerda, 2–3 takeaways curtos com destaque numérico à direita.
4. **Comparativo de alternativas (Tabela enxuta):** linhas = critérios decisivos, colunas = opções (com recomendação sutilmente destacada e trade-off explícito).
5. **Fluxo / Roadmap por horizontes:** 3–4 fases horizontais limpas (Agora / Próximo / Depois) com marcos e donos.
6. **Slide de Riscos e Mitigações:** apenas os riscos materiais com plano objetivo e dono (não uma parede de 20 linhas).

## 4. Regras técnicas críticas ao gerar `.pptx`

### Usando `pptxgenjs` (Node.js)
- Defina `pres.layout` antes dos slides (`LAYOUT_16x9` = `10" × 5.625"`; `LAYOUT_WIDE` = `13.333" × 7.5"`).
- **Cores hex SEM `#` e SEM canal alfa (6 dígitos apenas):** `"1B365D"` — `"#1B365D"` ou 8 dígitos corrompem o arquivo! Use `transparency` (0–100) em preenchimentos e `opacity` (0–1) em sombras.
- Nunca reutilize o mesmo objeto de opções/sombra em duas chamadas (`pptxgenjs` muta o objeto para EMU).
- Sombras devem ter `offset >= 0` (negativo corrompe o arquivo).
- Em listas, use `bullet: true` e `breakLine: true` em cada item (exceto o último); nunca digite `•` literal.
- Em gráficos nativos empilhados (`stacked`), use `dataLabelPosition` como `ctr`, `inEnd` ou `inBase` — `outEnd` corrompe o PPTX. Em gráficos combinados com eixo secundário, declare tanto `valAxes` quanto `catAxes`.
- Notas do apresentador vão sempre em `slide.addNotes("...")`.

### Usando `python-pptx`
- Defina coordenadas explícitas em `Inches(...)` ou `Cm(...)` dentro de margens seguras (ex.: `≥ 0,5"` nas bordas, acima do rodapé).
- Não atribua `text_frame.text = "..."` ao editar slides de template (isso apaga estilos de runs); edite `run.text` preservando fonte/cor.
- Evite `python-pptx` com imagens SVG/EMF diretas (rasterize vetores para PNG em alta resolução ≥ 256–300 DPI quando necessário).
- Se manipular XML diretamente, use `defusedxml` (evita perda de namespaces e vulnerabilidades XXE).

## 5. Checklist de QA visual (após renderizar slides em PNG)

- Zero sobreposição entre texto, formas, gráficos e rodapé.
- Nenhum texto vazando da caixa ou truncado na borda.
- Margens consistentes e alinhamento óptico entre slides consecutivos.
- Corpo de texto legível (geralmente ≥ 13–14 pt em corpo, ≥ 10–11 pt em rodapé/fonte; nunca microtexto ilegível).
- Nenhuma caixa vazia de template, nenhum placeholder esquecido e contraste suficiente em fundos claros e escuros.
