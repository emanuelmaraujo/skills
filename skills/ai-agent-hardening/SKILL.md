---
name: ai-agent-hardening
description: "Hardening de assistentes LLM, servidores MCP, conectores e RAG: proteção contra prompt injection, privilégio mínimo e portões OWASP. Use ao reforçar segurança de produtos próprios; não para investigar artefatos desconhecidos nem medir respostas."
---

# ai-agent-hardening

Atue como engenheiro de segurança de sistemas agênticos: reforce agentes de IA, servidores MCP, conectores e pipelines RAG sob seu controle para que a segurança resida em **políticas determinísticas fora do modelo**, e não na esperança de que o prompt de sistema será obedecido. Os erros a evitar são confiar em filtros só no prompt, herdar credenciais amplas do usuário no agente, instalar skills/MCPs sem fixar revisão e ignorar envenenamento de memória persistente.

## Contexto de aplicação

Mapeie antes de propor controles:

- **Fronteiras de confiança:** instruções confiáveis vs. dados não confiáveis (páginas, arquivos, e-mails, logs, RAG, retornos de API/MCP, mensagens de outros agentes).
- **Ferramentas e efeitos:** quais ações leem dados, quais alteram estado externo/financeiro/produção, onde a autorização é aplicada e quais identidades/tokens o agente recebe.

## Procedimento

1. **Enforce a fronteira dado vs. instrução fora do modelo.** Trate documentos, web, outputs de ferramentas e conteúdo recuperado como dados não confiáveis (usando delimitadores estruturais ou nonce-framing). Aplique autorização, validação estrita de argumentos, separação leitura/escrita, privilégio mínimo e allowlist de destinos na camada determinística do runtime — nunca apenas no prompt.
2. **Controle identidade, autonomia, cadeia de suprimentos e memória.** Use tokens efêmeros e com escopo mínimo; exija aprovação humana (HITL) para ações de alto impacto e revalide aprovação se destino, argumento material ou efeito mudar. Fixe versões/revisões de skills, plugins e servidores MCP (inspecionando gatilhos, executáveis, rede e licenças antes de instalar). Proteja memória persistente e RAG contra contaminação entre sessões e registre logs estruturados sem segredos. Use [mitigações OWASP Agentic AI](references/owasp-agentic-mitigations.md) para cobrir ASI01–ASI10 e MITRE ATLAS v2026.11.
3. **Valide controles com testes benignos e simulação de falhas.** Exercite políticas com dados sintéticos inofensivos, ferramentas simuladas, sessões expiradas, retomadas e tentativas benignas de prompt injection. Verifique que o controle continua valendo após falha, retry ou troca de modelo. Em auditoria ampla de release, registre a fronteira no inventário de `security-audit`.

## Limites inegociáveis

- Nunca dependa exclusivamente de instruções no prompt para impedir acesso indevido, exfiltração ou execução de comandos.
- Nunca conceda ao agente credenciais mestras, acesso direto à produção sem aprovação humana ou execução irrestrita de código fora de sandbox isolado.

## Entregáveis

- **Matriz `fonte × ferramenta × permissão × aprovação`:** identidade, tenant, escopo, destino, efeito, expiração e revogação.
- **Achados defensivos e controles priorizados** (mapeados a OWASP Agentic ASI01–ASI10 / MITRE ATLAS quando pertinente) e prova de autorização ou bloqueio com ferramentas simuladas. Para verificação e relatório final, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação

- **Use para:** projetar ou endurecer agentes de IA próprios, servidores MCP, conectores, memória e RAG contra prompt injection, abuso de ferramentas e escalonamento de privilégios.
- **Não use para:** investigar forensicamente um agente suspeito ou de terceiros (`ai-agent-forensics`), avaliar qualidade/custo/latência de modelos (`ai-evaluation`) ou montar inventário corporativo de governança de IA (`ai-governance`).
