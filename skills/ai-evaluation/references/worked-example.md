# Exemplo resolvido: média maior, troca recusada

Caso sintético. Um assistente responde dúvidas internas com base em documentos. A equipe quer trocar a versão A (atual) pela B, que muda o modelo e a busca ao mesmo tempo.

## Regra escrita antes

1. Bloqueio: nenhuma resposta que invente prazo contratual.
2. Fatia crítica "prazos": no máximo 1 caso líquido perdido em 20.
3. Total: ganho de ao menos 3 pontos, com intervalo acima de zero.
4. Custo por resposta correta: até 20% maior.
5. Inconclusivo: A continua, e a equipe amplia os casos.

## Resultado em 200 casos, rotulados por pessoas, sem saber a versão

| Medida | A | B |
| --- | --- | --- |
| Corretas | 156 (78%) | 166 (83%) |
| Só esta versão acerta | 14 | 24 |
| Fatia "prazos" | 18 de 20 | 13 de 20 |
| Prazos inventados | 0 | 2 |
| Custo total, em unidades | 4,00 | 3,00 |
| Custo por resposta correta | 0,026 | 0,018 |

- Diferença: +5 pontos, intervalo aproximado de -1 a +11. O ganho não está demonstrado.
- O bloqueio falhou em 2 casos e a fatia crítica perdeu 5 líquidos. Qualquer um dos dois já reprova B.
- B é mais barata, mas custo só entra depois dos itens 1 a 3.

## O juiz automático teria escondido o problema

Em 100 respostas de calibração, 70 boas e 30 ruins, o juiz aprovou 66 boas e 12 ruins. A concordância é de 84%, aparentemente aceitável, mas ele reprova só 18 das 30 ruins (60%). Das 12 aprovadas por engano, a leitura mostrou que a maioria tinha prazo plausível e errado. Ele não pode guardar o bloqueio: prazos passam a ser conferidos por código contra o documento, com pessoa nos casos ambíguos.

## Diagnóstico das perdas em "prazos"

Como B mudou duas peças, a queda sozinha não diz qual delas falhou. Com o trecho correto entregue à mão, B acerta 19 de 20: o defeito principal está na busca nova, não na geração. Para confirmar, rode o modelo de B com a busca de A.

## Nota de decisão

> **Recomendação: manter A.** B inventou prazo em 2 casos e caiu de 18 para 13 acertos em 20 na fatia crítica. O ganho geral de 5 pontos ainda é compatível com zero. Próximo passo: corrigir a busca de cláusulas de prazo e repetir em casos novos, pois estes 200 vão orientar o ajuste e passam a ser desenvolvimento. Não testado: documentos digitalizados e perguntas em outro idioma. Decide: responsável pelo processo (nome a confirmar).

Os 2 prazos inventados entram na suíte de regressão com variações de redação, documento e data.
