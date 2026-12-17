# Exemplo resolvido

Caso sintético. Valores, prazos e papéis são inventados para mostrar o raciocínio; não são referência de mercado.

## Entrada, como chegou

> "O suporte do sistema de pedidos entra direto no servidor, acho que sem segundo fator. Backup tem, roda todo dia. Se parar a expedição é uns 40 mil por dia. Estamos comprando a proteção nova, então pode pôr risco baixo. A gerente de TI assina."

Distribuidora sem matriz nem política. A diretora-geral disse: "nenhum evento acima de R$ 300 mil sem passar por mim".

| Item | Classificação | Efeito na análise |
| --- | --- | --- |
| Acesso externo sem segundo fator | Relato; confirmado depois na configuração | Condição do cenário |
| Backup diário | Fato sobre a cópia; a última restauração testada falhou há 8 meses | Crédito zero até novo teste |
| R$ 40 mil por dia | Estimativa; a área financeira confirmou que é margem | Base do impacto |
| Proteção em compra | Controle planejado | Só no alvo |
| Gerente de TI assina | Sem alçada para essa perda | Vai à diretora-geral |

## Cenário e risco atual

**R-01.** Nos próximos 12 meses, um criminoso pode usar a credencial do suporte externo, sem segundo fator, para cifrar o sistema de pedidos e parar a expedição por dias. Dona: diretora de operações. O vazamento de dados de clientes pela mesma entrada é o **R-02**: backup não o reduz, e as obrigações são outras.

- **Parada:** 5 a 15 dias, provável 10. **Recuperação:** R$ 80 mil a 200 mil, provável 120 mil.
- **Perda por evento:** mínima 5 × 40 + 80 = **R$ 280 mil**; provável 10 × 40 + 120 = **R$ 520 mil**; máxima 15 × 40 + 200 = **R$ 800 mil**.
- **Probabilidade:** 10% a 30%, provável 20%. Confiança baixa: faixa estimada em separado por três pessoas da equipe, sem registro de tentativas.
- **Perda esperada:** 20% × 520 = **R$ 104 mil por ano**, só para comparar opções. Usa o valor provável como aproximação da média e supõe no máximo um evento no ano (20% de chance equivale a cerca de 0,22 por ano).
- **Nível (escala provisória):** com "Moderado" de R$ 50 mil a 300 mil e "Grave" acima de R$ 300 mil até 1 milhão, o caso provável é Grave. Probabilidade Baixa ou Média leva a **Alto** nos dois casos; refinar os 20% não muda o nível.

## Opções

| Opção | Prazo | Custo no 1º ano / depois | O que muda | Perda esperada | Evento ruim |
| --- | --- | --- | --- | --- | --- |
| Nada | — | 0 | — | 104 mil | 800 mil |
| A. Segundo fator e acesso com hora marcada | 30 dias | 25 mil / 10 mil | Probabilidade provável de 20% para 10% | 10% × 520 = 52 mil | 800 mil |
| B. Cópia isolada e teste trimestral de restauração | 60 dias | 50 mil / 20 mil | Parada de 2 a 4 dias; recuperação de 60 a 100 mil | 20% × 200 = 40 mil | 260 mil |
| A + B | 60 dias | 75 mil / 30 mil | As duas | 10% × 200 = 20 mil | 260 mil |
| C. Seguro | 45 dias após A + B | 60 mil / 60 mil | Reembolso, com franquia de 100 mil e limite de 500 mil | Não calculada | Parada igual |

Com B, o evento provável custa 3 × 40 + 80 = R$ 200 mil; na ponta ruim, 4 × 40 + 100 = R$ 260 mil.

**Leitura.**

- A é barata e corta a chance pela metade, mas não resolve o critério da diretora: o evento ruim continua em R$ 800 mil. Só B o traz para menos de R$ 300 mil.
- **Por que não só B?** B já cumpre o limite por evento. Acrescentar A custa R$ 45 mil em três anos e evita mais R$ 60 mil no caso provável, ou R$ 30 mil se as probabilidades forem metade. O que sustenta A é também reduzir o R-02, que B não altera, e atender à exigência da apólice.
- A apólice exige segundo fator e restauração testada. Hoje não haveria cobertura; C só pode vir depois de A e B.
- Evitar, encerrando o acesso externo, custaria R$ 120 mil por ano em visitas, com as outras entradas ainda abertas. Não recomendado.
- **Sensibilidade:** em três anos, A + B custa 75 + 30 + 30 = R$ 135 mil e evita 3 × 84 = R$ 252 mil no caso provável. Se as probabilidades forem metade, evita 3 × 42 = R$ 126 mil e quase empata. A recomendação se apoia no limite por evento, não só na média.

## Decisão pedida

> Diretora-geral: aprovar A + B (R$ 75 mil no primeiro ano) até sexta-feira e decidir sobre o aceite temporário de 60 dias. Até a conclusão, um evento pode custar de R$ 280 mil a R$ 800 mil. Como medida provisória, propomos manter o acesso do suporte desligado a partir de hoje e abri-lo só a pedido, com acompanhamento. Sem decisão, a exposição continua acima do seu limite.

| Campo | Valor |
| --- | --- |
| Atual | Alto; 10% a 30%; R$ 280 mil a 800 mil |
| Alvo | Médio; 5% a 15%; R$ 140 mil a 260 mil |
| Real | Vazio até o teste de restauração e a conferência de todas as contas |
| Aceite temporário | Vence no dia 60 ou se o acesso ficar aberto sem acompanhamento. Assinatura: pendente |

## Dia 75: plano "concluído", risco ainda não

Todos os chamados foram fechados. A verificação achou segundo fator em 14 de 16 contas externas; as duas restantes são de administrador. A restauração funcionou, mas levou 5 dias, com recuperação estimada de R$ 60 mil a 100 mil: 5 × 40 + 60 a 100 = **R$ 260 mil a 300 mil**.

- As duas contas mantêm aberto o caminho mais valioso. "87,5% de cobertura" não sustenta a queda para 5%–15%: mantenha 10%–30% até o acerto.
- O impacto melhorou de fato, mas passou do alvo e encosta no limite da diretora.
- O nível real é Médio, igual ao do alvo, mas probabilidade e perda ficaram acima das faixas prometidas. Por isso volta à dona: corrigir as duas contas em 48 h e escolher entre investir para restaurar em até 4 dias ou propor novo alvo, com aceite e vencimento. O aceite, assinado pela diretora-geral no dia 0, venceu no dia 60 e não se prorroga sozinho; os 15 dias seguintes correram sem decisão: leve hoje à diretora-geral.

## Trecho de registro revisado

Outra organização, com método próprio: P × I de 1 a 5, alto a partir de 12, crítico a partir de 20. O método foi mantido.

| ID | Como estava | Defeito | Proposta, a confirmar com o dono |
| --- | --- | --- | --- |
| R-07 | "Falta de segundo fator"; inerente 4×4 = 16; residual 2×2 = 4; ação vencida há 3 meses | Fragilidade no lugar de cenário; crédito por ação aberta; impacto caiu sem motivo | Reescrever; atual 4×4 = **16**; alvo 2×4 = 8; nova decisão sobre o prazo |
| R-11 | Vazamento por credencial roubada; residual 3×5 = 15; dono "TI" | Mesma causa do R-07; dono sem nome | Manter o ID, ligar ao R-07, nomear o dono do processo e destacar o impacto 5 |
| R-15 | Queda do provedor; inerente 2×5 = 10; residual 12 | Residual acima do inerente; 12 não sai de 2×5 | Pedir P e I do residual; sem eles, **pendente**, não 10 |
| R-19 | Sistema sem suporte; residual 3×4 = 12; "aceito pela TI" | Sem autoridade, data nem vencimento | Reabrir como **sem decisão** e levar à alçada |

Mensagem de abertura: "Um risco mostrado como 4 está em 16. Outro, de nível alto, consta como aceito sem aceite válido. R-07 e R-11 dependem da mesma correção, vencida há três meses. São essas as decisões desta semana."
