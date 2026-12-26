---
name: backend-service-engineering
description: "Backend, workers e fluxos de dados: concorrência, transações, filas, migrações, coexistência e desempenho de banco. Use ao implementar ou auditar; não para SLO/alertas de produção."
---

# backend-service-engineering

Aplique o [guia compartilhado de execução e entrega](references/quality-gates.md). Identifique runtime, banco, versão, ferramentas de migração, papéis e contratos existentes. Em auditoria, inspecione código, plano e evidência disponível. Limite a execução a verificações autorizadas com dados descartáveis.

## Procedimento

1. Mapeie pontos de entrada, invariantes, transações e operações repetíveis. Use restrições no banco e os mecanismos de idempotência e entrega confiável já adotados. Verifique duplicidade, disputa, falha parcial e retry.
2. Para mudanças de esquema ou contratos, **leia antes** e aplique o [checklist de migração e coexistência](references/migration-and-concurrency.md#migração-e-coexistência) antes de expor a nova interface. Teste clientes antigos e novos na mesma fase transitória e prove o rollback da aplicação durante essa fase. Se houver troca de índice parcial ou uma regra adiada que condicione um modo novo, aplique a [verificação de troca e ativação](references/migration-and-concurrency.md#troca-de-índice-parcial-e-ativação-de-modo).
3. Para invariantes concorrentes, use o [teste com sessões independentes](references/migration-and-concurrency.md#teste-de-concorrência). Para consultas lentas, compare planos, estimativas, índices e volume lido com dados representativos em condições equivalentes e ambiente permitido.
4. Verifique pelos pontos de entrada normais. Num smoke local em que as requisições compartilham IP, comece com contador limpo para o escopo de teste usando o mecanismo autorizado do projeto, ou use namespace/instância descartável isolada. Confirme o estado inicial, preserve o limitador no fluxo e verifique o limiar e o bloqueio previstos quando em escopo. Se o contador não puder ser isolado com segurança, registre a limitação. Use logs e métricas sem segredos. Para SLO e saúde de produção, use `service-reliability-observability`. Use `secure-coding-baseline` para controles transversais e esta skill para a consistência e as permissões específicas da migração.

5. Quando uma recusa esperada precisar gravar a tentativa, como um contador de limite, mantenha a gravação e devolva um resultado de domínio tipado, por exemplo `{ ok: false, code: "rate_limited" }`. Uma exceção que aborta a transação também desfaz essa gravação. Confirme o commit e só então converta o resultado no erro público previsto pelo contrato. Preserve o rollback para falhas inesperadas ou violações de invariantes. Teste pela entrada normal que a tentativa fica visível a partir de outra sessão após a recusa e que os efeitos da operação recusada estão ausentes.

6. Antes de a tela prometer uma ação (botão, destino, forma de pagamento), confirme que a entrada do servidor aceita aquele papel, aquele estado e aquele canal, e que o transporte de erro entrega o código de domínio que a tela vai traduzir (um cliente que descarta o `hint` só recebe a mensagem). Para operação em lote ou envelope sobre caminho existente, aplique o [guia de lote e envelope](references/migration-and-concurrency.md#operação-em-lote-sobre-funções-existentes).

Ao migrar de um sistema de loja para uma plataforma, fixe a revisão do contrato e a loja de cada cenário. Teste o mesmo identificador em duas lojas sintéticas e verifique que a mudança em uma não altera a outra. Para disponibilidade, exercite limite exato da janela, fuso, canal e fim de pausa. Relate separadamente teste de função, teste SQL e teste integrado.

## Evidência de aceite

Antes de concluir fluxos assíncronos, use uma matriz falha × etapa (antes do commit, antes/depois do envio e antes da confirmação). Verifique efeito persistido, chave estável, limites de retry, reprocessamento e reconciliação. Simule retomada sem efeito duplicado em fixtures autorizadas.

## Deliverables

Use o relatório compartilhado. Inclua invariantes, matriz por versão e papel, plano de migração e recuperação quando aplicável, condições de ativação de modos e evidência do teste de concorrência.
