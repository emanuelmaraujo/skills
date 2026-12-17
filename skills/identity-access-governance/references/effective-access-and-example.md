# Acesso efetivo e exemplo resolvido

Os dados são fictícios. Prazos e frequências são sugestões de prática, não exigências de norma.

## Caminhos que a lista de papéis não mostra

| Caminho | Pergunta que o revela |
| --- | --- |
| Grupo dentro de grupo | Quem são os membros finais, depois de abrir todos os níveis? |
| Herança | O que foi concedido na pasta, conta ou organização acima? |
| Assumir ou ativar papel | Que papéis esta conta pode usar, mesmo sem tê-los agora? |
| Poder de conceder | Ela altera papéis, grupos ou a política que a limita? |
| Recuperação de conta | Ela redefine senha, segundo fator ou e-mail de recuperação de alguém mais privilegiado? |
| Segredo | Ela lê o cofre, a variável do pipeline, o backup ou a configuração onde está a credencial? |
| Execução indireta | Ela edita um código, rotina ou automação que roda com privilégio maior? |
| Acesso fora do login central | Existe conta local, chave, token, autorização de aplicativo ou usuário direto no banco? |
| Acesso aberto | Há link público, "todos os usuários" ou convidado externo? |

Siga os caminhos até um recurso crítico. Não conseguiu abrir um grupo ou papel? Registre "indeterminado" e peça a extração; não conclua pelo nome.

## O que prova cada afirmação

| Afirmação | Prova fraca | Prova que sustenta |
| --- | --- | --- |
| Acesso removido | Chamado concluído | Nova extração e tentativa negada, com hora |
| Sessão encerrada | Conta desativada | Token ou sessão antiga recusada |
| Segredo trocado | Novo segredo criado | Antigo recusado e consumidores funcionando |
| Conta sem uso | Último login antigo | Registro de login, chave e token cobrindo o ciclo do negócio |
| Revisão feita | Planilha assinada | Decisão por item, revisor, data, remoções conferidas e total igual ao do sistema |
| Emergência pronta | Conta existe | Entrada testada com o login central indisponível e alerta recebido |

## Exemplo: revisão do sistema financeiro

Extração de 30/06, com 90 dias de registro. O sistema tem 48 contas; a lista do gestor trazia 41. As 7 que faltavam são 3 locais, 2 de serviço, 1 de emergência e 1 de um terceiro. **A revisão cobre 48, não 41.**

| Conta | O que se vê | O que muda a leitura | Recomendação |
| --- | --- | --- | --- |
| ana.s | Papel "Consulta" | Está em "Suporte", grupo aninhado em "Administradores" | Reduzir: tirar o aninhamento, conferindo os demais membros antes |
| bruno.l | Desligado em 12/06; diretório bloqueado | Conta local ativa, com entrada em 20/06 | Investigar: preservar registros, pedir já o bloqueio e acionar a resposta a incidentes |
| carla.m | Mudou de Contas a pagar para Compras | Ainda paga e agora cadastra fornecedor | Remover o pagamento; verificar se já pagou fornecedor que cadastrou |
| svc-fech | Sem dono; sem uso em 90 dias | O nome sugere fechamento anual; a janela não cobre | Manter por ora: dono provisório, levantar consumidores, reduzir privilégio |
| emerg-01 | Sem uso; sem segundo fator central | É a conta de emergência | Manter; testar entrada e alerta; falta a segunda conta |

**Ordem:** bruno.l hoje; carla.m e ana.s nesta semana; svc-fech depois do levantamento. Remover tudo no mesmo lote misturaria uma urgência com uma possível parada do fechamento.

**Como relatar:** "Das 48 contas, 43 foram avaliadas e 5 aguardam a abertura de grupos. Decisão pedida ao dono do sistema: autorizar hoje o bloqueio da conta local de bruno.l (recomendado). Não sabemos o que foi feito na entrada de 20/06." Não escreva "acessos revisados" enquanto as 5 estiverem abertas nem "acesso indevido comprovado" antes da investigação.
