# Prumo: direção criativa da landing page

Escolhi a rota A, **"Dois turnos"**. Ela usa como ideia secundária a transparência de preço da rota C. As três rotas avaliadas estão no fim, com o motivo da escolha.

---

## 1. Insight e tensão

**O que o produto significa.** O cliente não procura "um apartamento bonito". Ele procura um apartamento que **aguente dois usos no mesmo metro quadrado**: trabalhar de dia e morar à noite. A Prumo atende só esse caso: até 60 m², para quem mora e trabalha em casa. Um estúdio de interiores genérico não pode dizer isso sem mudar o que faz.

**Tensões no brief**
- Em casa e no trabalho, a mesa, a luz e o silêncio pedem coisas opostas no mesmo espaço.
- O estúdio não tem fotos, depoimentos nem portfólio, mas precisa gerar confiança em quem chega por indicação no WhatsApp. Sem prova social, a confiança tem de vir do **método visível e do preço às claras**.
- A página só pode usar SVG e CSS. Isso parece um limite, mas é a linguagem nativa de uma arquiteta: **o desenho técnico**.

**A leitura óbvia, que evito de propósito:** foto de sala clara, fundo creme com serifa, três cards com ícones ("Projeto / Marcenaria / Obra") e um selo de "X projetos entregues", que aqui seria inventado.

---

## 2. Direção escolhida: "Dois turnos"

**Ideia em uma frase:** o mesmo apartamento pequeno, desenhado em planta, muda de turno diante da pessoa. Às 8h é escritório, às 20h é casa. É isso que a Prumo projeta.

**De onde vem:** do público (morar e trabalhar), do limite de 60 m² e da marcenaria sob medida, que é o que permite um móvel servir aos dois turnos. As **duas propostas de layout** do método reforçam a ideia: o mesmo espaço pode ser resolvido de mais de um jeito.

**Headline:**
> **Um apartamento pequeno pode ter dois turnos.**

**Subtítulo:**
> A Prumo projeta reformas de apartamentos de até 60 m² para quem mora e trabalha em casa. Recife, Olinda e Jaboatão dos Guararapes.

**Assinatura (onde a ousadia é gasta):** um controle **8h / 20h** no hero. Ao alternar, a planta desenhada se reconfigura: a bancada vira mesa de jantar, um painel de correr esconde o canto de trabalho, a luz muda. **A página inteira troca de paleta junto**: papel claro de dia, azul-noite à noite. É o único gesto espetacular da página. O resto é desenho técnico calmo e preciso.

---

## 3. Direção de arte

### Voz tipográfica (só fontes do sistema, sem dependências)
- **Títulos:** `ui-sans-serif, system-ui, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`, peso 700–800, entrelinha apertada (1.05), tracking levemente negativo (−0.02em). Escala: `clamp(2.4rem, 7vw, 5.2rem)` no H1.
- **Corpo:** mesma família, 400, 1.0625rem a 1.125rem, entrelinha 1.55, medida máxima de 62ch.
- **Cotas e anotações** (rótulos da planta, números, prazos, preços): `ui-monospace, "SF Mono", "Cascadia Mono", Consolas, "Roboto Mono", monospace`, 0.75–0.85rem, caixa alta, tracking +0.06em. É a "letra de prancha" da página.
- Não usar serifas nem eyebrows/pílulas acima de cada título. Quando uma seção precisar de rótulo, usar uma **cota** em mono (ex.: `— 02 / MÉTODO`).

### Lógica de cor
A cor obedece ao turno, não à decoração.

| Token | Dia (padrão) | Noite (20h) | Uso |
|---|---|---|---|
| `--papel` | `#FAFAF7` | `#16203F` | fundo |
| `--tinta` | `#14213D` | `#E9ECF5` | texto, traço da planta |
| `--traco-fino` | `#14213D` a 35% | `#E9ECF5` a 35% | hachuras, cotas, grade |
| `--prumo` | `#C23A1C` | `#FF8A5C` | linha de prumo, CTA, destaques |
| `--luz` | `#F2C14E` a 35% | `#F2C14E` a 55% | mancha de luz na planta (janela de dia, luminária à noite) |

- Botão primário: fundo `--prumo` com texto `#FFFFFF` de dia. À noite: fundo `#FF8A5C` com texto `#16203F`. **O construtor deve medir o contraste.** Texto pequeno precisa de pelo menos 4.5:1. Não usar `--prumo` para texto corrido sobre o papel. Os valores e contrastes são estimados, não medidos.
- O turno escolhido no hero vale para a página toda. O padrão é **dia**. Respeitar `prefers-color-scheme` só como valor inicial, e o controle sempre manda.

### Composição
- Grade de 12 colunas no desktop (máx. 1200px) e coluna única no celular. Uma **grade milimetrada muito sutil** (linhas a 4–6% de opacidade, passo de 8px) aparece só atrás da planta do hero e do diagrama do método, nunca atrás de texto corrido.
- Uma **linha vertical fina em `--prumo`** (o prumo) atravessa a página na margem esquerda do conteúdo. Nos marcos de cada seção ela ganha um pequeno peso em losango. É o fio condutor e o significado do nome, sem precisar de explicação.
- Bastante espaço vazio. Seções separadas por espaço, não por caixas. **Nada de grade de cards com ícone.**

### Imagem
- **Tudo é desenho de arquiteta em SVG inline:** paredes em traço grosso (3px) com hachura, móveis em traço fino (1.25px), portas com arco de abertura, janelas com traço duplo, cotas com setas de arquitetura (barras a 45°, não pontas de seta).
- **Apartamento ilustrativo:** uma planta de ~38 m² (sala/cozinha integradas, um quarto, banheiro, varanda estreita). Desenhar a planta **em formato retrato** para caber bem a 360px. No desktop ela fica à direita do texto, com rotação 0. Não reorientar entre breakpoints, para não redesenhar.
- Sob a planta, **sempre** a legenda: `EXEMPLO ILUSTRATIVO — NÃO É UM PROJETO ENTREGUE`.
- Sem fotos, sem pessoas desenhadas, sem ilustração "fofa". O desenho técnico é a única linguagem de imagem.

### Movimento
- Temperamento: preciso e mecânico, como uma prancha sendo corrigida. Nada de quique.
- **Troca de turno:** os elementos móveis da marcenaria deslizam ou giram em 600ms, `cubic-bezier(.65,0,.35,1)`. As cores da página fazem crossfade em 400ms. A mancha de luz muda de lugar (janela para luminária).
- Entrada da planta no carregamento: traços desenhados via `stroke-dashoffset` em no máximo 1.2s, **só uma vez**.
- Rolagem: o losango do prumo "desce" até o marco da seção visível (IntersectionObserver, sem scroll-jacking).
- `prefers-reduced-motion: reduce`: a troca de turno é instantânea, sem desenho de traço e sem deslocamento do losango.

---

## 4. Narrativa da página (seção a seção)

### 0. Cabeçalho
Wordmark "Prumo" em texto (sans 800) com um pequeno peso de prumo em SVG ao lado. À direita, o link "Agendar visita" (âncora para `#agendar`). Sem menu hambúrguer: a página é curta.

### 1. Hero: "Dois turnos"
- H1 e subtítulo (acima).
- Controle segmentado **`8h · TRABALHO` / `20h · CASA`**, como `<div role="group">` com dois `<button aria-pressed>`. Texto visível, não só ícone.
- Planta SVG com as transformações:
  1. Bancada junto à janela = mesa de trabalho com monitor (8h), que gira e vira mesa de jantar com 2 lugares (20h).
  2. Painel de correr em marcenaria: aberto, mostrando estante e escritório (8h). Fechado, escondendo o trabalho (20h).
  3. Luz: mancha na janela (8h) ou sob a luminária pendente (20h).
- Uma frase de cota muda junto: `08:00 — A MESA É ESCRITÓRIO` / `20:00 — O ESCRITÓRIO SOME ATRÁS DO PAINEL`.
- CTA primário **"Agendar visita técnica"** e, logo abaixo, em mono: `VISITA R$ 450 · DESCONTADA DO PROJETO SE VOCÊ CONTRATAR`.

### 2. "O que a marcenaria faz em 60 m²"
Três anotações ligadas por linhas de chamada a pontos de uma **segunda planta, maior e estática**. Não usar cards. Texto:
- **Um móvel, duas funções.** "A bancada de trabalho vira mesa de jantar."
- **Esconder o trabalho.** "Um painel de correr fecha o escritório no fim do dia."
- **Usar a altura.** "Armários até o teto liberam o chão."

Intro: "Exemplos do que um projeto pode resolver. Cada apartamento pede a sua solução, e por isso a visita vem primeiro." São possibilidades, não promessas. Não afirmar ganho de área nem percentuais.

### 3. Método: "Cinco semanas da visita ao projeto"
Uma **linha de cota horizontal** (vertical no celular) com o rótulo `5 SEMANAS` e cinco marcos:
1. **Visita técnica.** Vamos até o apartamento.
2. **Levantamento das medidas.**
3. **Duas propostas de layout.** Aqui entram **duas miniplantas lado a lado, A e B**, do mesmo apartamento resolvido de formas diferentes, com a cota `VOCÊ ESCOLHE`. É o segundo eco da ideia.
4. **Projeto executivo, com a marcenaria detalhada.** (A cota de 5 semanas termina aqui.)
5. **Acompanhamento quinzenal da obra.** Fica **fora** da cota, com traço tracejado e a nota: `A OBRA NÃO ENTRA NO PRAZO DE 5 SEMANAS`.

O tracejado mostra honestamente o que está e o que não está no prazo.

### 4. Preço: "Quanto custa, antes de qualquer conversa"
Influência secundária: transparência.
- Calculadora: campo numérico e slider de **20 a 60 m²** (passo 1, valor inicial 40). Saída em mono grande: **`PROJETO A PARTIR DE R$ 7.200`** (m² × 180, formatado em `pt-BR`). Sempre com "a partir de".
- Linha fixa: `VISITA TÉCNICA R$ 450 · DESCONTADA DO PROJETO SE ELE FOR CONTRATADO`.
- Nota: "Valor do projeto de interiores. A obra e a marcenaria não estão incluídas." *(Inferido do brief, que separa projeto de obra. **Confirmar a redação com o estúdio.**)*
- A saída usa `aria-live="polite"`.
- Abaixo de 20 m² o campo aceita o valor e calcula. Acima de 60 m², o campo mostra: "A Prumo atende apartamentos de até 60 m²."

### 5. Quem faz
Texto curto, sem retratos: "A Prumo é um estúdio de duas arquitetas sócias, em Recife. Fazemos uma coisa só: reforma de apartamentos pequenos para quem mora e trabalha em casa."
**[CONFIRMAR: nomes das sócias e registro no CAU. Não publicar sem os dados reais. Se não houver, manter só o texto acima.]**

### 6. Onde
Lista em mono: `RECIFE · OLINDA · JABOATÃO DOS GUARARAPES`. Opcionalmente, um diagrama esquemático de três manchas ligadas por uma linha de costa, sem pretensão de mapa. Se ficar fraco, cortar.

### 7. Agendar (`#agendar`): a jornada que funciona
Título: **"Agende a visita técnica."** Subtítulo: "Responda quatro perguntas. A gente continua pelo WhatsApp."

Campos (todos obrigatórios, com `<label>` visível):
1. **Nome**: `autocomplete="name"`.
2. **Bairro**: texto. Ajuda: "Atendemos Recife, Olinda e Jaboatão dos Guararapes."
3. **Metragem aproximada (m²)**: `inputmode="numeric"`, preenchida com o valor da calculadora se a pessoa a usou. Se for > 60, aviso suave abaixo: "Atendemos até 60 m². Se o seu for um pouco maior, envie mesmo assim e conversamos." *(Confirmar essa política com o estúdio.)*
4. **WhatsApp**: `type="tel"`, `autocomplete="tel"`, máscara leve `(81) 9XXXX-XXXX`. Validar 10–11 dígitos.

Botão: **"Agendar visita técnica"**.

**Destino (precisa de confirmação):** ao enviar, o JS valida e abre `https://wa.me/55<NUMERO_DO_ESTUDIO>?text=<mensagem>`, com a mensagem pré-preenchida:
```
Olá, Prumo! Quero agendar uma visita técnica.
Nome: {nome}
Bairro: {bairro}
Metragem aproximada: {m2} m²
Meu WhatsApp: {whatsapp}
```
- O número fica numa constante única no topo do script: `const PRUMO_WHATSAPP = "";` **[CONFIRMAR: número do estúdio.]**
- Se a constante estiver vazia, o envio mostra o resumo do pedido com um botão "Copiar pedido" e um aviso visível de que o canal ainda não foi configurado. **A página não pode ir ao ar nesse estado.**
- Depois de abrir o WhatsApp, mostrar no lugar do formulário: "Pronto. Sua mensagem foi aberta no WhatsApp. É só enviar." e um link "Abrir de novo".
- Erros inline e associados por `aria-describedby`. Foco no primeiro campo com erro.

### 8. Perguntas rápidas (`<details>` nativo, só fatos do brief)
- *Vocês fazem apartamentos maiores?* Não. A Prumo atende só apartamentos de até 60 m².
- *A obra está incluída no prazo?* Não. As 5 semanas vão da visita ao projeto executivo. Durante a obra, acompanhamos quinzenalmente.
- *Quanto custa a visita?* R$ 450, descontados do projeto se você contratar.
- *Vou poder escolher o layout?* Sim. Você recebe duas propostas de layout e escolhe uma.

### 9. Rodapé
Prumo · Arquitetura de interiores · Recife (PE). Link "Agendar visita técnica". **[CONFIRMAR: CNPJ, Instagram, e-mail, se houver. Não inventar.]**

### Celular (a maioria chega pelo WhatsApp)
- Desenhar primeiro para 360px. A planta do hero ocupa a largura toda, logo abaixo do H1. O controle de turno fica acima da planta, alcançável pelo polegar.
- **Barra fixa inferior** com "Agendar visita técnica" (some quando `#agendar` estiver visível). Alvos de toque ≥ 44px.
- `<title>`: "Prumo — Reforma de apartamentos pequenos em Recife". Meta description com a frase do subtítulo.

---

## 5. Restrições que valem para tudo
- **Fatos:** nenhum depoimento, número, prêmio, publicação, parceria ou foto. Todas as plantas têm a legenda "exemplo ilustrativo". Preço sempre com "a partir de".
- **Acessibilidade:** SVGs decorativos com `aria-hidden`. A planta do hero tem `role="img"` e `aria-label`, que muda com o turno. Foco visível com contorno de 2px em `--prumo` e offset. A ordem de leitura segue a ordem visual. Contrastes AA medidos nos dois turnos.
- **Técnica:** um único `index.html`, CSS e JS embutidos, zero requisições externas. A página tem de funcionar sem JS: o formulário mostra o texto alternativo "Envie seu nome, bairro, metragem e WhatsApp para [número a confirmar]", e o turno fica parado no dia.

---

## 6. Risco e teste mais barato
- **Risco:** a página inteira depende da qualidade da planta. Uma planta mal desenhada parece amadora e destrói a confiança de que o estúdio precisa. Há também o risco de o controle de turno virar brinquedo sem que a pessoa entenda o serviço.
- **Teste:** construir só o hero (H1, controle e planta) a 360px e mandar pelo WhatsApp para 5 pessoas do perfil. Pergunta após 5 segundos: "O que essa empresa faz e para quem?" Passa se pelo menos 4 citarem "reforma" ou "apartamento pequeno" e "trabalhar em casa". Se falhar, reforçar o subtítulo e o texto da cota antes de mexer no visual. As sócias devem revisar o desenho da planta antes de qualquer outra seção.

---

## 7. Rotas avaliadas e motivo da escolha

| Rota | Ideia | Por que não é a escolhida |
|---|---|---|
| **A. Dois turnos** ✅ | O mesmo metro quadrado serve ao trabalho e à casa, e a página mostra isso numa planta que muda de turno. | É a escolhida. |
| **B. Prumo / a parede** | "Em 60 m², o espaço que falta está na altura." A página é um corte vertical com marcenaria até o teto, e o peso do prumo desce com a rolagem. | É forte no nome e é bonita, mas fala de marcenaria, que qualquer marceneiro pode dizer. Não fala de morar e trabalhar, que só a Prumo diz. Ficou como detalhe: a linha de prumo. |
| **C. Caderno de obra** | Sem portfólio, a prova é o método e o preço. A página é uma ficha técnica: 5 semanas, 2 propostas, R$ 180/m². | Responde bem à falta de prova social, mas sozinha fica fria e fácil de copiar. Entrou como influência secundária, na calculadora e na cota do método. |

**Por que A:** é a única rota em que a ideia **decide a página depois da primeira tela**: as duas propostas de layout, o painel que esconde o trabalho e a troca de paleta. Ela também escreve a própria headline, e um concorrente generalista não poderia dizê-la sem mentir. Por fim, transforma a proibição de usar fotos na linguagem natural de uma arquiteta.

---

```json
{"agent": "creative-director", "status": "DONE",
 "scope": {"revision": "working tree (não verificada)", "paths": ["BRIEF.md"], "commands_run": ["Read BRIEF.md", "Skill product-art-direction"]},
 "result": [
  {"insight": "O cliente precisa que o mesmo metro quadrado sirva para trabalhar e para morar; a Prumo só faz isso, até 60 m².", "tension": "Casa x trabalho no mesmo espaço; precisar gerar confiança sem fotos, depoimentos nem números; só SVG/CSS — que é a linguagem nativa da arquiteta."},
  {"route": "A. Dois turnos", "idea": "O mesmo apartamento pequeno muda de turno diante da pessoa: escritório às 8h, casa às 20h.", "source": "Público (mora e trabalha), limite de 60 m², marcenaria sob medida, duas propostas de layout.", "headline": "Um apartamento pequeno pode ter dois turnos.", "art_direction": "Desenho técnico SVG; sans do sistema forte + mono para cotas; paleta que alterna dia (papel #FAFAF7/tinta #14213D) e noite (#16203F/#E9ECF5) com acento prumo #C23A1C; linha de prumo vertical como fio condutor; movimento mecânico e preciso, reduzido sob prefers-reduced-motion.", "narrative": "Hero com controle 8h/20h → o que a marcenaria faz → método como cota de 5 semanas (obra tracejada fora) com plantas A/B → calculadora a partir de R$180/m² + visita R$450 → quem faz → onde → formulário de 4 campos que abre WhatsApp pré-preenchido → FAQ factual.", "signature": "Controle de turno que reconfigura a planta e a paleta da página inteira.", "risk": "Planta mal desenhada parece amadora; o controle pode virar brinquedo e ofuscar o serviço.", "test": "Hero isolado a 360px enviado por WhatsApp a 5 pessoas do perfil; ≥4 devem dizer reforma de apartamento pequeno para quem trabalha em casa em 5s.", "recommended": true},
  {"route": "B. Prumo / a parede", "idea": "Em 60 m², o espaço que falta está na altura.", "source": "Nome da marca (prumo) e marcenaria sob medida.", "headline": "O espaço que falta está na parede.", "art_direction": "Corte vertical, página como elevação de parede, peso de prumo descendo na rolagem.", "narrative": "Do chão ao teto: cada seção é uma faixa de altura da parede.", "signature": "Prumo que desce com a rolagem.", "risk": "Fala de marcenaria, não do público morar+trabalhar; diferenciação fraca.", "test": "Comparar compreensão do serviço contra A no mesmo teste de 5s.", "recommended": false},
  {"route": "C. Caderno de obra", "idea": "Sem portfólio, a prova é o método e o preço às claras.", "source": "Ausência de prova social; prazos e preços explícitos no brief.", "headline": "Cinco semanas, duas propostas, um preço por metro.", "art_direction": "Ficha técnica tipográfica, mono dominante, tabelas e cotas.", "narrative": "Cronograma, preço, agendamento.", "signature": "Calculadora de preço por m².", "risk": "Fria e fácil de copiar por concorrentes.", "test": "Medir confiança percebida com 5 pessoas contra A.", "recommended": false}
 ],
 "not_covered": ["Contrastes de cor estimados, não medidos (inferred) — construtor deve medir nos dois turnos.", "Prévia de link no WhatsApp (og:image) exigiria PNG, fora da restrição de só SVG/CSS embutido.", "Skills web-reference-researcher e premium-landing-builder não carregadas; não houve pesquisa de referências externas."],
 "escalations": ["Confirmar número de WhatsApp do estúdio (destino do formulário); sem ele a página não pode ser publicada.", "Confirmar nomes das sócias e registro CAU, ou publicar sem eles.", "Confirmar se a marcenaria/obra está fora do valor de R$180/m² e a política para metragens um pouco acima de 60 m².", "Confirmar dados de rodapé (CNPJ, contatos) — não inventar."]}
```
