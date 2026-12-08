# Tara S1: direção criativa da landing page de pré-venda

## 1. Insight e tensão

**Insight.** "Tara" é o nome do botão que zera a balança. Todo preparo de café medido começa no **0,0 g**. O produto também resolve um momento que irrita qualquer pessoa que faz café coado: começar o cronômetro com uma mão enquanto a outra segura a chaleira. Na S1, o cronômetro começa sozinho quando caem as primeiras gotas. O que melhor representa o produto não é a forma do objeto. É a **sequência de um preparo**, que passa pelo zero, pela dose, pela primeira gota, pelo despejo e pelo registro.

**Tensão.** É uma empresa de quatro pessoas abrindo uma pré-venda **sem nenhuma prova social**: sem avaliações, imprensa, prêmios ou parcerias. O público, que chega pelo celular a partir de um vídeo curto, está acostumado a decidir por "todo mundo recomenda". A página não pode fingir o que não tem. Por isso a prova vem do único lugar honesto disponível: **mostrar o instrumento funcionando**, número por número, e deixar o risco da compra explícito e baixo (nada é cobrado agora).

**Leitura óbvia, descartada de propósito.** Marrom-café, bege, foto escura de grão com fumaça, serifa em fundo creme e "o ritual perfeito". Qualquer marca de café poderia dizer isso.

## 2. As três rotas consideradas

| | **A. "Do zero à xícara"** ✅ escolhida | B. "Tara por café" | C. "Lote 300" |
|---|---|---|---|
| **Sobre o quê** | O preparo em tempo real. A página é um preparo, e o mostrador da balança acompanha a rolagem. | A obsessão de quem mede (aproveita a gíria "ter tara por"). | A fabricação honesta de um primeiro lote numerado em Campinas. |
| **Origem** | O nome (tara = zero) e o cronômetro automático. | Duplo sentido do nome em português. | Fatos da empresa: 300 unidades, quatro pessoas, março. |
| **Manchete** | "Tudo começa no 0,0." | "Pra quem tem tara por café." | "300 balanças. A sua pode ser uma delas." |
| **Assinatura** | Mostrador fixo que pesa e cronometra enquanto você rola; a gota que dispara o cronômetro. | Tom editorial íntimo, quase uma revista de nicho. | Página-ficha de produção, com etiqueta de lote. |
| **Risco** | Os números podem virar efeito sem sentido, e a animação pode travar em celular fraco. | "Tara" também tem conotação sexual no Brasil, o que traz risco de marca e de moderação nos anúncios. | Sem números reais de reservas, a escassez fica vazia ou tenta a inventar um contador. |
| **Teste barato** | Protótipo de hero + seção "primeira gota" a 360 px. Teste de 5 segundos com 5 baristas caseiros. | Pesquisa rápida de leitura do trocadilho com 10 pessoas do público. | Perguntar a Tara se publicaria o número real de reservas. |

**Por que escolhi A.**
- É a única ideia que um concorrente não diz sem mudar nada. Ela depende do nome Tara e do cronômetro automático, a característica mais diferente do produto.
- A ideia continua decidindo a página depois da primeira tela: cada especificação aparece **no instante do preparo em que importa**, em vez de ficar numa grade de cards.
- Ela substitui a prova social ausente por demonstração.
- Ela cabe no formato de quem chega pelo vídeo curto: vertical, sequencial, com um número que muda.

B traz um risco de marca que uma empresa pequena não deveria correr no lançamento. De C, aproveito só a honestidade sobre o lote e a equipe, dentro da seção de oferta, sem contador.

## 3. A direção escolhida, completa

### 3.1 Ideia em uma frase
A página é um preparo de café coado do início ao fim. Um mostrador fixo, desenhado como o visor da S1, pesa e cronometra à medida que a pessoa rola, e cada especificação aparece no momento do preparo em que ela faz diferença.

### 3.2 Princípios inegociáveis (valem para quem construir)
1. **Só fatos do BRIEF.md.** Nenhuma avaliação, depoimento, selo, "nº 1", parceria, contador de reservas, frete grátis ou política de cancelamento.
2. **Toda receita ou número de exemplo é rotulado como exemplo.** Os valores 15,0 g, 250 g e 2:45 são uma receita ilustrativa, não uma promessa. Escreva "Receita de exemplo" visível na seção.
3. Um único arquivo `index.html`, com CSS e JS embutidos, **sem fontes, bibliotecas nem imagens externas**. Ilustrações só em SVG inline ou CSS.
4. Deve funcionar em 360 px e em desktop. A jornada de reserva precisa funcionar de verdade (seção 3.9).

### 3.3 Direção de arte

**Tom visual: instrumento de laboratório sobre a bancada.** O visual é preciso, claro, com muito ar e números grandes. Nada de café marrom no cenário. A cor de café aparece **apenas no líquido** desenhado.

**Cor** (papéis fixos; não acrescente outras):

| Token | Valor | Uso |
|---|---|---|
| `--bancada` | `#E8EAEB` | Fundo geral (cinza-alumínio frio, não creme) |
| `--superficie` | `#F7F8F8` | Painéis, formulário, ficha técnica |
| `--tinta` | `#121416` | Texto, linhas, corpo da balança |
| `--tinta-2` | `#4A5056` | Texto secundário (contraste ≥ 4,5:1 sobre `--bancada`; verifique) |
| `--visor` | `#0E1012` | Fundo do mostrador |
| `--digito` | `#F2F4F5` | Dígitos do mostrador |
| `--sinal` | `#E0482A` | **Só três usos:** o ponto/indicador "rodando" do cronômetro, a gota e o botão principal. Texto branco sobre o botão: verifique 4,5:1 e escureça para `#C93C20` se não passar. |
| `--cafe` | `#3A2317` | Só o líquido nas ilustrações |
| `--agua` | `#9DB7C4` | Só o fio de água nas ilustrações |

**Tipografia** (fontes do sistema, sem arquivos externos):
- Texto: `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`.
- Números e rótulos técnicos: `ui-monospace, "SF Mono", Menlo, Consolas, monospace`, com `font-variant-numeric: tabular-nums`.
- Os **dígitos do mostrador** são desenhados em SVG como sete segmentos. É a voz da marca e não depende de fonte.
- Escala: os números do capítulo são enormes (`clamp(4.5rem, 22vw, 11rem)`) e as manchetes vão de `clamp(2rem, 7vw, 3.75rem)`, peso 600, entrelinha 1,05. Corpo de 17–18 px, entrelinha 1,5, largura máxima de 36 caracteres por linha (ch) no texto corrido.
- Vírgula decimal brasileira sempre: "0,1 g", "R$ 1.090".
- Não use eyebrow em pílula acima de cada título. O rótulo de capítulo é o tempo/peso em monoespaçada, como na seção 3.5.

**Composição.**
- Coluna única no celular. No desktop (≥ 1024 px), duas colunas: o texto rola à esquerda e a ilustração da balança fica fixa à direita (`position: sticky`), mudando de estado por capítulo.
- Muito espaço vazio. Cada capítulo ocupa cerca de 90–100 vh no celular, para que o número mude a cada "tela".
- Linhas finas de 1 px em `--tinta` com 15% de opacidade, como réguas e escalas de instrumento. Uma régua milimetrada discreta pode marcar a borda esquerda dos capítulos.

**Ilustração** (SVG próprio, traço geométrico, sem realismo fotográfico):
- **A S1 vista de cima, em ângulo levemente isométrico:** plataforma quadrada (proporção 12 × 12), corpo `--tinta`, visor na borda frontal.
- Estados: vazia (0,0 g); com suporte V60 e jarra; recebendo o fio de água; com xícara de espresso. Formas simples e chapadas, com no máximo três tons por objeto.
- Não desenhe porta USB-C, botões ou detalhes físicos que a Tara não tenha confirmado. Mantenha o corpo esquemático e marque essa questão para a Tara (seção 5).

**Movimento.**
- Temperamento: **exato, sem elasticidade.** Os dígitos trocam em passos discretos (sem easing de mola), como uma leitura real. O resto entra com fade de 200 ms, um aceno aos 0,2 s de resposta.
- Implementação: `IntersectionObserver` por capítulo, mais `requestAnimationFrame` para interpolar os gramas dentro do capítulo de despejo. Não use bibliotecas nem scroll-jacking, e não intercepte a rolagem.
- `prefers-reduced-motion: reduce`: o mostrador mostra o valor final de cada capítulo sem contagem, a gota não cai e nada se move sozinho.

### 3.4 O mostrador fixo (elemento estrutural)
- **Celular:** barra fixa no topo, com 56 px de altura e fundo `--visor`. À esquerda, os gramas em sete segmentos ("0,0 g"). No centro, o cronômetro "0:00" com um ponto `--sinal` que pisca só quando está rodando. À direita, o botão compacto "Reservar", que rola até o formulário.
- **Desktop:** o mesmo mostrador integrado ao visor da balança ilustrada fixa na coluna direita, mais um botão "Reservar a minha" no cabeçalho.
- Ele aparece depois do hero (no hero, o visor grande já é o próprio mostrador).
- Acessibilidade: o mostrador é decorativo e duplica o texto, então leva `aria-hidden="true"`. O link "Reservar" fica fora dele e é focável.

### 3.5 Narrativa: seção por seção (textos prontos para usar)

O formato do capítulo é: **rótulo em monoespaçada (estado do mostrador) → manchete → 1–2 frases → fato técnico em destaque.**

**0. Hero: "0,0 g · 0:00"**
- Visual: a S1 grande, vazia, com o visor exibindo **0,0** em sete segmentos. Ao carregar, um único "piscar" de zerar (8,8 → 0,0) em 400 ms.
- Manchete (H1): **Tudo começa no 0,0.**
- Subtítulo: *Tara S1. Balança de precisão para café filtrado e espresso, com resolução de 0,1 g e cronômetro que começa sozinho na primeira gota.*
- Botão principal: **Reservar a minha**
- Linha logo abaixo do botão (obrigatória, `--tinta-2`): *R$ 890 na pré-venda · Você não paga nada agora. A cobrança só acontece quando a balança é despachada.*
- No celular, botão, preço e a linha "não paga agora" ficam acima da dobra em 360 × 640.

**1. Dose: "15,0 g · 0:00"**
- Manchete: **Um décimo de grama faz diferença.**
- Texto: *A S1 lê de 0,1 em 0,1 g. Pese a dose de café com a mesma precisão com que pesa a água.*
- Destaque: `0,1 g de resolução · até 2 kg de capacidade`
- Mostrador: sobe de 0,0 para 15,0 em passos de 0,1 (rápido, cerca de 600 ms). Rótulo pequeno: "Receita de exemplo".

**2. Primeira gota: "0,0 g · 0:00 → 0:01". O momento de assinatura**
- Visual: o suporte V60 sobre a plataforma, com o visor zerado (tara). Uma **gota `--sinal`** cai do filtro para a jarra. No instante em que ela toca, o ponto do cronômetro acende e o tempo começa a correr.
- Manchete: **Você despeja. Ela começa a contar.**
- Texto: *O cronômetro da S1 inicia sozinho quando as primeiras gotas de água caem no filtro. As duas mãos ficam livres para a chaleira.*
- Destaque: `Cronômetro automático · resposta de 0,2 s`
- A gota cai uma vez quando a seção entra na tela e não fica em loop. Acrescente o link de texto "ver de novo" para repetir.

**3. Despejo: "0 → 250 g · 0:00 → 2:45"**
- Visual: fio de água `--agua` entrando no filtro e líquido `--cafe` subindo na jarra, em sincronia com a rolagem dentro do capítulo.
- Manchete: **O número acompanha a água.**
- Texto: *A leitura responde em 0,2 s, então o que você vê é o que está na jarra agora, não o que estava um instante atrás. A plataforma de 12 × 12 cm é resistente à água respingada.*
- Destaque: `0,2 s de resposta · plataforma 12 × 12 cm · resistente a respingos`
- Alternância curta (dois botões segmentados, "Filtrado" e "Espresso") que troca a ilustração para xícara de espresso, com valores de exemplo como 18,0 g de café e 36,0 g na xícara. Isso afirma que ela serve aos dois métodos sem prometer nada além disso.
- Tudo rotulado "Receita de exemplo".
- **Não escreva** "resistente à água", "à prova d'água" ou "lavável". Use exatamente "resistente à água respingada".

**4. Registro: "250,0 g · 2:45 ■"**
- O cronômetro para e o ponto apaga.
- Visual: um cartão de registro desenhado (SVG/CSS), com aparência de anotação de preparo e não de captura de tela de app: data, café 15,0 g, água 250,0 g, tempo 2:45 e uma curva simples de peso por tempo. Etiqueta visível: "Ilustração. Exemplo de registro".
- Manchete: **Cada preparo fica anotado.**
- Texto: *Com o aplicativo opcional, a S1 envia por Bluetooth cada preparo para o seu celular (iOS e Android). Sem o app, ela funciona por inteiro.*
- **Não invente** telas, nomes de recursos, gráficos de comparação, compartilhamento ou receitas na nuvem.

**5. Bateria: sem rótulo de peso, só "USB-C"**
- Seção curta e silenciosa, um respiro.
- Manchete: **Sem fio na bancada.**
- Texto: *Bateria recarregável por USB-C, com até 30 horas de uso.*
- Não converta isso em "X semanas" ou "Y cafés". Não está nos fatos.

**6. Quem faz (honestidade como prova)**
- Manchete: **Ainda não temos avaliações. Temos as especificações.**
- Texto: *A Tara é uma empresa de hardware de quatro pessoas em Campinas (SP). A S1 é o nosso primeiro produto. Este é o primeiro lote, e tudo o que dizemos sobre ela está nesta página.*
- Logo abaixo, a **ficha técnica**, com cara de plaqueta de instrumento: tabela de duas colunas em monoespaçada, linhas finas, fundo `--superficie`. Itens: Resolução 0,1 g · Capacidade 2 kg · Resposta 0,2 s · Cronômetro automático (inicia com as primeiras gotas) · Plataforma 12 × 12 cm, resistente à água respingada · Bateria recarregável USB-C, até 30 h de uso · App opcional via Bluetooth, iOS e Android · Garantia de 1 ano · Fabricante: Tara, Campinas (SP).
- Use `<table>` semântica com `<th scope="row">`.

**7. Oferta e reserva (âncora `#reservar`)**
- Mostrador: **"890"**, a "pesagem final", e depois volta a 0,0 g. Detalhe de assinatura discreto.
- Manchete: **Reserve a sua do primeiro lote.**
- Bloco de preço: **R$ 890** grande, e ao lado "R$ 1.090 depois do lançamento" em `--tinta-2`. Não risque o preço de forma enganosa: R$ 1.090 é um preço futuro, não um "de/por". A frase deve ser exatamente "depois do lançamento".
- Fatos em lista curta, sem ícones:
  - Primeiro lote de **300 unidades**
  - Entrega prevista para **março**
  - **Você não paga nada agora.** A cobrança só acontece quando a balança é despachada.
  - Garantia de **1 ano**
- Formulário (seção 3.9).
- **Não use** contador de unidades restantes, relógio de contagem regressiva ou "últimas unidades".

**8. Perguntas frequentes (`<details>`/`<summary>` nativos)**
Use só perguntas com resposta nos fatos:
- *Preciso pagar para reservar?* Não. Você informa nome, e-mail e CEP. A cobrança só acontece quando a balança é despachada.
- *Quando ela chega?* A entrega do primeiro lote está prevista para março.
- *Quanto custa?* R$ 890 na pré-venda. Depois do lançamento, R$ 1.090.
- *Preciso do aplicativo?* Não. O app é opcional, funciona por Bluetooth em iOS e Android e registra cada preparo.
- *Serve para espresso?* Sim. A S1 foi feita para café filtrado e espresso.
- *Tem garantia?* Sim, 1 ano.

Não inclua perguntas sobre cancelamento, frete, forma de pagamento ou devolução até a Tara confirmar as respostas (seção 5).

**9. Rodapé**
"Tara · Campinas (SP)", link para a política de privacidade (URL a confirmar), e o mostrador em 0,0 g, pronto para o próximo preparo. Repita o botão "Reservar a minha".

### 3.6 Onde a ousadia está concentrada
1. O **mostrador fixo** que pesa e cronometra com a rolagem.
2. A **gota que dispara o cronômetro** (capítulo 2).
3. A frase **"Ainda não temos avaliações. Temos as especificações."**

Todo o resto fica sóbrio: sem gradientes, brilhos, sombras pesadas, grade de cards com ícones ou carrossel.

### 3.7 Responsivo
- **360–767 px:** coluna única, ilustração de cada capítulo acima do texto (até 45 vh), mostrador fixo no topo, alvos de toque ≥ 44 px, formulário em coluna única com campos de 100% de largura.
- **768–1023 px:** coluna única com mais respiro; a ilustração pode ficar ao lado do texto nos capítulos 1–4.
- **≥ 1024 px:** duas colunas, com a balança ilustrada fixa à direita mudando de estado e o texto à esquerda (até cerca de 560 px).
- Tamanho total da página: alvo abaixo de 150 KB, sem nada externo.

### 3.8 Acessibilidade
- Estrutura: um único `<h1>`, `<h2>` por capítulo, `<main>`, `<header>`, `<footer>`, e link "Pular para a reserva" como primeiro foco.
- Contraste AA em todo texto. Verifique `--sinal` com texto branco e `--tinta-2` sobre `--bancada`.
- Todo número relevante existe **como texto real** no capítulo. O mostrador é só reforço (`aria-hidden`).
- SVGs ilustrativos levam `role="img"` com `aria-label` curto, ou `aria-hidden` se forem redundantes.
- Foco visível: contorno de 2 px em `--tinta` com deslocamento de 2 px.
- O botão "ver de novo" da gota é um `<button>` real.
- Respeite `prefers-reduced-motion`, conforme a seção 3.3.

### 3.9 Jornada de reserva (precisa funcionar)

**Campos:**

| Campo | Tipo e atributos | Validação |
|---|---|---|
| Nome | `type="text"`, `autocomplete="name"`, `required` | Mínimo de 2 caracteres |
| E-mail | `type="email"`, `autocomplete="email"`, `required` | Formato de e-mail |
| CEP | `type="text"`, `inputmode="numeric"`, `autocomplete="postal-code"`, `required`, máscara `00000-000` | Exatamente 8 dígitos |

- Rótulos visíveis acima dos campos, sem depender de placeholder.
- Erros aparecem abaixo do campo, ligados por `aria-describedby`, com resumo em `aria-live="polite"`. Exemplos: "Informe um CEP com 8 números." / "Confira o e-mail."
- Texto ao lado do botão: *Ao reservar, você não paga nada. A Tara usa estes dados para falar com você sobre a sua reserva e a entrega.* (O texto final e o link de privacidade dependem da Tara; veja a seção 5.)
- Botão: **Reservar a minha**. Durante o envio: "Reservando…", botão desabilitado.

**Envio:**
- Uma constante no topo do script, `const RESERVA_ENDPOINT = "";`, recebe `POST` em JSON `{nome, email, cep, origem: "landing-s1"}`.
- Com endpoint configurado: em resposta 2xx, substitua o formulário pela confirmação. Em erro, mostre "Não conseguimos registrar sua reserva agora. Tente de novo em instantes." e **preserve os dados digitados**.
- Enquanto o endpoint não existir, a página **não pode simular sucesso**. Use como alternativa a constante `RESERVA_EMAIL` (endereço a confirmar pela Tara) e abra `mailto:` com assunto "Reserva Tara S1" e corpo com nome, e-mail e CEP preenchidos. Diga isso na tela: "Vamos abrir o seu e-mail com a reserva pronta para enviar."
- Se nenhuma das duas constantes estiver preenchida, o botão mostra "Reservas abrem em breve" e fica desabilitado. Assim o botão nunca leva a lugar nenhum fingindo que funcionou.

**Confirmação** (só após sucesso real):
- O mostrador mostra "0,0 g", como uma tara feita.
- Título: **Reserva feita, {primeiro nome}.**
- Texto: *Você não pagou nada. Quando a sua S1 for despachada, a cobrança acontece e você recebe o aviso no e-mail {email}. Entrega prevista para março.*
- Esse texto do aviso por e-mail depende da Tara confirmar o fluxo. Se não for confirmado, use só: *Você não pagou nada. A cobrança só acontece quando a balança for despachada. Entrega prevista para março.*

### 3.10 Proibido nesta página
- Depoimentos, estrelas, logos de imprensa, selos, "aprovada por baristas".
- Contador de unidades ou de tempo.
- Frete grátis, parcelamento, cancelamento ou reembolso.
- "À prova d'água", "a mais precisa do mercado", comparações com marcas concorrentes.
- Ano da entrega (o brief diz só "março").
- Fotos ou imagens externas, fontes web.

### 3.11 Teste mais barato antes de construir tudo
Construa só o **hero + capítulo 2 (primeira gota) + bloco de oferta** em 360 px. Mostre por 5 segundos a 5 pessoas que fazem café especial em casa e pergunte:
1. Quanto custa?
2. O que o cronômetro faz?
3. Você paga agora?

Se alguém errar a 3, reforce a linha "não paga nada agora" junto ao botão. Se acharem o mostrador confuso, reduza-o a gramas e tempo, sem animação de contagem. Meça também se a animação do capítulo 3 mantém a rolagem fluida num Android de entrada.

## 4. Mapa de verificação para quem constrói
- Todas as afirmações sobre o produto batem com BRIEF.md, linhas 7–12 (*read*).
- Público mobile vindo de vídeo curto: BRIEF.md, linha 14 (*read*). Daí o hero em 360 px com preço e "não paga agora" acima da dobra (*inferred*).
- Proibição de prova social: BRIEF.md, linha 13 (*read*).
- Restrições técnicas (arquivo único, sem dependências, só SVG/CSS): BRIEF.md, linha 18 (*read*).

## 5. A confirmar com a Tara
1. **Para onde vão as reservas:** endpoint ou e-mail. Sem isso, o formulário não registra nada.
2. **Política de privacidade:** URL e texto de consentimento (LGPD), já que a página coleta nome, e-mail e CEP.
3. **Para que serve o CEP e como a pessoa é avisada do despacho e da cobrança.** O brief não diz.
4. **Cancelamento, frete e forma de pagamento.** Ficam fora da página até haver resposta.
5. **Ano de "março".**
6. **Aparência física da S1** (detalhes do corpo, posição do visor e da porta), para a ilustração não contradizer o produto real.

```json
{"agent": "creative-director", "status": "DONE",
 "scope": {"revision": "working tree", "paths": ["BRIEF.md"], "commands_run": ["Read BRIEF.md", "Glob **/*", "Skill product-art-direction"]},
 "result": [
  {"insight": "Tara é literalmente o zero da balança, e o cronômetro que começa sozinho na primeira gota é o diferencial único; a sequência de um preparo comunica o produto melhor que a forma do objeto.", "tension": "Pré-venda de uma empresa de quatro pessoas sem nenhuma prova social para um público mobile acostumado a decidir por recomendação; a prova precisa ser demonstração e risco baixo explícito."},
  {"route": "A. Do zero à xícara", "idea": "A página é um preparo em tempo real: um mostrador fixo pesa e cronometra conforme a rolagem, e cada especificação aparece no momento do preparo em que importa.", "source": "Nome Tara (botão de zerar) e cronômetro automático na primeira gota (BRIEF.md:8).", "headline": "Tudo começa no 0,0.", "art_direction": "Instrumento de laboratório sobre bancada: cinza-alumínio frio, tinta quase preta, um único vermelho de sinal (gota, cronômetro, CTA), café só no líquido; fontes do sistema + dígitos de sete segmentos em SVG; coluna única no celular, duas colunas com balança fixa no desktop; movimento discreto em passos, com reduced-motion.", "narrative": "Hero zero → dose 0,1 g/2 kg → primeira gota dispara cronômetro (0,2 s) → despejo, filtrado/espresso, plataforma 12×12 resistente a respingos → registro no app opcional → bateria USB-C 30 h → 'Ainda não temos avaliações. Temos as especificações.' + ficha técnica → oferta R$ 890/1.090, 300 unidades, março, cobrança no despacho, garantia 1 ano + formulário nome/e-mail/CEP → FAQ → rodapé.", "signature": "Mostrador fixo sincronizado com a rolagem e a gota que dispara o cronômetro.", "risk": "Os números virarem efeito sem sentido; animação travar em Android de entrada.", "test": "Protótipo hero + primeira gota + oferta a 360 px; teste de 5 s com 5 baristas caseiros (preço, função do cronômetro, paga agora?) e checagem de fluidez em aparelho de entrada.", "recommended": true},
  {"route": "B. Tara por café", "idea": "A página fala com a obsessão de quem mede, usando o duplo sentido de 'ter tara por'.", "source": "Gíria brasileira associada ao nome da marca.", "headline": "Pra quem tem tara por café.", "art_direction": "Editorial íntimo, tipografia expressiva, ritmo de revista de nicho.", "narrative": "Retratos do hábito de medir → especificações como respostas às manias → oferta.", "signature": "Voz da marca com trocadilho.", "risk": "Conotação sexual de 'tara' no Brasil; risco de marca e de moderação em anúncios.", "test": "Pesquisa de leitura do trocadilho com 10 pessoas do público.", "recommended": false},
  {"route": "C. Lote 300", "idea": "A página é a ficha de produção de um primeiro lote numerado feito por quatro pessoas em Campinas.", "source": "Fatos do lote e da empresa (BRIEF.md:3,10).", "headline": "300 balanças. A sua pode ser uma delas.", "art_direction": "Ficha técnica de fábrica, etiquetas, numeração, grade de documento.", "narrative": "Quem faz → o que é → o lote → reserva.", "signature": "Etiqueta de lote.", "risk": "Sem dados reais de reservas, a escassez fica vazia ou tenta a inventar um contador.", "test": "Confirmar com a Tara se publicaria o número real de reservas.", "recommended": false}
 ],
 "not_covered": ["Nenhuma referência visual externa pesquisada (web-reference-researcher não usado; a direção vem do brief).", "O arquivo de referência concept-territories da skill não foi lido; usei critério próprio.", "Nenhum protótipo construído nem avaliado, por instrução do pedido."],
 "escalations": ["Destino das reservas (endpoint ou e-mail) não definido; sem isso o formulário não registra nada.", "Texto de consentimento LGPD e URL da política de privacidade ausentes.", "Finalidade do CEP e forma de aviso do despacho e da cobrança não especificadas.", "Cancelamento, frete e forma de pagamento não informados; ficam fora da página.", "Ano da entrega de 'março' não informado.", "Aparência física da S1 não fornecida; a ilustração deve permanecer esquemática até confirmação."]}
```
