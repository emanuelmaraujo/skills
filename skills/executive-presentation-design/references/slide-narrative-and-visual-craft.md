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

## 3. Variedade de composições

Uma pergunta por slide decide a composição: o que a pessoa precisa **ver** para acreditar no título? Seis pontos de partida em `assets/decks/`, cada um com um mecanismo que se leva para outro assunto. O `build` acusa imagem, paleta, fonte, frase e posição que ainda sejam do original:

| `--like` | Gênero | Mecanismo reaproveitável |
| --- | --- | --- |
| `escola` | decisão executiva | foto do problema na capa com a decisão pedida; campo de 1.240 pontos; rota desenhada sobre a mesma foto antes e depois (Morph); custo dito sobre a foto de quem o paga |
| `anil` | comercial | um objeto que muda de estado a cada slide (a mancha some); barras empilhadas com o rótulo dentro; tabela de planos sem cartões |
| `rios` | aula | uma faixa nativa que sai de um slide e entra no próximo na mesma altura (`push`); comparação pela espessura; pergunta com resposta no clique; tarefa |
| `gomo` | lançamento | recorte do produto sobre a palavra; aberto e fechado na mesma cota (Morph); macro com chamadas |
| `caroco` | pitch | retícula de uma tinta sobre fundos chapados; gráfico de área que sangra; conta escrita em corpo de título |
| `noite` | narrativa | a mesma cena em estados, cada um repintado sobre a mesma imagem de referência (acesa, metade, escura, estrelada); um slide quase vazio para a pausa |

- O limite do pedido vence o roteiro: passou, funda ou corte (`<meta name="pedido" content="max=7; lang=pt-BR; notes=all">`). No máximo dois slides com a mesma composição. Alterne sangria total, campo chapado e página de dados.
- Maior e menor corpo na razão de 5:1 ou mais. Um número gigante por deck prova; em todo slide, vira maneirismo.
- A imagem mostra o que o texto afirma: capacete "fechado" ao lado de uma foto dele aberto derruba o argumento.
- O título não passa do fato: "pelo menos uma vez por semana" não é "toda semana"; estimativa com faixa não vira "mais que". Refaça a conta de toda comparação e diga a base. Dado fictício ou simulado fica marcado no slide.

## 4. Produzir o `.pptx`

Teste curto de cada caminho (n=1; Slidev não foi testado):

| Caminho | Serve para | Limite visto |
| --- | --- | --- |
| **`scripts/deck.py`** (HTML/SVG para objetos nativos) | deck novo | composição vista antes de exportar; sem sombra, desfoque nem gradiente radial nativos (vão na imagem) |
| `python-pptx` direto | editar template do cliente | posiciona às cegas; sem fonte embutida, Morph nem layouts próprios sem XML à mão |
| `pptxgenjs` | gerar em lote | mestre e placeholders bons; cores do tema presas às do Office, sem fonte embutida nem transição |
| Slidev/HTML | apresentar do navegador | não é editável no PowerPoint; só se o usuário pedir |

- O contrato do HTML está no cabeçalho de `deck.py`. Escreva em 960x540, posição absoluta, um `<section>` por slide.
- Peso de fonte fora de 400/700 vira família própria: `deck.py font Arquivo.ttf --name "Nome Forte" --wght 800 --out fonts/x.ttf`. Só fontes cuja licença permita embutir.
- Recorte: gere sobre verde liso e remova por cor, tirando o verde da borda. Retícula ou uma tinta só: PNG com transparência, recolore pelo fundo do slide.
- Notas são fala: frase curta, pergunta à sala, `[ação]` entre colchetes.
- Em template: não use `text_frame.text = "..."` (apaga estilos); edite `run.text`. Em `pptxgenjs`, cor com `#` ou 8 dígitos corrompe o arquivo.

## 5. Checklist de QA visual (após renderizar slides em PNG)

- Zero sobreposição entre texto, formas, gráficos e rodapé.
- Nenhum texto vazando da caixa ou truncado na borda.
- Exporte o fechamento e os slides vizinhos no tamanho final. Compare as miniaturas lado a lado e recorte as bordas em escala real. Se um elemento exclusivo do fechamento aparecer em outro slide, confira o mestre e a camada compartilhada. Depois de corrigir, exporte a sequência inteira novamente.
- Margens consistentes e alinhamento óptico entre slides consecutivos.
- Corpo de texto legível: 18 pt ou mais ao vivo, 13–14 pt em leitura, 12 pt em fonte e rodapé.
- Nenhuma caixa vazia de template, nenhum placeholder esquecido e contraste suficiente em fundos claros e escuros.

## Quando o cliente compra uma mudança no ambiente

Mostre onde a proposta entra na rotina do comprador. Uma foto ampla pode tornar o resultado desejável. Um detalhe da execução pode responder quem fará o trabalho. Teste a abertura sem o título e pergunte qual serviço a imagem sugere. Se a sala chama atenção e o serviço passa despercebido, mude o enquadramento ou explicite o benefício na chamada. Identifique simulações como tais.
