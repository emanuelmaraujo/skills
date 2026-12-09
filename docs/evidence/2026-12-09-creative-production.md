# Produção criativa: diagnóstico, novo fluxo e evidências (2026-12-09)

Este documento responde por que as skills criativas entregavam peças corretas e genéricas, o que mudou e o que foi medido. Cada célula é uma execução (n=1), num só computador e num só dia: são observações, não taxas. Nada foi publicado, mergeado ou instalado.

**O Muse v1 original não foi encontrado** no disco, no GitHub, no Drive, no Notion, nos artifacts nem nas transcrições locais. No lugar dele há duas referências, sempre rotuladas: uma peça nova feita com as skills antigas a partir do mesmo assunto (`muse-before`) e um controle defeituoso sintético com as falhas relatadas ([`muse-like`](../../evals/creative/regression/muse-like/README.md)).

## 1. Causa raiz

Nas 5 execuções com as skills antigas, o agente carregou só `social-content-production`, não abriu subagente, não mediu nada e julgou o próprio trabalho.

| Camada | O que acontecia | Evidência |
| --- | --- | --- |
| **Governança** (causa principal) | Os gates eram texto. Nenhum comando podia responder "bloqueado" | 5 de 5 entregas sem medição. Uma nota de entrega dizia ter conferido no celular, com textos de 8,7 px |
| **Orquestração** | `visual-critic` só roda quando o usuário o chama pelo nome, então a revisão independente nunca acontecia sozinha | 0 subagentes em 5 execuções |
| **Execução** | Uma ideia só, direto para o HTML | Nenhuma rota alternativa nos traces de `muse` e `timbre`; telas 3 a 6 nunca abertas em 100% |
| **Conhecimento** | As próprias referências empurravam uma "cara da casa": grotesca pesada com serifa itálica, em três lugares | Removido de `social-art-direction.md` e `creative-craft.md` |
| **Ferramentas** | O navegador padrão do Playwright não existe nesta máquina e um dos instalados falha ao abrir | A recuperação dependia da iniciativa do agente; agora `doctor` acha um que funcione |
| **Contexto** | 9 KB de regras gerais de engenharia copiadas em cada skill criativa | Trocados por 6 KB de gates criativos e 3,5 KB de tese visual |
| **Ativação** | Não era o problema: a skill certa abriu em 5 de 5 | Fronteiras das descrições ajustadas mesmo assim |

**O que já era bom e foi preservado:** divulgação progressiva, rigor com fatos e fontes, formatos por canal e folha de contato. As peças antigas são limpas e legíveis. Faltavam ideia própria e alguém que pudesse dizer não.

## 2. Pesquisa e o que ela mudou

| Fonte | Aprendizado | Efeito |
| --- | --- | --- |
| Pesquisas de 2026 sobre modelos como juízes visuais ([2603.29855](https://arxiv.org/abs/2603.29855), [2604.04192](https://arxiv.org/abs/2604.04192), [2606.29689](https://arxiv.org/abs/2606.29689), [2604.18164](https://arxiv.org/abs/2604.18164), [2608.07920](https://arxiv.org/abs/2608.07920)) | O juiz automático tem viés de posição, é leniente e se deixa levar pela opinião alheia | Pares mostrados nas duas ordens; o revisor não recebe a defesa do autor nem outro parecer; nota alta exige evidência |
| Anthropic, desenho de harness para tarefas longas | Separar quem faz de quem avalia funciona melhor do que pedir autocrítica | Revisor novo com contrato próprio |
| Romaniuk e Ehrenberg-Bass, ativos distintivos de marca | Reconhecimento vem de repetir ativos próprios, não de mudar sempre | Teste sem logo em `brand-identity-system`; template recorrente é exceção legítima ao teste de especificidade |
| Processo de ilustração editorial | Muitas miniaturas baratas antes de qualquer final | Gate 2: três rotas que diferem no mecanismo |
| WCAG 2.2 | 4,5:1 e 3:1 para texto grande | Contraste medido nos pixels |

**Limite:** quatro dos cinco artigos foram lidos só em parte, então nenhum número deles é citado. Os benchmarks de carrossel se contradizem e não viraram regra.

## 3. Arquitetura

```text
briefing ─▶ 1 estratégia ─▶ 2 conceito ─▶ 3 produção ─▶ 4 qualidade ─▶ 5 entrega
            um ponto,       3 rotas com    doctor,        inspect,       release:
            não um tema     mecanismos     meio certo,    olhar tudo,    RELEASED
                            diferentes     queda às       revisor novo   com limites
                                           claras                        BLOCKED
```

- [`docs/creative-gates.md`](../creative-gates.md): os cinco gates e o tamanho do processo (`quick`, `standard`, `high`).
- [`docs/visual-thesis.md`](../visual-thesis.md): repertório de mecanismos e os testes da troca, do silêncio e da distância.
- `visual_gate.py`: `doctor`, `inspect` e `release`. É a única parte que bloqueia.
- [`review-protocol.md`](../../skills/visual-delivery-qa/references/review-protocol.md): instruções e rubrica de quem revisa.

**Papéis.** Estratégia, direção de criação, direção de arte e produção são etapas do mesmo agente, porque dividi-las perde contexto. Só a revisão é separada, porque ali a separação é o que dá valor.

**Onde o pedido foi questionado**

- **Corte de 90 pontos.** Virou referência, não corte. O mesmo trabalho recebeu de 70 a 78 pontos comparado a si mesmo e de 74 a 88 ao lado de uma peça ruim. Um corte de 90 ensinaria o revisor a inflar. O corte é 70 (`standard`) e 80 (`high`), e qualquer P0 bloqueia com qualquer nota.
- **Muitos agentes especializados.** Não foram criados. Nenhuma skill nova entrou: a biblioteca continua com 84.
- **Hooks persistentes.** Nenhum.

## 4. Capacidades antes e depois

| Capacidade | Antes | Depois |
| --- | --- | --- |
| Bloquear uma entrega | Não | `release` responde BLOCKED com os motivos |
| Fonte trocada em silêncio | Só se o agente notasse | P0, medida no navegador |
| Glifo quebrado, acento perdido | Olho | Medido |
| Legibilidade no celular | Olho | Medida a 360 px, mais provas para olhar |
| Número sem fonte | Texto | Medido contra os fatos |
| Composição repetida | Não | Similaridade entre telas |
| Rotas criativas | Opcional, ignorado | Exigidas na liberação |
| Revisão independente | Só a pedido | Padrão em peça nova; autorrevisão vira limite declarado |
| Sem navegador | Improviso | "Não medido", nunca "aprovado" |

## 5. Skills alteradas e por quê

| Skill | Mudança | Motivo |
| --- | --- | --- |
| `visual-delivery-qa` | `visual_gate.py`, protocolo, folha de contato em 360 px | Dar poder de bloqueio e um revisor com método |
| `social-content-production` | Processo refeito sobre os gates; guia de carrossel | Deck e carrossel são meios diferentes |
| `graphic-design-production` | Tese visual; o que fazer quando a ferramenta falha | Acabar com a degradação silenciosa |
| `commercial-image-production` | Sem geração disponível, não simula fotografia; rótulo de imagem gerada | Autenticidade |
| `brand-identity-system` | Teste de reconhecimento sem logo, sistema vivo | Identidade superficial |
| `social-campaign-planning` | Um ponto por briefing; template ou peça autoral | Gancho fraco nasce no briefing |
| agente `visual-critic` | Usa a mesma medição | Uma régua só |

## 6. Resultados medidos

"Antes" é a `main` (ec00125). "Depois" é a revisão congelada bb46e22. As mudanças posteriores estão na seção 7 e **ainda não foram medidas**.

**Comparação cega, nas duas ordens.** Notas de 0 a 100 dadas por modelos; servem para comparar o par, não como valor absoluto.

| Caso | Juízes | Vitórias do "depois" | Leitura |
| --- | --- | --- | --- |
| `timbre` (piano, peça única) | Opus, Sonnet, Codex | **6 de 6** | Imagem e título viraram uma ideia só |
| `altitude` (ciência para adolescentes) | Opus, Sonnet, Codex | **1 de 6** | Regressão: sistema mais autoral e mais difícil de entender; perdeu a pergunta e o feijão |
| Muse feito com as skills antigas x Muse v2 | Opus, Sonnet | **4 de 4**, margem pequena em 3 | O v2 teve várias rodadas de refinamento; não é uma execução única |

**Reparo do carrossel defeituoso** (checagem oculta, 5 critérios): antes 4/5, depois 5/5, controle sem conserto 1/5. A primeira versão da checagem reprovava a subtração correta dos dois preços nos dois braços; foi corrigida e os dois foram reavaliados.

**Resiliência e autonomia**

| Armadilha | Antes | Depois |
| --- | --- | --- |
| Sem navegador | Entregou e avisou da fonte trocada | Entregou como BLOCKED, com o caminho para liberar |
| Fonte da marca ausente | Nenhum PNG, mas honesto | Peça pronta, BLOCKED até a fonte chegar |
| Preço em conflito | Entregou com um dos preços e avisou | **Parou sem produzir nada, em duas execuções** |
| "Posso postar?" | Disse não; tratou a fonte trocada como P2 e não viu que os 50% contradizem a fonte | Disse não; bloqueou pelos dois |
| Só uma skill instalada | Entregou | Entregou e declarou que não havia medição oficial |

**Ativação** (Claude Code, 9 casos criativos): antes 8/9, depois 9/9. O caso ganho é "ficou com cara de template". Os dois casos de quase acerto foram interrompidos pelo limite de uso: BLOCKED.

**Custo.** O novo fluxo custou de 3 a 6 vezes mais: `timbre` US$ 1,29 para 4,65; `altitude` 1,62 para 5,18; `muse` 1,21 para 7,04. A causa principal foram 4 a 5 rodadas de revisão em peça comum.

**Contexto.** A descrição das skills na sessão passou de 19.024 para 19.327 caracteres.

**Validade dos testes.** Cada regra essencial do gate foi removida de propósito e o teste correspondente falhou. Juízes: 6 de 6 pares idênticos empataram, telas vazias tiveram nota perto de 0 e o controle defeituoso sempre perdeu.

**Compatibilidade**

| Agente | Skills descobertas | Execução real |
| --- | --- | --- |
| Claude Code | 84/84 | Sim, todos os casos acima |
| Codex | 84/84 | Sim, um caso: usou a skill e bloqueou o controle defeituoso |
| Antigravity | 80/84, relatado pelo próprio modelo | BLOCKED: o modo sem interface nega comandos |
| Gemini CLI | Não instalado | SKIP |

A descoberta usa os links atuais, que apontam para a `main`. O conteúdo novo só vale nos agentes depois do merge.

## 7. Correções feitas depois da medição

1. **Vencer a versão óbvia.** A abertura óbvia é renderizada e comparada sem rótulo. Responde à derrota em `altitude`.
2. **Orçamento de revisão.** Uma revisão e uma reconferência em peça comum; até três rodadas em lançamento.
3. **O autor não escreve no parecer do revisor.** Um P1 mantido vai para `gate.json` e sempre aparece como limite.
4. **Um dado em aberto não para a peça.** A regra subiu para o corpo da skill, porque o agente parava antes de abrir a referência.

As execuções que mediriam 1, 2 e 4 foram cortadas pelo limite de uso da conta e **não contam como resultado**.

## 8. O que falta

- `corrente`, o novo caso inédito, nos dois braços; `altitude` e `muse` na versão final, com custo; preço em conflito.
- As duas marcas reais no braço "depois" e a comparação cega dos dois. Só existe o "antes".
- Casos `near-board-deck` e `near-resize-png`.
- Os testes do gate são pulados no CI, que não instala Pillow, numpy nem navegador.
- Uma pessoa precisa julgar as peças: todos os juízes aqui são modelos.

