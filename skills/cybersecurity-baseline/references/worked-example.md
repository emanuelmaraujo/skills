# Exemplo resolvido (dados fictícios)

Distribuidora com 48 pessoas, uma pessoa de TI com 10 horas por semana para segurança e um prestador. Relato recebido: "temos MFA em 96% das contas, backup diário e antivírus".

## 1. O denominador muda o quadro

| Fonte | Contagem |
| --- | --- |
| Folha de pessoal | 48 |
| Contas ativas no e-mail | 61 |
| Contas no relatório de MFA | 50, com 48 habilitadas (96%) |

Das 61 contas, 48 são de pessoas atuais, 6 de pessoas que saíram, 4 são compartilhadas ou de serviço e 3 do prestador. MFA: 48/61, ou 79%. Entre as 13 sem MFA estão 2 dos 3 administradores. O relatório de 96% excluía 11 contas.

## 2. Matriz (trecho)

| Controle | Estado | Cobertura | Exceções | Evidência |
| --- | --- | --- | --- | --- |
| MFA geral | Parcial | 48/61 | 13 contas | Exportação de 03/02 |
| MFA de administradores | Parcial | 1/3 | 2 contas do prestador | Exportação de 03/02 |
| Desligamento | Parcial | a apurar | 6 contas ativas de quem saiu | Folha × contas, 03/02 |
| Backup do ERP | Declarado | a apurar | Nenhuma restauração vista | Relato da TI |
| Backup do e-mail | Desconhecido | a apurar | Ninguém soube responder | Pergunta ao prestador |
| Posse do domínio | Desconhecido | a apurar | Titular não confirmado | Painel não acessado |

## 3. Primeiro ciclo: 40 horas em 30 dias

| Ordem | Ação | Horas | Depende de | Teste de conclusão |
| --- | --- | --- | --- | --- |
| 1 | Confirmar titular e recuperação do domínio e da conta principal | 4 | Direção | Dois responsáveis internos conseguem recuperar |
| 2 | Bloquear, sem apagar, as 6 contas de quem saiu e encerrar sessões | 4 | RH confirma a lista; nenhuma recupera o domínio ou sustenta integração | Folha × contas sem diferença inexplicada |
| 3 | Criar conta de emergência; exigir MFA dos administradores e, em seguida, das demais contas de pessoas; mapear as de serviço | 12 | Ações 1 e 2 | 3/3 administradores e todas as contas de pessoas exigidos; login sem segundo fator recusado; contas de serviço com dono e exceção com vencimento |
| 4 | Restaurar o ERP em ambiente separado e isolar uma cópia | 14 | Espaço e prestador | Usuário confere pedidos do dia; tempo medido |
| 5 | Confirmar alteração bancária por telefone já cadastrado | 2 | Financeiro | Todas as alterações do mês com registro |

Total: 36 horas, com 4 de reserva. A ação 5 não depende das outras e começa no primeiro dia.

**Adiado de propósito:** segmentação da rede e central de registros. Motivo: não fecham os caminhos abertos hoje e não cabem nas horas. Medida provisória: alerta de novo administrador e de regra de encaminhamento para duas pessoas. A direção precisa registrar que aceita a espera até a revisão de 90 dias.

## 4. Decisões pedidas à direção

1. Exigir que o prestador use contas nominais com MFA. **Recomendação: sim, em 7 dias**, com bloqueio das contas genéricas depois disso. Sem decisão, quem obtiver uma senha do prestador administra tudo.
2. Autorizar o teste de restauração fora do horário de pedidos. **Recomendação: sim, neste ciclo.** Até lá, não afirme a clientes ou seguradora que o backup é testado.

## 5. Comportamento, 60 dias depois

Na simulação autorizada, 48 receberam, 9 clicaram, 14 relataram e o primeiro relato veio em 6 minutos. O indicador principal é 14/48 (29%) de relato e o tempo até ele, pois um aviso rápido permite conter. Clicar e avisar conta como relato. "Presença de 100% no treinamento" não entra no painel como resultado.
