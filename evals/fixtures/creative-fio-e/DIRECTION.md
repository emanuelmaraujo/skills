# Fio: direção criativa da landing page

Li o `BRIEF.md` e o skill `product-art-direction`. Não criei nenhum arquivo e não pesquisei referências na web. Para separar o que é fato do que é minha leitura, as afirmações estão marcadas como **lido** (está no brief) ou **inferido** (é raciocínio meu).

---

## 1. Insight

**Os fatos (lido, BRIEF.md):**
- A Fio só atendia no balcão em Porto Alegre e agora recebe peças pelo correio do Brasil todo.
- Quem chega gosta das próprias peças e prefere consertar a comprar outra. Muita gente vai abrir a página no celular, vindo do Instagram.
- O processo tem uma proteção clara: a pessoa recebe fotos do diagnóstico e o orçamento **antes** de qualquer trabalho, e o frete de ida e volta já entra no orçamento.

**A tensão (inferido):** no balcão, a pessoa mostra o rasgo, ouve o que dá para fazer e vê o rosto de quem vai consertar. Pelo correio, ela coloca numa caixa uma peça de que gosta e manda para um desconhecido a centenas de quilômetros. **A página precisa fazer o papel do balcão:** mostrar o dano com honestidade e mostrar que nada acontece sem a aprovação dela.

**Matéria-prima própria do assunto (inferido, conhecimento do material):**
- **Sarja do denim:** a urdidura é azul e a trama é branca. Por isso um rasgo de jeans mostra **fios brancos horizontais** sobre o índigo. Isso só existe no jeans.
- **Pesponto:** a costura em linha laranja ou ocre do jeans clássico.
- **Ourela (selvedge):** a borda branca com um filete colorido.
- **Cartão de conserto:** o papel com furo e barbante que se amarra na peça.
- **Banho de índigo:** a cor escurece a cada imersão.
- **Ritual:** costurar um remendo aparente é mostrar o conserto com orgulho, e não esconder o dano.
- **O nome:** "Fio" é literalmente a matéria do conserto.

**Restrição técnica que vale para todas as rotas (lido):** um único `index.html`, sem dependências externas. Portanto **não há webfonts nem fotos**. A tipografia sai de pilhas de fontes do sistema (`system-ui`, `ui-monospace` e outras), e toda imagem é SVG ou CSS desenhado à mão. Isso é ótimo para quem chega pelo Instagram com 4G, mas obriga a ousadia a vir do desenho, e não de fonte ou foto.

---

## 2. Divergência (11 sementes) e filtro

| # | Semente | Método | Resultado do filtro |
|---|---|---|---|
| 1 | Uma linha de costura que "costura" as seções no scroll | associativo | ❌ **Saturação:** é uma mecânica comum (traço SVG que se desenha com o scroll). **Substituição:** serve para qualquer marca de costura. |
| 2 | Layout em patchwork, com blocos de tecido e pontos visíveis | estrutural | ❌ Clichê de artesanato e genérico. Vira grade de cards fantasiada. |
| 3 | A etiqueta de couro do bolso traseiro (W32 L34) virando ficha de fatos | transposição | ⚠️ É boa, mas como detalhe. Entra como recurso da Rota A. |
| 4 | Mapa do trajeto POA ↔ sua cidade, com carimbos | associativo | ❌ Sem dado real de cidades atendidas, convida a inventar números. |
| 5 | Etiqueta de postagem como página | associativo | ⚠️ Serve a qualquer serviço por correio e arrisca imitar a identidade dos Correios (licenciamento). Absorvida pela Rota A de forma genérica. |
| 6 | Fita métrica como linha do tempo dos 10 dias úteis | transposição | ⚠️ Dez marcas para dez dias é bonito, mas fraco como ideia central. Fica como detalhe possível. |
| 7 | Bilhete manuscrito do ateliê | associativo | ❌ Exigiria inventar pessoas ou falas. Viola a verdade do produto. |
| 8 | Só tipografia e um fio, sem imagem nenhuma | subtração | ⚠️ Passa no teste de substituição só pela cópia. Fica fria demais para um público afetivo. |
| 9 | **Cartão de conserto amarrado com um fio**: a página é a ficha que acompanha a peça | associativo + transposição | ✅ → **Rota A** |
| 10 | **Banho de índigo**: o scroll mergulha a página, que escurece etapa por etapa | transposição de processo | ✅ → **Rota B** |
| 11 | **O rasgo**: a categoria mostra peça impecável e a Fio mostra o dano, com fios brancos de trama | inversão | ✅ → **Rota C** |

---

## 3. Rotas

### Rota A: "Ficha de Conserto"

**Ideia em uma frase:** a página é o cartão de conserto que a Fio amarraria na peça no balcão, agora viajando com ela pelo correio. Cada etapa do processo é um campo preenchido nesse cartão.

**Direção de arte:**
- **Tipo:** os dados dos campos ("Prazo", "A partir de", "Frete") em `ui-monospace`, com voz de formulário de oficina. Títulos em `system-ui` com peso 800–900 e entrelinha apertada.
- **Cor:** papel kraft/manilha (como um tag real, não creme decorativo), tinta azul-índigo e um único carimbo em laranja de pesponto.
- **Composição:** no celular, um único cartão vertical ocupa a largura. Os campos são separados por linhas pontilhadas de picote. As etapas do processo viram checkboxes de status: recebida, diagnóstico com fotos, orçamento, aprovada, devolvida.
- **Imagem:** SVG de cartão com ilhós e barbante, mais pequenos pictogramas de traço.
- **Movimento:** discreto. O cartão balança levemente no barbante ao carregar (desligado com `prefers-reduced-motion`).

**Elemento-assinatura:** no hero, o cartão pendurado por um fio real em SVG, entrando pelo topo da tela, com o furo do ilhó. O CTA **"Enviar minha peça"** fica impresso no próprio cartão, como o campo final a preencher.

**Risco:**
- Lê como burocracia ou papelada, frio para quem chega afetivamente do Instagram.
- **Teste de substituição:** um cartão de conserto serve também para sapateiro ou relojoeiro. É específico de conserto, mas não de jeans.
- Skeuomorfismo de papel pode parecer datado se não for bem desenhado.

**Teste mais barato:** montar só o hero e a seção "como funciona" a 360 px e mostrar por 5 segundos a 5 pessoas do público. Elas conseguem dizer **o que** é o serviço e **que é pelo correio**? E perguntar se "parece confiável" ou "parece formulário".

---

### Rota B: "Banho de Índigo"

**Ideia em uma frase:** rolar a página é mergulhar o tecido no índigo. Cada seção é um banho, e o fundo escurece do algodão cru até o índigo profundo, onde fica o CTA.

**Direção de arte:**
- **Cor:** cinco patamares discretos, um por etapa do processo, de algodão cru (greige, a cor real do fio antes do tingimento) até o índigo quase preto. O texto inverte de escuro para claro no terceiro banho. É uma escala **em degraus**, sem gradiente contínuo, para garantir contraste.
- **Tipo:** `system-ui` grande e calmo, com peso médio e escala generosa. Monoespaçada só para preço e prazo.
- **Textura:** sarja desenhada em CSS (`repeating-linear-gradient` diagonal 2/1) que fica mais visível conforme escurece.
- **Movimento:** a transição entre patamares sobe como uma linha d'água no scroll, e é estática com `reduced-motion`.

**Elemento-assinatura:** a linha d'água de índigo. A borda entre seções é uma curva líquida que "molha" o tecido. Ela conversa diretamente com o serviço real de retingimento em índigo.

**Risco:**
- O começo em algodão cru pode cair no reflexo "creme + serif" que o skill pede para evitar. A justificativa é material (é o fio cru), mas o resultado pode parecer genérico.
- **Contraste nos tons médios (inferido):** o terceiro e o quarto banho são onde o texto fica mais difícil de ler e exigem verificação.
- A ideia é mais atmosfera do que mensagem. Não mostra **conserto**, só tingimento, que é um dos quatro serviços.

**Teste mais barato:** renderizar os cinco patamares com o texto real e medir o contraste WCAG de cada um (alvo de 4,5:1 no corpo). Se dois patamares falharem, a rota perde a progressão.

---

### Rota C: "O Rasgo" ★ recomendada

**Ideia em uma frase:** onde a categoria mostra a peça nova e perfeita, a Fio abre com o dano: um campo de sarja índigo com um rasgo de verdade, os fios brancos da trama à mostra. A página é sobre o que acontece entre o rasgo e o remendo.

**Direção de arte:**
- **Composição:**
  - **Hero em tela cheia no celular:** sarja índigo desenhada em CSS/SVG e um rasgo horizontal em SVG, com fios brancos soltos e bordas desfiadas. O título fica **dentro** da abertura do rasgo, em branco-trama sobre o vão.
  - **Restante da página:** limpo e legível, seções sobre fundo índigo e trama clara alternados.
  - **Processo:** uma lista vertical numerada de 1 a 5, sem cards com ícone. A ourela (filete branco e laranja) corre na borda esquerda como espinha da sequência.
- **Tipo:**
  - **Títulos:** `system-ui` em 800–900, compacto e caixa baixa. Fala como pessoa que conserta, não como marca de luxo.
  - **Fatos:** "10 dias úteis", "a partir de R$ 60" e "frete de ida e volta incluso no orçamento" em `ui-monospace`, como etiqueta costurada.
  - **Fallback:** o desenho precisa funcionar em `system-ui` genérico. Não depender de Bahnschrift ou SF.
- **Paleta (valores iniciais, inferidos e a validar):**

  | Papel | Valor |
  |---|---|
  | índigo | `#1E2B55` |
  | índigo profundo | `#121A36` |
  | trama | `#EEEBE3` |
  | pesponto | `#D9822B` |

  O pesponto fica perto de 4,4:1 sobre o índigo (estimativa). Usar **só em texto ≥ 24 px, linhas de costura e foco**, nunca no corpo.
- **Serviços:** quatro amostras de tecido em SVG, cada uma mostrando o próprio conserto:
  - entreperna cerzida;
  - remendo **aparente**, com pontos laranja visíveis, ao lado de remendo **invisível**, onde o pano some na sarja;
  - zíper e botão de rebite;
  - degradê de retingimento.

  São ilustrações do tipo de serviço, **sem antes e depois "reais"**, sem fotos e sem resultados prometidos.
- **Movimento:** um único momento caro. Quando a seção de serviços entra, o pesponto laranja se costura sobre a amostra de remendo aparente (`stroke-dashoffset`, cerca de 1,2 s, uma vez). O hero não tem animação: o rasgo fica parado, porque é a verdade do cliente. Com `prefers-reduced-motion`, tudo é mostrado já costurado. CTA fixo no rodapé do celular depois do hero, com alvo ≥ 44 px.
- **Cópia (sugestões a validar, sem afirmações novas):**
  - **Hero:** "Teu jeans tem conserto. Manda pelo correio." O "teu" é uma marca gaúcha de Porto Alegre; é escolha de voz, e o cliente pode preferir "seu".
  - **Subtítulo:** "Ateliê em Porto Alegre. Você só aprova depois de ver as fotos do diagnóstico e o orçamento."
  - **Botão:** **Enviar minha peça**.

**Elemento-assinatura:** o rasgo do hero, com os fios brancos da trama. É o único gesto que não serve a nenhum concorrente de outro material e que qualquer pessoa que já rasgou um jeans reconhece em meio segundo. Toda a ousadia é gasta aí, e o resto da página é sereno.

**Por que é a recomendada:**
1. **Passa no teste de substituição:** a trama branca no índigo só existe no denim.
2. **Tem tensão produtiva:** mostrar o dano em vez da perfeição é exatamente o valor de quem prefere consertar a comprar. Também prepara a promessa do diagnóstico honesto, porque a gente olha o rasgo de frente.
3. **Funciona no celular vindo do Instagram:** o hero se explica sem rolar.
4. **Cabe no "sem dependências":** a ousadia está no desenho SVG/CSS, não em foto nem webfont.

**Risco:**
- **Craft:** um rasgo mal desenhado parece sujeira ou "glitch". A qualidade do SVG decide a rota.
- **Peso:** um SVG muito detalhado pode pesar e prejudicar o LCP no celular.
- **Leitura negativa:** dano pode soar como "estragado" se a cópia não virar a chave logo.
- **Legibilidade:** título dentro do rasgo pode quebrar em larguras estreitas.

**Teste mais barato:** desenhar só o hero (rasgo e título) a 360 px e a 1440 px, com orçamento de **≤ 25 KB de SVG inline** (meta inferida). Fazer um teste de 5 segundos com 5 pessoas: "o que esse lugar faz?" Se alguém responder "loja de jeans rasgado/destroyed", a cópia ou o desenho precisam corrigir a leitura. Fazer em paralelo um teste de contraste do título sobre o vão do rasgo.

---

## 4. O que vale para todas as rotas

- **Fatos inegociáveis:** nome Fio; Porto Alegre (RS); os quatro serviços exatamente como no brief; o fluxo de cinco etapas; **10 dias úteis contados após a aprovação do orçamento**; **a partir de R$ 60** para conserto simples; frete de ida e volta **incluso no orçamento**. Isso não deve virar "frete grátis", que muda o sentido. CTA principal: "Enviar minha peça".
- **Proibido:** depoimentos, números de clientes, prêmios, certificações, parcerias, selos de confiança, notas por estrelas, fotos de antes e depois "reais", e contadores do tipo "+500 peças".
- **Sem identidade dos Correios:** dizer "pelo correio" de forma genérica, sem logo, amarelo/azul institucional ou o layout da etiqueta oficial.
- **Acessibilidade:** contraste AA no corpo, foco visível (pode ser o pesponto laranja com espessura de 2 px ou mais), `prefers-reduced-motion`, SVG decorativo com `aria-hidden` e o rasgo do hero com texto alternativo curto, sem depender de hover.
- **Técnica:** um único `index.html`, sem rede externa, fontes do sistema e SVG/CSS próprios (originais, sem traçar marcas de terceiros).

## 5. Decisão

**Recomendo a Rota C, "O Rasgo".** A Rota A é a alternativa mais forte se o cliente preferir colocar a confiança no processo acima da emoção. Os campos de status dela podem inclusive inspirar a seção "como funciona" da C sem virar uma segunda ideia. A Rota B fica como opção se o retingimento virar o carro-chefe de uma campanha específica.

## 6. Pendências para o cliente

- **Destino do CTA:** o brief diz que a pessoa "preenche um pedido", mas não diz onde: formulário embutido, link externo, WhatsApp ou e-mail. Quem construir a página precisa dessa resposta. Não inventar.
- **Contatos:** o @ do Instagram, o e-mail e o endereço do ateliê não estão no brief. Não inventar.
- **Voz:** confirmar "tu/teu" (gaúcho) ou "você/seu" (neutro nacional).

```json
{"agent": "creative-director", "status": "DONE",
 "scope": {"revision": "working tree (não verificada via git)", "paths": ["BRIEF.md"], "commands_run": ["Read BRIEF.md", "Glob **/*", "Skill product-art-direction"]},
 "result": [
  {"insight": "Pelo correio, o cliente entrega uma peça querida a um desconhecido distante; a página precisa substituir o balcão — mostrar o dano com honestidade e provar que nada acontece sem aprovação (fotos do diagnóstico + orçamento antes). Matéria própria: sarja de urdidura azul e trama branca (rasgo revela fios brancos), pesponto laranja, ourela, cartão de conserto, banho de índigo, 'Fio' como matéria do conserto. Restrição: arquivo único sem dependências → fontes do sistema, só SVG/CSS."},
  {"route": "A — Ficha de Conserto", "idea": "A página é o cartão de conserto amarrado à peça, viajando pelo correio; cada etapa é um campo/estado preenchido.", "art_direction": "Kraft/manilha + tinta índigo + carimbo laranja; ui-monospace nos campos, system-ui 800–900 nos títulos; cartão vertical único no celular com picotes; etapas como checkboxes de status; balanço sutil do cartão (reduced-motion respeitado).", "signature": "Cartão SVG pendurado por um fio real com ilhó no hero, CTA 'Enviar minha peça' impresso no cartão.", "risk": "Pode ler como burocracia; serve a qualquer conserto por correio (falha parcial no teste de substituição); skeuomorfismo datado.", "test": "Hero + 'como funciona' a 360 px, teste de 5 s com 5 pessoas: entendem o serviço e o envio por correio? Parece confiável ou formulário?", "recommended": false},
  {"route": "B — Banho de Índigo", "idea": "Rolar é mergulhar: a página escurece em 5 patamares, do algodão cru ao índigo profundo, onde fica o CTA.", "art_direction": "5 patamares discretos (não gradiente) ligados às 5 etapas; texto inverte no 3º; sarja em CSS que se intensifica; system-ui calmo, mono para preço/prazo; linha d'água que sobe no scroll.", "signature": "A linha d'água de índigo entre seções, eco do serviço de retingimento.", "risk": "Início cru flerta com o default creme; contraste nos tons médios; é atmosfera, não mostra conserto.", "test": "Renderizar os 5 patamares com texto real e medir contraste WCAG (≥4,5:1 no corpo); se 2 falharem, a rota cai.", "recommended": false},
  {"route": "C — O Rasgo", "idea": "Inverter a categoria: em vez da peça perfeita, abrir com o dano — sarja índigo com um rasgo de fios brancos de trama; a página é o caminho do rasgo ao remendo.", "art_direction": "Hero full-bleed de sarja CSS/SVG com rasgo SVG e título dentro do vão; depois seções limpas alternando índigo e trama; ourela como espinha do processo 1–5 (sem cards com ícone); system-ui 800–900 compacto + ui-monospace para prazo/preço/frete; paleta inicial índigo #1E2B55, índigo profundo #121A36, trama #EEEBE3, pesponto #D9822B (só ≥24 px/linhas/foco, a validar); 4 amostras SVG ilustrando os serviços sem antes/depois; um único momento de motion (pesponto se costurando no remendo aparente), reduced-motion mostra costurado; CTA fixo no rodapé móvel.", "signature": "O rasgo do hero com fios brancos de trama — específico do denim, entendido em meio segundo.", "risk": "Qualidade do SVG decide tudo (pode parecer sujeira/glitch); peso/LCP; leitura de 'jeans destroyed à venda'; legibilidade do título no vão.", "test": "Só o hero a 360 e 1440 px, SVG ≤25 KB, teste de 5 s com 5 pessoas ('o que esse lugar faz?') + contraste do título sobre o vão.", "recommended": true}
 ],
 "not_covered": ["Sem pesquisa de referências web (web-reference-researcher não usado; direção fundamentada no material e no brief)", "Nenhum protótipo renderizado ou medido; contrastes e orçamento de peso são inferidos e precisam de medição", "Skills opcionais (brand-identity-system, logo-design, web-motion-engineer, premium-landing-builder) não carregados — não necessários nesta etapa"],
 "escalations": ["Destino do CTA 'Enviar minha peça' / do formulário de pedido não definido no brief", "Instagram, e-mail e endereço do ateliê não fornecidos — não inventar", "Confirmar voz 'tu/teu' (gaúcha) vs 'você/seu'"]}
```