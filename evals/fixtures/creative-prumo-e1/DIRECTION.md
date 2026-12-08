# Prumo: direção criativa da landing page

Escolhi a rota B, **"Dois turnos"**. Abaixo estão o insight, as três rotas que comparei, o motivo da escolha e a direção completa para alguém construir a página sem precisar falar comigo. Eu não construí a página.

---

## 1. Insight e tensão

**O que o produto significa.** A Prumo não vende "reforma bonita". Ela faz um espaço de até 60 m² servir para duas coisas que brigam entre si: **morar e trabalhar**. A mesma mesa serve para o almoço e para a reunião. O mesmo quarto é para dormir e para fazer chamada de vídeo. O cliente não pede metros a mais. Ele precisa que cada metro funcione nos dois horários.

**A tensão.** A Prumo precisa conquistar a confiança de um desconhecido sem fotos de obra, sem depoimentos e sem números de portfólio. O que ela tem de concreto é a forma como o trabalho é feito: um processo claro, prazo fechado, preço público e o desenho técnico. **Desenho é a língua de quem é arquiteta.** Aqui a ilustração não substitui uma foto que faltou. Ela é a prova mais honesta do ofício.

**A leitura óbvia, que fica de fora.** "Pequeno e aconchegante": bege, serifa, foto de sala com planta no vaso, "cada cantinho pensado para você". Qualquer estúdio de interiores do Brasil poderia usar isso. Ficou de fora de propósito.

**O nome.** O prumo é a ferramenta que mostra a vertical verdadeira. Usei isso como um gesto discreto de marca (ver a seção 4), não como ideia central.

---

## 2. As três rotas que comparei

| | A. Conta aberta | **B. Dois turnos (escolhida)** | C. Caderno de medida |
|---|---|---|---|
| **Do que trata** | Custo e transparência | **O uso: o mesmo espaço em dois horários** | O método: medir, propor, detalhar |
| **Ideia** | A página é um orçamento aberto: tudo o que custa e quanto tempo leva, sem letra miúda. | Um apartamento, dois turnos: a página mostra a mesma planta às 9h e às 21h. | A página é a caderneta de levantamento da arquiteta: cotas, croquis, anotações à margem. |
| **Origem** | O brief traz preço e prazo públicos, coisa rara no setor. | O público "mora e trabalha em casa". O conflito está no próprio pedido. | Visita, levantamento e marcenaria detalhada: o método é o que a Prumo tem de visível. |
| **Título** | "R$ 450 para começar. E eles voltam para você." | **"Um apartamento. Dois turnos."** | "Antes de desenhar, a gente mede." |
| **Assinatura visual** | Recibo vertical que vai crescendo com a rolagem, linha a linha. | **Planta interativa 9h ↔ 21h: a marcenaria se transforma diante da pessoa.** | Cotas que se desenham com a rolagem e bilhetes escritos à mão. |
| **Risco** | Parecer só barato e frio. Fala de preço antes de falar de valor. | A ilustração cair no "cartunesco" ou ficar decorativa. | Bonito para arquitetos e pouco claro para leigos no celular. Letra manuscrita em SVG é difícil de fazer bem. |
| **Teste barato** | Mostrar o título a 5 pessoas do público e perguntar o que a Prumo faz. | Prototipar só a planta com o botão 9h/21h a 360 px e ver se a pessoa entende a transformação em 5 s, sem legenda. | Desenhar uma tela de hero e ver se ela comunica "reforma" ou "papelaria". |

### Por que B

- **Um concorrente não poderia dizer isso sem mudar nada.** "Dois turnos" vale só para quem reforma apartamentos pequenos para home office, que é exatamente e somente o que a Prumo faz.
- **A ideia continua organizando a página depois da primeira tela.** O mesmo desenho volta no processo (duas propostas de layout = A/B da mesma planta), no detalhe da marcenaria e no preço (a metragem da planta alimenta a calculadora).
- **A ideia gera o próprio título** e cabe numa mensagem de WhatsApp, que é por onde o público chega.
- **Ela resolve a falta de fotos com honestidade**, usando o desenho técnico, que é o que a Prumo de fato entrega.
- A rota A aparece dentro de B como seção ("Quanto custa"). A linguagem de cota da rota C aparece como tratamento gráfico. As duas reforçam B sem disputar a ideia central.

---

## 3. A direção escolhida: "Dois turnos"

### Ideia em uma frase
**O mesmo apartamento pequeno, às 9h e às 21h: a Prumo desenha o espaço para que ele mude de função sem você mudar de casa.**

### Restrições obrigatórias (valem para cada elemento)
- **Fatos permitidos (somente estes):** Recife, Olinda e Jaboatão dos Guararapes. Apartamentos de até 60 m². Projeto de interiores com marcenaria sob medida e acompanhamento da obra. Processo: visita técnica → levantamento das medidas → duas propostas de layout → projeto executivo com marcenaria detalhada → acompanhamento quinzenal. **5 semanas da visita técnica ao projeto executivo; a obra não está incluída nesse prazo.** Visita técnica R$ 450, descontada do projeto se ele for contratado. Projeto a partir de R$ 180/m².
- **Não pode existir:** depoimentos, número de projetos, prêmios, publicações, logos de marcas parceiras, "clientes satisfeitos", fotos de obra ou retratos. Também não crie nenhum cronograma semana a semana: o brief só garante o total de 5 semanas.
- **Toda planta é ilustrativa**, com o rótulo visível: "Planta ilustrativa, não é um projeto entregue."
- **Técnica:** um único `index.html` com CSS e JS embutidos. Zero requisições externas (nem fontes, nem analytics, nem CDN). Imagens só em SVG inline ou CSS.
- **Acessibilidade:** WCAG 2.2 AA, contraste mínimo de 4.5:1 no texto e 3:1 em elementos gráficos essenciais. Tudo funciona com teclado. `prefers-reduced-motion` é respeitado. A página continua compreensível sem JS (a planta aparece no estado 9h e o formulário tem um fallback, ver a seção 6).

### Tom de voz e texto
Direto, prático e na primeira pessoa do plural ("a gente mede"; tanto "a gente" quanto "nós" servem, desde que um só seja usado na página toda). Frases curtas. Nada de "sonhos", "lar dos seus sonhos" ou "aconchego". Medidas e números sempre exatos. Trate o leitor por "você".

### Tipografia (só fontes do sistema)
- **Títulos e texto:** `font-family: "Avenir Next", "Segoe UI Variable Display", "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;`
  - Títulos com peso 600–700, `letter-spacing: -0.02em` e altura de linha de 1.05.
  - Escala fluida: H1 `clamp(2.5rem, 8vw, 5.5rem)`, H2 `clamp(1.75rem, 4.5vw, 3rem)`, texto `1.0625rem/1.55`.
- **Cotas, números, rótulos de planta e preços:** `font-family: ui-monospace, "SF Mono", "Cascadia Mono", Consolas, "Roboto Mono", monospace;` com `font-variant-numeric: tabular-nums`. A fonte mono é a "voz da prancheta": use-a **só** para medidas, horários, preços e rótulos técnicos, nunca para texto corrido.
- Não use eyebrows/pílulas acima de cada título. O único rótulo recorrente é o carimbo de horário (ver abaixo).

### Cor: dois turnos, duas paletas
A página tem dois temas, e o botão 9h/21h troca as variáveis CSS do **site inteiro**, não só da planta.

| Token | Turno 9h (padrão) | Turno 21h |
|---|---|---|
| `--fundo` | `#EDEFEC` (cinza-concreto claro, frio) | `#13202B` (azul-noite) |
| `--tinta` (texto e traço) | `#1A1F1C` | `#ECE7DA` |
| `--traco-fino` (mobiliário, cotas) | `#5B625E` | `#9AA6AE` |
| `--madeira` (marcenaria: a cor da Prumo) | `#8A4A1E` em texto e traço; preenchimento `#C9874F` | preenchimento `#C9874F`, traço `#E0A46D` |
| `--luz` | n/a (luz do dia = fundo) | `#F2C14E` (cone de luz da luminária) |
| `--acao` (botão principal) | fundo `#1A1F1C`, texto `#EDEFEC` | fundo `#F2C14E`, texto `#13202B` |

- A lógica: o neutro é a arquitetura, a **madeira é o que a Prumo acrescenta**, e a luz mostra que turno é. A madeira é a única cor quente nos dois temas. Use-a só onde houver marcenaria ou ação da Prumo.
- **Contraste (estimado, conferir com ferramenta antes de publicar):** `#8A4A1E` sobre `#EDEFEC` ≈ 6:1. `#F2C14E` sobre `#13202B` ≈ 9:1. `#ECE7DA` sobre `#13202B` ≈ 13:1. Não use `#C9874F` como cor de texto sobre o fundo claro.
- O tema inicial é sempre 9h. Não siga o `prefers-color-scheme`: o tema é narrativa, não preferência do sistema. Se a pessoa escolher 21h, guarde a escolha em `sessionStorage`.

### Composição
- A grade tem 12 colunas no desktop (máximo de 1200 px) e 4 colunas no celular, com margens laterais de 20 px.
- **Desktop:** a planta fica fixa (`position: sticky`) à direita, em 7 colunas. O texto rola à esquerda, em 5 colunas. A planta muda de estado conforme a seção visível.
- **Celular (prioridade, 360 px):** a planta aparece no topo de cada seção onde ela muda, em largura total e com altura máxima de 52vh. Não use sticky no celular porque come a tela. Uma barra fixa no rodapé mostra "Agendar visita técnica · R$ 450" depois que o hero sai da tela e se esconde quando o formulário está visível.
- Muito espaço em branco. Linhas de cota finas (1 px) como divisórias entre seções, no lugar de cards. **Proibido usar grade de 3 cards com ícone.**

### Linguagem de imagem: a planta
- **Um único apartamento ilustrativo de 42 m²** (sala/cozinha integrada, 1 quarto, banho, varanda pequena). Desenho em planta baixa vista de cima, traço técnico: paredes em `--tinta` com 6 px de espessura proporcional, mobiliário em `--traco-fino` com 1.25 px e **marcenaria preenchida em `--madeira`**. Cotas externas em fonte mono ("6,40", "3,10"…). Sem perspectiva, sem pessoas, sem plantas de vaso, sem sombra decorativa.
- **Estado 9h, trabalhar:** um painel de marcenaria na sala está aberto e revela uma bancada de trabalho com cadeira. A mesa de jantar está recolhida, encostada na parede. No quarto, a cama tem um painel que esconde o fundo da chamada de vídeo. Rótulos mono: "bancada 1,60 × 0,55", "painel de correr".
- **Estado 21h, morar:** o painel fecha e a bancada some. A mesa abre para 4 lugares. Um cone de `--luz` sai da luminária sobre a mesa. Os rótulos mudam: "mesa aberta 1,40 × 0,80".
- **Construção:** um SVG só, com grupos `#turno-9h`, `#turno-21h` e `#comum`, no `viewBox="0 0 640 520"`. A transição é feita com `opacity` e `transform` em grupos, e o painel de correr se desloca com `translateX`. Não faça morph de path complexo.
- O rótulo "Planta ilustrativa, não é um projeto entregue" fica sempre visível no canto da planta, em fonte mono de 12 px.

### Movimento
- **Temperamento:** mecânico e preciso, como uma gaveta de marcenaria bem regulada, sem elástico nem bounce. Easing `cubic-bezier(.2,.7,.1,1)` e duração de 600–700 ms na troca de turno, 300 ms em hover e foco.
- **Assinatura:** na troca de turno, o painel de madeira desliza, os móveis trocam e o fundo da página faz transição de cor em 700 ms.
- **Ao rolar:** as cotas da seção "Como funciona" se desenham com `stroke-dashoffset` quando entram na tela (IntersectionObserver), uma única vez.
- **`prefers-reduced-motion: reduce`:** a troca é instantânea, sem deslizar, e as cotas aparecem já desenhadas.
- Não use parallax, cursor customizado nem scroll-jacking.

### O gesto do nome
O logotipo é a palavra **Prumo** em sans 700. A haste vertical do "P" se prolonga para baixo como um fio de prumo, com um pequeno losango na ponta. Faça em SVG simples, sem animação. **Marque como provisório:** a Prumo pode já ter uma marca, e nesse caso a marca existente substitui este gesto.

---

## 4. Narrativa, seção por seção

Os textos são uma proposta final. Ajustes de tom são permitidos, mas fatos novos não.

**0. Topo (header).** Logo Prumo à esquerda. À direita, o botão de turno (ver o hero) e o link "Agendar visita". No celular, só o logo e o link.

**1. Hero: o conflito.**
- Carimbo em mono, que é o próprio botão de turno: `[ 09:00 trabalhar | 21:00 morar ]`. É um `role="radiogroup"` com dois `radio`, rótulos completos para leitores de tela ("Ver o apartamento às 9h, modo trabalho") e navegação por setas.
- H1: **"Um apartamento. Dois turnos."**
- Subtítulo: "A Prumo projeta a reforma de apartamentos de até 60 m² para quem mora e trabalha no mesmo lugar. Marcenaria sob medida, acompanhamento da obra. Recife, Olinda e Jaboatão dos Guararapes."
- Botão principal: **"Agendar visita técnica"**, que leva para `#agendar`. Abaixo, em mono pequeno: "R$ 450 · descontada do projeto se você contratar".
- A planta ocupa o lado direito (desktop) ou fica abaixo do texto (celular). Uma microdica sob a planta, só na primeira visita: "Toque em 21:00 e veja a sala mudar."

**2. "O mesmo metro, duas funções."** Três frases curtas, sem cards, separadas por linhas de cota:
- "A mesa do almoço não precisa ser a mesa da reunião."
- "O fundo da chamada de vídeo não precisa ser a sua cama."
- "Guardar o trabalho às 18h precisa ser um gesto, não uma mudança."

Fechamento: "É disso que a gente cuida. Só disso: apartamentos de até 60 m²."

**3. "Como funciona": 5 semanas, da visita ao projeto executivo.** Uma linha vertical (o fio de prumo) desce pela seção, com 5 marcações. A planta acompanha cada passo:
1. **Visita técnica.** "A gente vai até o seu apartamento e entende como você usa cada canto, de manhã e de noite." A planta aparece só com o contorno vazio.
2. **Levantamento das medidas.** As cotas da planta se desenham.
3. **Duas propostas de layout.** "Você recebe duas soluções diferentes para o mesmo espaço e escolhe uma." A planta ganha um segundo botão `[ Proposta A | Proposta B ]` com dois arranjos ilustrativos, por exemplo bancada na sala ou bancada no quarto.
4. **Projeto executivo com marcenaria detalhada.** A planta dá zoom (com `transform` no viewBox) na bancada e mostra uma vista frontal simples com cotas de altura em mono (75 cm, 2,40 m).
5. **Acompanhamento quinzenal da obra.** Fecha com uma nota em destaque, em mono: **"5 semanas = da visita técnica ao projeto executivo. A obra vem depois e não entra nesse prazo."**

Não atribua semanas a cada etapa.

**4. "Quanto custa."** Duas linhas como num orçamento, com valores em mono alinhados à direita:
- `Visita técnica ............ R$ 450` com a nota "descontada do projeto se ele for contratado"
- `Projeto .......... a partir de R$ 180/m²`

**Calculadora**, que fica dentro da seção e não vira seção própria:
- Campo "Metragem aproximada do seu apartamento (m²)", com `inputmode="numeric"`, mínimo 10 e máximo 60, valor inicial 42 (a planta ilustrativa).
- Saída ao vivo (`aria-live="polite"`): "Projeto a partir de **R$ 7.560**". A conta é `m² × 180`, formatada em pt-BR.
- Legenda fixa: "Valor de referência mínimo. O preço final sai depois da visita técnica."
- Se o valor passar de 60: "A Prumo trabalha só com apartamentos de até 60 m²." Mostre isso sem bloquear a leitura do resto da página.
- **Não** subtraia os R$ 450 automaticamente, porque a regra de desconto se aplica ao valor final contratado. Repita só a frase do desconto.

**5. "É para você se…" / "Não é para você se…"** Duas colunas no desktop, empilhadas no celular:
- É: "seu apartamento tem até 60 m²"; "fica em Recife, Olinda ou Jaboatão dos Guararapes"; "você mora e trabalha nele".
- Não é: "o imóvel tem mais de 60 m²"; "você precisa da obra pronta em 5 semanas: esse é o prazo do projeto".

**6. "Quem desenha."** Texto curto, sem foto: "A Prumo é um estúdio de duas arquitetas sócias em Recife. Até hoje, todo cliente chegou por indicação." Isso é fato do brief; não troque por "dezenas de clientes". Os nomes e o registro profissional entram aqui **somente se a Prumo confirmar** (ver pendências). Sem esses dados, a seção fica com o texto genérico.

**7. Formulário: "Agendar visita técnica".** `id="agendar"`. A planta aparece pequena, no turno escolhido pela pessoa. Detalhes na seção 6.

**8. Perguntas rápidas.** Use `<details>` e só respostas que estão no brief:
- "A visita é paga?" Sim, R$ 450, descontada do projeto se ele for contratado.
- "Quanto tempo leva?" 5 semanas da visita ao projeto executivo. A obra não está incluída nesse prazo.
- "Vocês acompanham a obra?" Sim, com acompanhamento quinzenal.
- "Atendem onde?" Recife, Olinda e Jaboatão dos Guararapes.

**9. Rodapé.** Logo, cidades atendidas, link de WhatsApp (número a confirmar) e "© Prumo". A frase final repete o título em mono: "09:00 / 21:00 · mesmo endereço."

---

## 5. Onde a ousadia vai (e onde não vai)
- **A ousadia vai** na planta interativa e na troca de tema da página inteira entre 9h e 21h. Este é o único "efeito" da página.
- **Fica contido:** todo o resto (tipografia de sistema, linhas finas, sem cards, sem gradientes, sem brilhos). Se o tempo de construção apertar, corte primeiro as cotas animadas e o zoom no passo 4, e **nunca** o botão 9h/21h.

---

## 6. Jornada de conversão (precisa funcionar)

**Campos** (todos obrigatórios, com `<label>` visível, sem depender de placeholder):
1. **Nome**: `autocomplete="name"`.
2. **Cidade**: select com Recife / Olinda / Jaboatão dos Guararapes. Não está no brief como campo, mas evita pedidos fora da área de atendimento. Se a Prumo não quiser esse campo, troque por uma nota acima do formulário.
3. **Bairro**: texto livre.
4. **Metragem aproximada (m²)**: numérico, de 10 a 60. Vem preenchido com o valor da calculadora, se a pessoa usou. Acima de 60, aparece uma mensagem educada e o envio fica bloqueado.
5. **WhatsApp**: `type="tel"`, `inputmode="tel"`, `autocomplete="tel"`, máscara leve `(81) 9xxxx-xxxx` sem travar outros DDDs. Validação mínima de 10–11 dígitos.

**Envio:** como a página não tem servidor, o botão **"Agendar visita técnica"** monta uma mensagem e abre `https://wa.me/55XXXXXXXXXXX?text=...` (URL-encoded):
> "Olá, Prumo! Quero agendar uma visita técnica. Nome: {nome}. Bairro: {bairro}, {cidade}. Metragem aproximada: {m²} m². Meu WhatsApp: {tel}."

- Abra na mesma aba no celular e em nova aba no desktop.
- Antes do botão, em texto pequeno: "Ao tocar, o WhatsApp abre com a mensagem pronta. Você revisa e envia. A visita custa R$ 450 e é descontada do projeto se ele for contratado."
- **Depois do clique:** mostre um estado de confirmação na página ("Mensagem pronta no WhatsApp. Se não abriu, toque aqui.") com o mesmo link e um botão "Copiar mensagem".
- **Erros:** mensagens por campo, associadas por `aria-describedby`. O foco vai para o primeiro campo com erro.
- **Sem JS:** o `<form>` tem `action` apontando para `https://wa.me/55XXXXXXXXXXX` (abre a conversa sem texto pronto) e a nota "Ou chame direto no WhatsApp".
- **Privacidade:** nada é armazenado nem enviado a terceiros pela página. Os dados só saem quando a própria pessoa envia a mensagem no WhatsApp. Diga isso em uma linha.

**⚠ Confirmar com a Prumo antes de publicar:** o número de WhatsApp (placeholder `55XXXXXXXXXXX`), se o canal de destino é mesmo WhatsApp (ou e-mail/formulário com backend), os nomes das sócias e o registro no CAU, e se já existe logotipo.

---

## 7. Risco principal e teste
- **Risco:** a planta parecer ilustração decorativa ou "de app de imobiliária" e não desenho de arquiteta, ou o público leigo não entender a transformação.
- **Teste mais barato:** antes de construir o resto, prototipe só o hero com a planta e o botão a 360 px. Mostre para 5 pessoas do público (quem mora e trabalha em apartamento pequeno) e pergunte: "O que mudou entre as duas imagens? O que essa empresa faz?" Passa se pelo menos 4 descreverem "a mesa/bancada vira outra coisa" e "reforma/projeto de apartamento pequeno". Se falhar, aumente a diferença entre os estados (o painel de madeira mais visível) antes de mexer em qualquer outra coisa.

## 8. Critérios de aceite para quem construir
- Arquivo único, zero requisições externas (verificar na aba Network).
- Sem rolagem horizontal a 360 px. O botão principal aparece sem rolar a 360×740.
- O botão 9h/21h funciona com toque, mouse e teclado, e é anunciado corretamente por leitor de tela.
- A calculadora mostra R$ 7.560 para 42 m² e R$ 10.800 para 60 m², e recusa valores acima de 60.
- O link do WhatsApp abre com a mensagem correta e acentuada.
- Nenhum número, depoimento, foto ou alegação fora da lista de fatos. O rótulo de planta ilustrativa aparece.
- Contraste AA conferido nos dois temas.

---

```json
{"agent": "creative-director", "status": "DONE",
 "scope": {"revision": "working tree", "paths": ["BRIEF.md"], "commands_run": ["Read BRIEF.md", "Glob **/*", "Skill product-art-direction"]},
 "result": [
  {"insight": "Quem tem até 60 m² e trabalha em casa não precisa de mais metros: precisa que o mesmo metro sirva às 9h e às 21h. Sem fotos nem depoimentos, a confiança vem do processo, do preço e do desenho técnico, a língua do próprio ofício.",
   "tension": "Conquistar a confiança de um desconhecido sem provas sociais nem fotos de obra; morar contra trabalhar no mesmo espaço."},
  {"route": "A. Conta aberta", "idea": "A página como orçamento aberto: tudo o que custa e quanto leva.", "source": "Preço e prazo públicos no brief", "headline": "R$ 450 para começar. E eles voltam para você.", "art_direction": "Recibo vertical, mono tabular, uma cor de destaque", "narrative": "Linhas de orçamento que se somam até o agendamento", "signature": "Recibo que cresce com a rolagem", "risk": "Parecer barato e frio; preço antes do valor", "test": "5 pessoas leem o título e dizem o que a Prumo faz", "recommended": false},
  {"route": "B. Dois turnos", "idea": "O mesmo apartamento pequeno às 9h e às 21h: a Prumo desenha o espaço para mudar de função sem você mudar de casa.", "source": "O público mora e trabalha no mesmo lugar", "headline": "Um apartamento. Dois turnos.", "art_direction": "Planta técnica em SVG, sans do sistema mais mono para cotas, dois temas (concreto claro 9h / azul-noite 21h) com madeira como única cor quente, movimento mecânico preciso", "narrative": "Conflito → como funciona em 5 semanas (a planta vira proposta A/B e depois detalhe de marcenaria) → preço com calculadora → para quem é → quem desenha → formulário WhatsApp → FAQ", "signature": "Botão 9h/21h que transforma a marcenaria da planta e o tema da página inteira", "risk": "A ilustração ficar decorativa ou a transformação não ser entendida", "test": "Protótipo só do hero a 360 px com 5 pessoas do público; aprovado se 4 descreverem a transformação", "recommended": true},
  {"route": "C. Caderno de medida", "idea": "A página como caderneta de levantamento da arquiteta.", "source": "Visita, levantamento e marcenaria detalhada", "headline": "Antes de desenhar, a gente mede.", "art_direction": "Cotas desenhadas, notas manuscritas em SVG, papel quadriculado", "narrative": "Do croqui da visita ao detalhe executivo", "signature": "Cotas que se desenham com a rolagem", "risk": "Ilegível para leigos no celular; manuscrito SVG difícil de fazer bem", "test": "Uma tela de hero: comunica reforma ou papelaria?", "recommended": false}
 ],
 "not_covered": ["Página não construída (fora do escopo pedido)", "Contrastes estimados, não medidos (inferred)", "Skills web-reference-researcher e premium-landing-builder não carregadas; direção baseada no brief e em julgamento próprio"],
 "escalations": ["Confirmar número de WhatsApp e se o destino do agendamento é WhatsApp", "Confirmar nomes das sócias e registro CAU antes de publicá-los", "Confirmar se existe logotipo; o gesto do fio de prumo é provisório", "Confirmar se a Prumo aceita o campo Cidade no formulário (não consta no brief)"]}
```
