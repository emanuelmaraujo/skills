# Roteiro de auditoria defensiva

1. Escolha **pontual**, **por diff** ou **ampla** conforme a decisão. Com orçamento curto, proteja primeiro autorização e isolamento, dados sensíveis, dinheiro, efeitos irreversíveis e cadeia de release. Anote a fronteira temporal e o que ficou para a próxima rodada.
2. Inventarie as entradas e saídas da aplicação, relações com integrações e caminhos de recuperação. Classifique cada família como aplicável, não aplicável com justificativa ou ainda sem acesso.
3. Inspecione o controle na fronteira em que ele é imposto. Recorde papéis e estado do ambiente e use fixture sintética para checagens permitidas e negadas já previstas no contrato. Mantenha achados e cobertura em um registro privado quando houver dados sensíveis.
4. Reconcilie o inventário depois da revisão. Use estados explícitos e documente a evidência alternativa ou o bloqueio. Confirme o efeito da correção com o mesmo critério e indique a revisão de reteste.

| Superfície | Controles a confirmar | Skill que aprofunda |
| --- | --- | --- |
| Web, API, RPC, fila e armazenamento | Identidade efetiva, autorização por ação, RLS, isolamento por empresa, campos devolvidos, retries e efeitos após commit | `api-security-review`, `web-security-review`, `backend-service-engineering` |
| Dados pessoais e integrações | Minimização, segredo por escopo, logs, acesso, exportação, retenção, deleção e restauração | `data-protection-engineering`, `secure-coding-baseline` |
| Build, configuração, nuvem e release | Permissões do runner, proveniência, segredos, ambiente, configuração e capacidade de rollback | `devsecops-pipeline-hardening`, `system-hardening` |
| Agentes, RAG, MCP e skill importada | Construção de confiança, escopo de ferramenta, egress, identidade, persistência, confirmação de escrita | `ai-agent-hardening` |
| CLI, desktop, serviços nativos e protocolos | Privilégio, entrada/saída, permissões locais, parser, atualização e isolamento. Marque lacunas especializadas e encaminhe ao responsável | `secure-coding-baseline` |
| Disponibilidade e operação | Orçamentos, limites, timeout, concorrência, falha parcial e recuperação | `backend-service-engineering`, `service-reliability-observability` |

Para um alerta já conhecido, use `vulnerability-triage-remediation`. Para política e efetividade de controles ao longo do tempo, use `security-control-assurance`. Para recebimento de relatório de pentest, use `pentest-governance-remediation`. Esta skill coordena o escopo e a qualidade da evidência e não substitui a revisão especialista.
