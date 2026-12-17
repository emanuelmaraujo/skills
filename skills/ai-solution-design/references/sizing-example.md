# Conta resolvida: assistida ou autônoma

Exemplo sintético. Valores em unidades monetárias (u.m.); nenhum é referência de mercado. Troque todos pelos seus e marque cada um como medido, estimado ou a verificar.

## Situação

Uma equipe atende 10.000 pedidos por mês, e o patrocinador pede "um agente que responda tudo". A leitura de uma amostra mostra três tipos de caso:

| Tipo | Casos/mês | Solução por etapa |
| --- | --- | --- |
| Situação do pedido | 3.500 | Consulta ao sistema, sem modelo |
| Dúvida sobre regras escritas | 4.500 | Candidata a modelo com recuperação |
| Exceção ou devolução de valor | 2.000 | Pessoa; o sistema só reúne os dados |

A conta abaixo vale só para as 4.500 dúvidas. Minuto de trabalho: 1 u.m. Resposta errada que ninguém percebe: 40 u.m. em média, sem casos graves, que ficam fora desta faixa.

## Custo por caso

| Opção | Execução | Trabalho humano | Erro silencioso | Total |
| --- | --- | --- | --- | --- |
| Hoje | 0 | 6 min = 6,00 | 4% × 40 = 1,60 | 7,60 |
| Assistida: modelo redige, pessoa confere | 0,05 | 2 min = 2,00 | 3% × 40 = 1,20 | 3,25 |
| Autônoma em 70%, passa 30% | 0,05 | 30% × 7 min = 2,10 | 70% × 5% × 40 + 30% × 4% × 40 = 1,88 | 4,03 |

O caso passado leva 7 minutos, e não 6, porque a pessoa precisa ler o que já foi dito.

**Equilíbrio:** a autônoma só empata com a assistida se o erro silencioso dela cair de 5% para cerca de 2,2%:
0,70 × (0,05 + 40e) + 0,30 × (0,05 + 7 + 1,60) = 3,25 → e ≈ 0,022.

**Prova necessária:** zero erro em 100 casos limita o erro a cerca de 3%, acima de 2,2%. Seriam precisos perto de 140 casos sem nenhum erro (3 ÷ 0,022), sorteados desse tipo; com algum erro observado, mais.

**Retorno da assistida:** (7,60 − 3,25) × 4.500 = 19.575 por mês. Menos 3.000 de conteúdo, avaliação e operação, restam 16.575. Com 60.000 de construção, o retorno vem em 3,6 meses. Refaça com 4 minutos de conferência: o total sobe para 5,25 e o prazo, para 7,9 meses. Esse retorno supõe que as horas liberadas reduzam gasto ou atendam demanda parada; sem isso, é capacidade, não economia. O tempo de conferência pesa mais que o preço do modelo; meça-o primeiro.

## Capacidade e falha

- Conferência: 4.500 × 2 ÷ 60 = 150 horas por mês.
- Um dia sem o serviço (22 dias úteis): cerca de 205 casos × 6 min = 20,5 horas, contra 6,8 reservadas. O plano de volta ao manual precisa dizer de onde vêm as outras 13,7 ou quais casos esperam.
- Pico de 60 casos por hora (a média é de cerca de 205 por dia) × 6.000 tokens por caso = 6.000 tokens por minuto, antes de repetições. Compare com o limite contratado.

## Por que o agente sai caro

Uma chamada com 3.000 tokens de entrada custa 3.000. Um agente de 8 passos que acrescenta 1.500 tokens por passo e reenvia tudo lê 8 × 3.000 + 1.500 × (0 + 1 + … + 7) = 66.000 tokens: 22 vezes mais. Reaproveitamento de contexto pode reduzir o preço, não a quantidade lida; confirme a regra do provedor.

## Decisão

- **Recomendação:** consulta direta para situação do pedido, modelo assistido para dúvidas e nenhuma automação de devolução de valor. Agente recusado: os caminhos são conhecidos.
- **Avançar para autônoma, por assunto:** erro silencioso abaixo de 2% com amostra que sustente o número, nenhum erro grave e fila de passagem dentro do prazo.
- **Encerrar:** se, ao fim do período combinado, a conferência passar de 5 minutos por caso (total de 6,25; o retorno passa de 19 meses) ou a resposta não existir nos documentos em parte relevante da amostra.
- **Reabrir:** troca de modelo, mudança das regras escritas, volume 50% maior ou novo público.
