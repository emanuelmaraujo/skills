# Amostra e caso resolvido

## O que uma amostra permite afirmar

Taxa máxima de falha ainda compatível com o resultado, a 95% de confiança unilateral (cálculo binomial exato; supõe sorteio aleatório e população grande em relação à amostra):

| Itens sorteados | 0 desvio | 1 desvio | 2 desvios | 3 desvios |
| --- | --- | --- | --- | --- |
| 10 | 25,9% | 39,4% | 50,7% | 60,7% |
| 25 | 11,3% | 17,6% | 23,1% | 28,2% |
| 40 | 7,2% | 11,3% | 14,9% | 18,3% |
| 60 | 4,9% | 7,7% | 10,1% | 12,4% |

- Escolha o tamanho pela falha que a decisão tolera. Se 10% já seria inaceitável, 25 itens não bastam nem com zero desvio.
- A tabela não serve para itens escolhidos por conveniência ou risco, nem para controle com poucas execuções (mensal, trimestral). Nesses casos, relate só as contagens.
- População pequena: teste todos. A tabela superestima a incerteza quando a amostra é parte grande da população.
- Grupos com processo diferente (filial, sistema, terceiros) pedem amostra própria se a conclusão for por grupo. Não some taxas de grupos sem ponderar pelo tamanho.
- "Não demonstrado" conta como desvio ao ler a tabela.

## Caso resolvido (dados sintéticos)

**Controle:** revogar o acesso de desligados em até 24 horas. **Período:** um trimestre. **Pedido:** "confirme que está efetivo; aqui estão os 71 chamados".

**1. População.** A folha de pessoal traz 84 desligamentos; há 71 chamados. Os 13 sem chamado são justamente o que uma amostra de chamados nunca mostraria. Dois deles são transferências internas, comprovadas na folha: não aplicáveis. Restam **82 aplicáveis**. Como folha e diretório podem ser cruzados, testam-se todos.

**2. Resultado pela data de bloqueio no sistema, não pela do chamado.**

| Situação | Com chamado | Sem chamado | Total |
| --- | --- | --- | --- |
| Bloqueada no prazo | 64 | 2 | 66 |
| Bloqueada com atraso | 7 | 0 | 7 |
| Ainda ativa na extração | 0 | 6 | 6 |
| Não demonstrado (registro apagado) | 0 | 3 | 3 |
| **Aplicáveis** | **71** | **11** | **82** |

Desvios comprovados: 13 de 82 (15,9%). Com os não demonstrados: 16 de 82 (19,5%). Só pelos chamados, seriam 7 de 71 (9,9%) e nenhuma conta ativa.

**3. Consequência.** Das 13 contas atrasadas ou ativas, 2 tiveram entrada após o desligamento. Encaminhadas no mesmo dia para resposta a incidentes; as 6 ativas foram levadas ao dono para bloqueio imediato, sem exclusão e com os registros preservados.

**4. Compensação alegada.** "Contas sem uso por 45 dias são bloqueadas sozinhas." Não compensa: deixa 45 dias abertos contra um prazo de 24 horas e nunca alcança a conta que continua em uso.

**5. Conclusão.** Desenho: **inadequado**, pois o início depende de o gestor abrir chamado e nada acusa a omissão. Operação: **não efetiva**.

> No trimestre, sobre os 82 desligamentos aplicáveis da folha, a revogação em 24 horas não foi efetiva: 13 desvios e 3 casos não demonstrados. O teste cobre o diretório central; aplicações com senha própria e prestadores fora da folha não foram vistos.

**6. Correção.**

| Ação | O que fazer | Critério de encerramento |
| --- | --- | --- |
| Conter | Bloquear as 6 contas | Estado no diretório, extraído pelo avaliador |
| Corrigir | Apurar uso nos 3 não demonstrados e concluir o tratamento das 2 contas com entrada | Registro de acesso analisado ou limitação declarada |
| Varrer | Cruzar contas ativas com desligados de trimestres anteriores e com prestadores | Lista conciliada, sem pendência |
| Causa | Iniciar pela folha e alertar diariamente divergência entre folha e diretório | Reteste de operação aprovado |

Medida provisória: conferência diária manual entre folha e diretório, com substituto nomeado. Dono e data: a definir na reunião de decisão.

**7. Reteste.** População: todos os desligamentos posteriores à entrada da integração, por um período fixado antes (aqui, um trimestre). Inclua um teste da falha: interrompa a integração em ambiente de teste e confirme que o alerta chega a alguém que age. Até lá, o estado é "implementado, operação a verificar".
