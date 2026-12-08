# Direção criativa: Tara S1, landing de pré-venda

Escolhi a rota **A, "Tudo começa no zero"**. A página funciona como o visor da balança: o leitor rola a tela e acompanha um preparo, do zero até a reserva. Da rota C uso só a seção de oferta, apresentada como a ficha do primeiro lote. O documento abaixo traz tudo o que é preciso para construir a página. Ainda falta confirmar alguns itens com a Tara, que estão listados na seção 6.

---

## 1. O ponto de partida

**O que o produto significa**
- **Funcional:** a balança tira o "mais ou menos" do preparo. Mostra 0,1 g e responde em 0,2 s, e o cronômetro começa sozinho quando caem as primeiras gotas no filtro.
- **Emocional:** dá a sensação de controle e permite repetir o café que deu certo.
- **Cultural:** "tara" é o gesto de zerar a balança, e todo preparo começa por ele. No português do Brasil, "ter tara por algo" também quer dizer ser obcecado por aquilo.
- **Comercial:** são quatro pessoas em Campinas e um primeiro lote de 300 unidades. Na pré-venda a balança custa R$ 890 (R$ 200 a menos que os R$ 1.090 depois do lançamento), e a cobrança só acontece no despacho.

**A tensão:** a Tara pede confiança numa marca que ainda não tem nenhuma prova social. Não há avaliações, imprensa nem parceiros. As provas disponíveis são o próprio comportamento da balança e um risco financeiro zero para quem reserva. Por isso a página deve **mostrar a balança funcionando**, em vez de pedir que acreditem nela.

**A leitura óbvia, que fica de fora de propósito:** fundo escuro e marrom, grãos, vapor, foto de V60 e a frase "precisão em cada gota". Qualquer marca de balança poderia assinar isso.

---

## 2. As rotas consideradas

| | Rota | Sobre o que é | Título | Por que não foi a escolhida |
|---|---|---|---|---|
| **A ✅** | **Tudo começa no zero** | O gesto e o tempo de um preparo; o nome da marca é o primeiro passo | "Tudo começa no zero." | **Escolhida** |
| B | Caderno de preparo | O tempo longo: cada café registrado ensina o próximo | "O café de ontem ensina o de amanhã." | Gira em torno do app, que é **opcional**. Tiraria o foco da balança e poderia sugerir que o app é necessário. |
| C | Lote 001 | O fabricante e o dinheiro: 300 unidades, quatro pessoas, cobrança só no despacho | "300 balanças. Nenhuma cobrança antes de sair de Campinas." | É forte e honesta, mas não demonstra o produto. Quem chega de um vídeo curto quer ver a balança em ação primeiro. **Entra como apoio na seção da oferta.** |
| D | Tara por café | A cultura e a gíria: obsessão por 0,1 g | "Para quem tem tara por 0,1 g." | Tem personalidade, mas o duplo sentido pode soar malicioso e prender a marca a uma piada logo no primeiro produto. O custo de reputação não compensa sem validação. |

**Por que a A vence**
1. **Ninguém mais pode dizê-la sem mudar nada.** "Tara" é o botão que zera a balança e também o nome da empresa. O conceito é a própria marca.
2. **Continua guiando a página depois da primeira tela.** Cada etapa do preparo (tara, dose, primeiras gotas, despejo, fim) revela a especificação que importa naquele momento. A página fica sem a grade genérica de ícones de especificações.
3. **Substitui a prova social que não existe** por uma demonstração do comportamento real: 0,1 g, 0,2 s e cronômetro automático.
4. **Combina com o celular e com quem chega de vídeo curto.** Rolar a tela vira o gesto de despejar a água.

---

## 3. A direção escolhida em detalhe

### Ideia em uma frase
A página é o visor da Tara S1: começa em **0,0 g · 00:00** e, conforme a pessoa rola, passa por um preparo inteiro até chegar à reserva.

### Assinatura (onde a ousadia é gasta)
- **O leitor do visor** mostra peso e tempo em numerais segmentados desenhados em SVG. Na primeira tela ele é enorme; ao rolar, encolhe e vira uma barra fixa que acompanha a página toda.
- **O atraso de 0,2 s:** o número segue a rolagem com uma latência de 200 ms e avança em passos de 0,1 g. A especificação aparece no comportamento da página, e não só no texto.
- **O cronômetro dispara sozinho** quando a primeira gota desenhada toca o filtro.

Todo o resto da página é contido, para que essas três coisas se destaquem.

### Tipografia (sem fontes externas)
- **Texto e títulos:** `system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`. Títulos com peso 700, entrelinha 1,0–1,05 e espaçamento de letras −0,02em. Texto corrido com peso 400, 17–18 px, entrelinha 1,5.
- **Dados e rótulos técnicos:** `ui-monospace, "SF Mono", "Cascadia Mono", "Roboto Mono", Menlo, Consolas, monospace` com `font-variant-numeric: tabular-nums`. Rótulos em maiúsculas, 12–13 px, espaçamento +0,06em.
- **Numerais do visor:** dígitos de 7 segmentos desenhados em SVG pela pessoa que for construir a página (componentes de 0 a 9, vírgula e dois-pontos). Use segmentos levemente chanfrados e não copie nenhuma fonte existente. O SVG leva `aria-hidden="true"`, e ao lado fica o valor em texto para leitores de tela, sem `aria-live` para não gerar ruído.
- **Escala:** visor do hero com cerca de 26vw no celular (limite máximo de 220 px no desktop) e H1 entre `clamp(2.5rem, 8vw, 5.5rem)`. Sem rótulos acima de cada título e sem pílulas.

### Lógica de cor
O tema evoca a bancada clara e o papel de filtro branco. Evite o marrom e o creme.

| Token | Valor | Uso |
|---|---|---|
| `--bancada` | `#F2F3F0` | Fundo da página (cinza frio, não creme) |
| `--tinta` | `#121413` | Texto, linhas dos desenhos |
| `--tinta-2` | `#4A4F4B` | Texto secundário (confirmar ≥ 4,5:1) |
| `--visor` | `#0D0E0D` | Fundo do visor e da barra fixa |
| `--segmento` | `#F2F3F0` | Numerais acesos no visor |
| `--gota` | `#E0471A` | Cor única de acento: o instante em que o cronômetro dispara, o segmento "ativo" e o botão principal. Use apenas em elementos gráficos e texto grande (≥ 24 px, ou ≥ 18,66 px em negrito) |
| `--gota-texto` | `#A8360C` | Links e texto pequeno em acento (verificar ≥ 4,5:1 sobre `--bancada`) |
| `--cafe` | `#3B2418` | **Somente** o líquido nos desenhos |

- **Botão principal:** fundo `--tinta`, texto `--bancada`, e um ponto `--gota` à esquerda, como o LED do visor. O fundo laranja fica de fora, porque o contraste com texto pequeno não garante o mínimo.
- **Todas as combinações devem ser medidas com um verificador de contraste antes de publicar.** Os valores acima são escolhas de direção e ainda não foram medidos.

### Composição
- **Celular (360–430 px), feito primeiro:** coluna única com margens de 20 px. Depois do hero, a barra fixa do visor ocupa 56 px no topo e mostra `15,0 g` à esquerda, `00:42` à direita e o botão compacto "Reservar" no fim. Cada etapa ocupa cerca de uma tela, com o desenho acima e o texto abaixo.
- **Desktop (≥ 1024 px):** duas colunas. À esquerda, fixos, ficam o visor grande e o desenho lateral da balança com o suporte, que muda a cada etapa. À direita, o texto das etapas rola em largura de leitura de 34–38ch.
- A grade é de 8 px. Há muito espaço vazio em volta do visor e as seções de texto são densas e curtas.

### Linguagem de imagem
- **Desenho técnico em vista lateral (elevação)**, com traço de 1,5 px em `--tinta`, cantos arredondados de 2 px e cotas finas quando ajudam a explicar (por exemplo, "12 × 12 cm" com linhas de cota).
- **As únicas áreas preenchidas são água (sem cor, só contorno ondulado) e café (`--cafe`).** Nada de grãos, vapor, folhas, mãos ou xícaras decorativas.
- **A balança desenhada:** um bloco baixo com visor frontal e plataforma quadrada. **O texto não pode afirmar material, acabamento nem cor do produto real**, porque o brief não informa. Inclua uma legenda discreta: "Ilustração. Imagens do produto final em breve." *(Confirmar se a Tara quer substituir por desenho fiel ao produto.)*
- **A marca:** "tara" em minúsculas, no sans do sistema em peso 700, com o segmento horizontal central de um "0" de 7 segmentos antes do nome. **É um logotipo provisório.** Não há marca aprovada no brief, então ele só pode ir ao ar como marcador temporário (ver Escalações).

### Movimento
- **Rolagem nativa, sem travar a tela.** A posição da rolagem é mapeada para os valores do visor com `IntersectionObserver` e `requestAnimationFrame`.
- **Peso:** interpolado e arredondado para 0,1 g, com atualização atrasada em 200 ms (o "atraso de 0,2 s").
- **Cronômetro:** parado até a etapa 3. Quando a gota toca o filtro, o segmento pisca uma vez em `--gota` e o tempo passa a correr em tempo real enquanto a seção estiver visível. Ao sair da seção, o tempo fica no valor correspondente à rolagem.
- **Gota:** uma queda de 400 ms com curva `cubic-bezier(.5,0,.75,0)`, um respingo de 120 ms, e só então o cronômetro dispara.
- **`prefers-reduced-motion`:** cada etapa mostra valores fixos, sem interpolação, sem gota animada e sem cronômetro correndo.
- **Desempenho:** sem bibliotecas e sem canvas. Anime apenas `transform` e `opacity`. Os segmentos acendem por troca de classe.

### Voz
Frases curtas e no presente, com segunda pessoa informal ("você"). O texto deve soar técnico sem ser frio. Ninguém fala em "o melhor" ou "a mais precisa", e não há comparação com concorrentes.

---

## 4. Narrativa, seção por seção

O preparo de demonstração (15 g de café para 250 g de água) aparece sempre identificado como **"Receita de exemplo"**. Não é uma recomendação nem uma afirmação sobre o produto.

| # | Seção | Visor | Conteúdo (texto pronto, ajustável) |
|---|---|---|---|
| 0 | **Hero** | `0,0 g · 00:00` gigante | **H1:** "Tudo começa no zero." · **Sub:** "Tara S1, balança de precisão para café filtrado e espresso. Pré-venda do primeiro lote por R$ 890 — você só paga quando ela for despachada." · **CTA:** "Reservar a minha" (âncora para `#reserva`) · **Link secundário:** "Ver um preparo ↓". *No celular, o H1, o preço e o CTA precisam caber na primeira tela, a 360 × 640 px.* |
| 1 | **Tara** | `0,0 g` (pisca uma vez ao zerar) | Filtro e suporte sobre a balança. "Coloque o suporte e o filtro. Toque em tara. Tara é o nome do gesto de zerar a balança — e o nome que escolhemos pra nós." |
| 2 | **Dose** | sobe até `15,0 g` em passos de 0,1 | "Um décimo de grama de cada vez." · Spec: **resolução de 0,1 g.** |
| 3 | **Primeiras gotas** | `15,0 g` → o cronômetro dispara `00:00 ▸` | "Você despeja. Ela começa a contar." · Spec: **cronômetro que inicia sozinho quando as primeiras gotas de água caem no filtro.** |
| 4 | **Despejo** | sobe até `265,0 g` (15 + 250), com o tempo correndo | "O número acompanha a chaleira." · Spec: **tempo de resposta de 0,2 s.** Uma nota pequena explica que o visor desta página atrasa 0,2 s de propósito. |
| 5 | **Espresso** | troca para `18,0 g` e depois `36,0 g` (exemplo) | Vista de cima da plataforma com cotas. "Do filtro ao espresso, a mesma bancada." · Specs: **plataforma de 12 × 12 cm, resistente à água respingada; capacidade de 2 kg.** *Não afirme que cabe sob máquinas específicas.* |
| 6 | **Depois do café** | o valor final congela e "desliza" para um cartão de registro no desenho de um celular | "Se quiser, cada preparo fica registrado." · Specs: **app opcional por Bluetooth (iOS e Android); bateria recarregável por USB-C, até 30 horas de uso.** Use a palavra "opcional" visivelmente. |
| 7 | **Ficha técnica** | visor em `0,0 g` (pronto para o próximo) | Tabela completa em formato de ficha (rótulo mono à esquerda, valor à direita): resolução, capacidade, tempo de resposta, cronômetro automático, plataforma, resistência a respingos, bateria, app, **garantia de 1 ano**, fabricante (Tara, Campinas – SP). |
| 8 | **Lote 001 + reserva** `#reserva` | (barra do visor some e dá lugar à ficha) | **Apoio da rota C, em formato de etiqueta de lote:** "LOTE 001 · 300 UNIDADES · ENTREGA PREVISTA: MARÇO\* · R$ 890 NA PRÉ-VENDA (DEPOIS R$ 1.090) · COBRANÇA SÓ NO DESPACHO". Título: "Reserve agora. Pague quando ela sair de Campinas." Texto: "Somos quatro pessoas fazendo a primeira leva. Ainda não temos avaliações de clientes — este é o primeiro lote. Temos as especificações acima e uma garantia de 1 ano." **+ Formulário** (ver seção 5). |
| 9 | **Perguntas** | — | Use `<details>` e responda **só com fatos do brief**. Quando eu pago? (No despacho.) Quanto custa? (R$ 890 na pré-venda; R$ 1.090 depois.) Quando chega? (Previsão: março\*.) Preciso do app? (Não, é opcional.) Funciona com espresso? (Sim, é feita para filtrado e espresso.) Tem garantia? (1 ano.) **Não inclua** cancelamento, frete ou prazo de cobrança sem confirmação (ver seção 6). |
| 10 | **Rodapé** | `0,0 g` pequeno | "Tara · Campinas (SP)", link para a política de privacidade (\*confirmar) e contato (\*confirmar). |

\*Itens com asterisco precisam de confirmação antes de publicar.

**O que está proibido em toda a página:** contadores do tipo "restam X unidades" (não há dado real), depoimentos, estrelas, logos de imprensa, selos, "aprovada por baristas", comparações numéricas com outras balanças e qualquer especificação que não esteja no brief.

---

## 5. O caminho da reserva

- **Campos:** Nome (`autocomplete="name"`, obrigatório); E-mail (`type="email"`, `autocomplete="email"`, obrigatório); CEP (`inputmode="numeric"`, `autocomplete="postal-code"`, máscara `00000-000`, exatamente 8 dígitos). Todos os campos têm `<label>` visível. Os erros aparecem abaixo do campo, ligados por `aria-describedby`.
- **Texto acima do botão:** "Você não paga nada agora. Cobramos R$ 890 só quando a sua Tara S1 for despachada."
- **Consentimento (LGPD):** uma linha explica a finalidade, por exemplo "Usamos esses dados só para a sua reserva e para avisar sobre o envio", com link para a política de privacidade. *O texto e a política precisam ser confirmados.*
- **Envio:** `fetch` com POST de JSON `{nome, email, cep, origem: "lp-s1-prevenda"}` para a constante `RESERVA_ENDPOINT`, definida no topo do script.
  - **Se `RESERVA_ENDPOINT` estiver vazia**, o formulário recorre a `mailto:` para o e-mail de reservas (`RESERVA_EMAIL`, a confirmar), com assunto e corpo já preenchidos. **A página não pode ir ao ar com as duas constantes vazias.**
- **Estados:**
  - *Enviando:* o botão fica desabilitado e mostra "Reservando…".
  - *Sucesso:* o formulário é substituído por uma etiqueta "Reserva recebida · Lote 001", com nome e e-mail, e o texto "Você recebe um e-mail quando ela for despachada. Até lá, nenhuma cobrança." *Confirmar se o e-mail de confirmação existe; se não existir, remova a frase.*
  - *Erro:* os dados digitados são mantidos, aparece a mensagem "Não conseguimos registrar agora. Tente de novo." e um link de contato alternativo.
- **Botão:** "Reservar a minha", com altura mínima de 48 px e foco visível (contorno de 2 px em `--tinta` com afastamento de 2 px).

---

## 6. Riscos, testes e pendências

**Risco principal:** o visor que acompanha a rolagem pode parecer gimmick, pesar no celular ou atrapalhar a leitura.
**Teste mais barato:** construa **só o hero e a etapa 3** a 360 px, num celular Android intermediário. A página passa se:
- o H1, o preço e o CTA aparecem na primeira tela;
- o visor fixo não cobre o texto;
- a rolagem continua fluida, sem engasgos visíveis;
- quem vê entende sem explicação que o cronômetro começou sozinho.

Se não passar, a saída é manter visores fixos por etapa, sem interpolação. A ideia continua de pé assim.

**Risco secundário:** o desenho da balança pode criar expectativa sobre a aparência real do produto. A legenda "Ilustração" atenua o problema, mas o ideal é que a Tara aprove o desenho.

**Pendências a confirmar com a Tara (não invente nada disso):**
1. Destino do formulário: `RESERVA_ENDPOINT` ou `RESERVA_EMAIL`.
2. Ano da entrega prevista para março. Hoje é dezembro de 2026, então provavelmente é março de 2027, mas o brief não diz.
3. Política de cancelamento da reserva, frete e quem paga o frete.
4. Texto da política de privacidade e contato oficial.
5. Logotipo: não há marca aprovada. O wordmark proposto é provisório.
6. Se a página deve mostrar unidades restantes. Só pode mostrar se houver um dado real e atualizado.
7. Se existe e-mail automático de confirmação da reserva.

---

## Resumo do que foi feito

- **Base:** li o `BRIEF.md` e a skill `product-art-direction` com a referência `concept-territories.md`.
- **Não verifiquei:** não pesquisei referências na web nem construí ou renderizei nada. Os contrastes de cor e o desempenho no celular são escolhas de direção que precisam ser medidos na construção.
- **Origem das afirmações:** todas as especificações, preços, datas e o tamanho do lote vêm do `BRIEF.md`. A leitura do nome "Tara" e as escolhas visuais são inferências minhas.

```json
{"agent": "creative-director", "status": "DONE",
 "scope": {"revision": "working tree", "paths": ["BRIEF.md", ".claude/skills/product-art-direction/references/concept-territories.md"], "commands_run": []},
 "result": [
  {"insight": "A Tara precisa de confiança sem ter prova social; as provas disponíveis são o comportamento do produto (0,1 g, 0,2 s, cronômetro automático) e o risco financeiro zero (cobrança só no despacho). O nome 'Tara' é o gesto de zerar a balança.", "tension": "Marca nova pedindo reserva sem avaliações × produto cuja precisão pode ser demonstrada em vez de afirmada."},
  {"route": "A — Tudo começa no zero", "idea": "A página é o visor da Tara S1: começa em 0,0 g · 00:00 e a rolagem atravessa um preparo até a reserva.", "source": "Ritual e gesto + tempo; o nome da marca = tara; estrutura de instrução técnica/visor.", "headline": "Tudo começa no zero.", "art_direction": "Fonte do sistema + mono tabular; numerais de 7 segmentos em SVG próprio; bancada #F2F3F0, tinta #121413, visor #0D0E0D, acento único laranja-gota #E0471A (texto #A8360C), café #3B2418 só no líquido; desenho técnico em elevação com traço de 1,5 px; rolagem nativa com visor atrasado 0,2 s e quantizado em 0,1 g.", "narrative": "Hero 0,0 → Tara → Dose 15,0 g (0,1 g) → Primeiras gotas (cronômetro automático) → Despejo (0,2 s) → Espresso (12×12, 2 kg, respingos) → Depois (app opcional, USB-C 30 h) → Ficha técnica + garantia → Lote 001 + formulário nome/e-mail/CEP → Perguntas só com fatos → Rodapé.", "signature": "Visor gigante que encolhe numa barra fixa, atraso proposital de 0,2 s e cronômetro que dispara quando a gota desenhada toca o filtro.", "risk": "Parecer gimmick ou pesar no celular; desenho criar expectativa sobre a aparência real.", "test": "Construir só o hero e a etapa 3 a 360 px num Android intermediário: CTA e preço na primeira tela, rolagem fluida, cronômetro entendido sem explicação.", "recommended": true},
  {"route": "B — Caderno de preparo", "idea": "Cada café registrado ensina o próximo; a página como diário de preparos.", "source": "Tempo e mudança; app que registra cada preparo.", "headline": "O café de ontem ensina o de amanhã.", "art_direction": "Caderno/registro, tipografia de anotação, tabelas de log.", "narrative": "Registros sucessivos levam às specs e à reserva.", "signature": "Página como log de preparos.", "risk": "Centra o app, que é opcional; pode sugerir que ele é obrigatório.", "test": "Ler o hero e perguntar se a pessoa acha que precisa do app.", "recommended": false},
  {"route": "C — Lote 001", "idea": "300 unidades feitas por quatro pessoas em Campinas, sem cobrança até o despacho.", "source": "Fabricante e dinheiro; estrutura de ficha de lote/manifesto.", "headline": "300 balanças. Nenhuma cobrança antes de sair de Campinas.", "art_direction": "Etiqueta de lote, manifesto de envio, mono.", "narrative": "Quem faz → o que é → condições → reserva.", "signature": "Ficha de lote como hero.", "risk": "Não demonstra o produto a quem chega de vídeo curto; tentação de escassez falsa.", "test": "Comparar a compreensão do produto após o hero com a rota A.", "recommended": false},
  {"route": "D — Tara por café", "idea": "Obsessão por 0,1 g, a partir da gíria 'ter tara'.", "source": "Cultura e língua.", "headline": "Para quem tem tara por 0,1 g.", "art_direction": "Editorial irreverente, tipografia expressiva.", "narrative": "Manias do barista caseiro → specs → reserva.", "signature": "O duplo sentido do nome.", "risk": "Leitura maliciosa; marca presa a uma piada no primeiro produto.", "test": "Ler o título para 5 pessoas do público e anotar a primeira reação.", "recommended": false}
 ],
 "not_covered": ["Pesquisa de referências web (web-reference-researcher não carregada)", "Medição de contraste e desempenho: escolhas não medidas, a verificar na construção", "Construção e render da página: fora do escopo por pedido"],
 "escalations": ["Destino do formulário (RESERVA_ENDPOINT ou RESERVA_EMAIL) não definido no brief: a página não pode ir ao ar sem ele", "Ano da entrega 'março' não especificado", "Política de cancelamento, frete, privacidade/LGPD e contato não informados", "Não há logotipo aprovado: o wordmark proposto é provisório", "Aparência real do produto desconhecida: a ilustração precisa da aprovação da Tara", "Unidades restantes só podem ser exibidas com um dado real"]}
```
