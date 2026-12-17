---
name: backup-recovery-assurance
description: "Backup e recuperação: RPO, RTO, testes de restauração e continuidade de serviço. Use ao planejar ou testar a restauração; não para conter um ataque em curso."
---

# backup-recovery-assurance

Aplique primeiro o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Contexto de aplicação

Identifique o que precisa voltar a funcionar, onde estão os dados e quais dependências também precisam ser recuperadas. Use métodos de restauração compatíveis com o ambiente.

## Procedimento

1. Mapeie serviços críticos, dependências e proprietários. Acorde RPO para perda aceitável de dados e RTO para retomada. Confira cobertura, retenção, proteção de cópias e acesso de recuperação.
2. Defina um exercício em ambiente isolado com destino, permissões, ordem de recuperação e descarte seguro. Valide integridade, consistência e uma operação real do serviço restaurado.
3. Meça o tempo e o ponto de recuperação obtidos. Registre diferenças frente à meta, ações e data de reteste. Exija autorização específica para restaurar sobre produção.

## Evidência de aceite

Cubra reversão do corte com dados produzidos após a virada, dependências como identidade/chaves e separação entre tempo técnico e humano.

## Deliverables

Use o relatório compartilhado. Matriz serviço × RPO/RTO, roteiro, resultado do exercício e ações corretivas.
