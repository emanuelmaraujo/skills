# Exemplo resolvido: caixa postal comprometida

Caso sintético. Uma pessoa do financeiro relata às 14h10 (UTC-3) que um cliente recebeu dela um pedido de mudança de conta bancária que ela não enviou.

## Primeira hora

- **Severidade: crítica. Confiança: média.** A fraude está em curso, o que basta para o nível crítico; a caixa alcança contratos e cobranças de clientes. Ninguém viu ainda leitura de anexos.
- **Canal:** telefone e grupo fora do e-mail corporativo, pois a caixa pode estar sendo lida.
- **Dano em curso:** clientes podem pagar à conta errada. O aviso por telefone aos clientes que receberam a mensagem vem antes da investigação completa e precisa de autorização da direção. Na ligação, pergunte se já houve pagamento; se houve, o cliente deve acionar o banco dele na hora.
- **Preservação:** exportar sessões, entradas e regras da caixa; suspender a expiração dos logs, que guardam 30 dias.

## Pedido de decisão

| Campo | Valor |
| --- | --- |
| Ação | Exportar e encerrar sessões, trocar senha, revogar aplicativos, remover segundo fator e regras desconhecidos |
| Efeito | A pessoa fica sem e-mail por cerca de 1 hora (estimativa) |
| Reversão | Simples |
| Custo para a prova | Baixo, se sessões e regras forem exportadas antes |
| Quem autoriza | Gestão de TI; suplente se não atender em 15 minutos |
| Validade | Até a conta ser liberada pela coordenação do incidente |
| Verificação | Nenhuma entrada nova da origem suspeita em 24 horas |
| Recomendação | Executar já; cada hora mantém a fraude possível |

## Linha do tempo (UTC)

| Hora | Evento | Fonte | Status |
| --- | --- | --- | --- |
| Dia 3, 11:42 | Entrada de origem inédita | Log de identidade | Fato |
| Dia 3, 11:49 | Regra que move respostas de clientes para pasta oculta | Auditoria da caixa | Fato |
| Dia 3 a 9 | Leitura das conversas de cobrança | Comportamento das mensagens | Inferência |
| Dia 9, 16:30 | Pedido falso enviado a 4 clientes | Rastreamento de mensagens | Fato |
| Dia 9, 17:10 | Relato da pessoa; ciência da organização | Chamado | Fato |

Lacuna: o registro de leitura de itens não estava ativo. O texto correto é "não é possível afirmar quais mensagens foram lidas", e não "nenhum dado foi acessado". Jurídico e privacidade avaliam o dever de avisar com essa incerteza declarada.

## O que o escopo revelou

A busca pela mesma origem cobriu 120 de 120 contas, com 30 dias de log, e achou uma segunda conta com a mesma regra oculta. Trocar só a primeira senha teria deixado o invasor dentro.

## Aviso à direção (rascunho)

> Duas contas de e-mail foram acessadas por terceiros, a primeira desde o dia 3. Quatro clientes receberam pedido falso de pagamento. As duas contas estão bloqueadas e verificadas. Não sabemos como a senha foi obtida nem quais mensagens foram lidas. Pedimos agora a aprovação para avisar os quatro clientes por telefone; recomendamos aprovar. Próxima atualização às 18h, mesmo sem novidade.

## Encerramento

Continua aberto até a origem da senha ser descoberta ou a direção aceitar esse risco por escrito, e até a vigilância reforçada terminar. Ações: ativar o registro de leitura (teste: abrir um item e achá-lo no log); alerta para regra de caixa que oculte mensagens (teste: criar uma e receber o alerta); confirmação por telefone para mudança de conta bancária (teste: simular um pedido). Donos e datas: a definir com a gestão.
