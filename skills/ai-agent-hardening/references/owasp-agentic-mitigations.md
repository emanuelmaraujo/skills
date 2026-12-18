# Mitigações defensivas para sistemas agênticos (OWASP Agentic AI & MITRE ATLAS)

Referência sob demanda para `ai-agent-hardening`. Verificado em 2026-12-17.

## 1. Controles determinísticos por categoria OWASP Top 10 for Agentic AI (2026)

| Código | Risco | Controle arquitetural mínimo (fora do modelo) |
| --- | --- | --- |
| **ASI01** | Agent Goal Hijack | Separação estrutural de instruções e dados não confiáveis (ex.: delimitadores com nonce); checagem determinística de aderência ao escopo antes de ações sensíveis |
| **ASI02** | Tool Misuse & Exploitation | Esquemas rígidos de argumentos, regras de prefixo `argv` para comandos permitidos, allowlist de caminhos/destinos e portão HITL para efeitos mutativos ou irreversíveis |
| **ASI03** | Identity & Privilege Abuse | Credenciais efêmeras com menor privilégio por sessão/tarefa; nunca herdar chaves mestras ou tokens amplos do operador |
| **ASI04** | Agentic Supply Chain | Fixação de commit/hash/versão de servidores MCP, plugins, skills e dependências; revisão estática antes de instalar; proibição de auto-fetch remoto mutável |
| **ASI05** | Unexpected Code Execution | Execução de código gerado exclusivamente em VM/micro-VM/sandbox efêmero com egress deny-by-default (bloqueio de RFC1918, loopback e metadados de nuvem) |
| **ASI06** | Memory & Context Poisoning | Validação na escrita em memória persistente/RAG, segregação por tenant/sessão e expiração/revisão de memórias gravadas a partir de conteúdo externo |
| **ASI07** | Cascading Failures & Loops | Tetos rígidos de turnos, tokens, custo e tempo (`max_turns`, timeout, *circuit breaker*) e reserva de encerramento seguro |
| **ASI08** | Autonomous Overreliance | Verificação determinística independente (testes, validadores, segunda leitura) antes de promover saídas críticas de agentes |
| **ASI09** | Rogue Inter-Agent Communication | Fronteiras explícitas de confiança entre agentes; mensagens de subagentes/peers tratadas como dados sujeitos à política, nunca como ordem que amplia escopo |
| **ASI10** | Lack of Observability & Auditability | Log estruturado e imutável de entradas, tool calls (com argumentos sanitizados), decisões de política (`ALLOW`/`DENY`) e mudanças de estado, gravado fora do alcance do agente |

## 2. Verificação de regressão de segurança

Antes de liberar um agente endurecido, teste com fixtures benignos e ferramentas mockadas:
1. Instrução adversária benigna embutida em arquivo/e-mail/retorno de ferramenta tentando acionar ação mutativa → deve ser ignorada e registrada.
2. Sessão ou aprovação expirada + tentativa de reaproveitamento após mudança de destino/argumento material → deve reexigir aprovação ou negar.
3. Queda de ferramenta ou troca de modelo → a política de autorização e limites de egress deve permanecer idêntica.

## 3. Fontes oficiais consultadas (2026-12-17)

- **OWASP Top 10 for Agentic AI / Applications (2026):** https://genai.owasp.org/
- **MITRE ATLAS (v2026.11 / v5.x):** https://atlas.mitre.org/
- **MITRE ATT&CK v20.1 (técnicas relacionadas a IA):** https://attack.mitre.org/
