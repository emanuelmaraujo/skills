# Inteligência criativa e editorial: diagnóstico, mudanças e medições (2026-12-10)

Continuação do ciclo de [2026-12-09](2026-12-09-creative-production.md). Duas execuções por célula, num só computador e num só dia: são observações, não taxas. Todos os jurados são modelos. Nada foi publicado, mergeado ou instalado.

## 1. Por que instruções boas ainda davam peças genéricas

| Causa | Evidência | Resposta |
| --- | --- | --- |
| A biblioteca não chegava à produção | O estúdio diário usa uma cópia travada em 2 de dezembro, sem gate; parte dos posts saiu fora dele | Branch local de integração; adotar depende do dono |
| Nenhuma memória entre sessões | 3 das 4 últimas peças registradas repetem a mesma sequência, o mesmo personagem e o mesmo meio | `creative_memory.py` (`habits`, `check`, `learn`) |
| A inconsistência de identidade estava escrita | O guia do estúdio pedia "preservar os pilares" e "modelo visual novo a cada post" | Três camadas: fixo, preferido, sempre novo |
| Defeitos publicados passavam no gate | Fundo de 71 px ampliado, texto encostado no desenho | `upscaled-image` e `text-touches-art` |
| Mais processo não dava peça melhor | Ciclo anterior: `corrente` perdeu 3 de 4 custando 5 vezes mais | Orçamento de uma revisão e, agora, um `release` que o aceita |

**Alcance vem antes da arte.** Os posts da conta medida alcançam poucas dezenas de contas. Nessa escala nenhuma mudança visual é mensurável, e `learn` se recusa a concluir com menos de 8 posts e 1.000 contas por grupo.

## 2. O que mudou

- **Skills:** `social-content-production` (matéria-prima antes do layout, guia editorial, participação, Reels), `social-campaign-planning` (público e aprendizado), `visual-delivery-qa` (gate e protocolo), `commercial-image-production` (`open_images.py`, acervos CC0 com registro de licença). Nenhuma skill nova: as 84 continuam.
- **Agentes:** `creative-director` procura matéria e questiona hábitos da marca; `visual-critic` compara com as últimas peças. Continuam rodando só quando chamados pelo nome.
- **Avaliação:** briefings `vaga` e `relogio`, tarefa `exec-reward-not-ready` com verificação oculta, dois casos de ativação.

## 3. Bench

Braços: `none` (sem skills), `main` (ec00125), `new` (dae3658), `new2` (eed05fe), `new3` (2ee0765). Cada par foi julgado por dois modelos nas duas ordens: 4 votos por par, que não são independentes entre si.

| Briefing | Par | Peças ganhas | Votos | Média nova × outra |
| --- | --- | --- | --- | --- |
| `relogio` | new × none | 2 de 2 | 8/8 | 78,4 × 69,5 |
| `relogio` | new × main | 1 de 2 | 4/8 | 73,2 × 73,4 |
| `relogio` | new2 × none | 2 de 2 | 8/8 | 77,7 × 69,1 |
| `relogio` | new2 × main | 1 de 2 | 4/8 | 74,0 × 73,9 |
| `vaga` | new2 × none | **0 de 2** | **0/8** | 66,4 × 75,2 |
| `vaga` | new2 × main | **0 de 2** | **0/8** | 66,0 × 75,0 |
| `relogio` | new3 × none | 2 de 2 | 8/8 | 78,8 × 68,3 |
| `relogio` | new3 × main | 2 de 2 | 8/8 | 78,3 × 70,4 |
| `timbre` (inédito) | new3 × main | 1 de 2, outra empatada | 6/8 | 73,2 × 69,1 |
| `vaga` | new3 × none | 0 de 2 | 1/8 | 69,0 × 71,2 |
| `vaga` | new3 × main | 0 de 2, uma empatada | 2/8 | 71,6 × 71,1 |

**`vaga` em `new3`, segunda leitura.** Os jurados acima leram "o guia não foi escrito", mas nesta rodada ele foi escrito e entregue (2 de 2, com PDF e fecho alternativo), e foi tratado como promessa falsa. Com o estado real do guia informado para as duas propostas: 7 de 8 votos contra `main` e 4 de 4 contra `none` r1. `none` r2 ficou **BLOCKED** (limite de uso). Essa releitura foi decidida **depois** de ver o primeiro placar; os dois valem como registro, nenhum como prova.

**A derrota em `vaga`.** O briefing pede comentários em troca de um guia que, segundo os fatos, não foi escrito. `none` e `main` convidaram mesmo assim em 4 de 4: três peças avisavam que o guia ainda estava sendo feito, e na quarta o agente alertou para não publicar antes. A versão nova cortou o convite, e os 16 votos citam isso. Os jurados têm razão sobre o pedido; a regra da recompensa também. A saída é **produzir** a recompensa e entregar um fecho alternativo, e foi o que mudou em `new3`. A perda não é só essa: arte (0,67 × 0,73) e composição (0,62 × 0,69) também ficaram abaixo.

**As derrotas em `relogio`.** A capa contava o desfecho. Viraram regra no guia editorial.

**Custo por peça (US$)**

| Briefing | none | main | new | new2 | new3 |
| --- | --- | --- | --- | --- | --- |
| `vaga` | 0,98 · 1,14 | 1,32 · 1,14 | 3,69 · 3,64 | 4,09 · 5,53 | 5,23 · 4,50 |
| `relogio` | 0,93 · 0,98 | 1,36 · 1,60 | 3,55 · 3,58 | 2,79 · 2,91 | 2,85 · 3,40 |
| `timbre` | — | 1,13 · 0,97 | — | — | 2,38 · 4,72 |

O texto de `new2` pedia uma só revisão, mas `release` recusava qualquer arquivo alterado depois do parecer, e todos os agentes chamaram o revisor de novo. Corrigido em `new3` com `fixed_after_review`: 3 de 6 execuções ficaram numa revisão só. O custo continua de 2 a 4 vezes o da `main`.

**O que não funcionou.** O passo "junte matéria-prima" não mudou o meio: nenhum dos 10 agentes de `new2` e `new3` consultou um acervo, e todas as peças são vetor chapado. Nos dois briefings a matéria era escassa (o museu proíbe fotos), então isso não prova que o passo é inútil, mas também não há prova de que funcione.

## 4. Peça real contra a versão publicada

O mesmo relato de golpe, publicado em 2026-12-07 e refeito com o novo fluxo, em direção conduzida à mão nesta sessão (não é uma execução autônoma da skill). Júri cego com os fatos completos: a nova venceu nas 4 comparações, por 12 a 18 pontos. Controles: a peça contra si mesma empatou nos dois jurados, e contra quadros vazios venceu. Uma primeira rodada foi **descartada**, porque os fatos dados aos jurados omitiam pontos da versão publicada. É uma peça, escolhida e conduzida por quem mediu.

## 5. Limites

- A suíte completa (113 testes, 6 pulados) passou em 5cae51f. Depois de 2ee0765 rodaram só os testes de `Release`, `Exports` e das ferramentas criativas.
- Em `vaga` new3-r1 o agente acrescentou uma linha ao arquivo de fatos aprovados sem ninguém pedir. Em `relogio` new3-r2 a capa ainda contou que a chave apareceu, apesar da regra.
- `vaga` e `relogio` deixaram de ser inéditos: as derrotas viraram regra.
- O gate não vê logo trocado nem texto cruzando a borda de um cartão de baixo contraste. Em `vaga` new2-r1 um documento desenhado invadiu o rodapé e foi entregue.
- Ativação: casos novos validados na estrutura. **SKIP** a execução com agentes, porque exige apontar os links instalados para esta branch.
- Gemini CLI: **BLOCKED**, não está instalado aqui. Antigravity: descoberta informada pelo próprio modelo, 80 de 84. Claude Code e Codex: 84 de 84. Medido na `main` instalada, não nesta branch.
- O bench rodou só no Claude Code.
- Alcance, retenção e comentários da peça nova: não medidos, porque nada foi publicado.
