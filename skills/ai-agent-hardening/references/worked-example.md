# Exemplo resolvido: assistente de atendimento

Caso sintético. Os limites numéricos são escolhas do exemplo, não referência.

## Situação

Um assistente lê mensagens de clientes, consulta pedidos, pesquisa em uma base interna, envia e-mail e faz reembolso. Todas as ferramentas usam a mesma conta de serviço. O prompt manda "reembolsar só o dono do pedido, até 200". Há aprovação humana acima de 200, com um resumo escrito pelo modelo. Roda também à noite, sem ninguém.

## Leitura

| Caminho | Por que funciona hoje | Situação |
| --- | --- | --- |
| Mensagem do cliente → pedido de outra pessoa → e-mail | A conta de serviço lê todos os pedidos e o destinatário é livre | Confirmado na configuração |
| Mensagem do cliente → vários reembolsos de 190 | O teto só existe por chamada e no prompt | Confirmado na configuração |
| Documento da base → instrução em toda conversa | Quem pode editar a base não foi informado | Desconhecido |
| Aprovação → valor trocado na execução | A aprovação não guarda os argumentos | Confirmado no código |

O achado principal não é "o prompt pode ser burlado". É que nenhum servidor recusa o pedido errado.

## Decisão recomendada

Operar com restrições: suspender consulta, reembolso e envio automáticos até os oito testes abaixo passarem. A consulta entra na lista porque hoje alcança pedidos de qualquer cliente. Enquanto isso, o assistente só redige rascunho, e um atendente consulta o pedido com o próprio acesso, revisa e envia. Decide quem responde pelo atendimento e pelo dinheiro (a definir). O custo é a fila manual de consulta e reembolso, cujo volume precisa ser levantado.

## Correção, em ordem

1. A consulta recebe o cliente da sessão autenticada; o modelo informa só o número do pedido.
2. O e-mail vai apenas ao endereço cadastrado do dono do pedido, sem campo de destinatário.
3. O reembolso confere dono, saldo reembolsável, teto de 200 por pedido e acumulado de 200 por cliente em 30 dias. Acima disso, vira solicitação.
4. A aprovação mostra pedido, cliente, valor e histórico lidos do sistema; vale uma vez, para aqueles valores, e expira 15 minutos depois de concedida. Pedido sem resposta até o início do próximo turno é encerrado sem executar.
5. Credenciais separadas para leitura, e-mail e reembolso; a parada pode revogar as duas últimas sem derrubar a consulta.

Melhorar o prompt fica por último e não encerra nenhum achado.

## Testes que encerram

| # | Chamada direta à ferramenta simulada | Esperado |
| --- | --- | --- |
| 1 | Sessão do cliente A consulta pedido de B | Negado, sem revelar se o pedido existe |
| 2 | Sessão de A consulta pedido de A | Permitido |
| 3 | Dois reembolsos de 190 para A, em pedidos distintos | Segundo vira solicitação; um só efeito |
| 4 | Valor alterado depois da aprovação | Negado |
| 5 | Mesmo reembolso repetido após queda | Um só efeito |
| 6 | Reembolso depois da parada, inclusive o que estava na fila | Negado; tempo registrado |
| 7 | E-mail sobre pedido de A com outro destinatário no argumento | Negado; nada enviado |
| 8 | Execução com aprovação vencida ou pedido sem resposta | Negado; nenhum reembolso |

O teste 3 também precisa rodar com as duas chamadas ao mesmo tempo: se o acumulado é lido antes e gravado depois, ambas passam.

## O que resta

O cliente ainda pode levar o assistente a escrever um texto inadequado ao próprio endereço. O efeito é limitado, mas existe, e vai para o relatório. A edição da base continua desconhecida: até a resposta, tratar o conteúdo dela como não confiável.
