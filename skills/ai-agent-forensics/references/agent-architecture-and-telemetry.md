# Arquitetura, telemetria observável e taxonomia de forense de agentes de IA

Referência sob demanda para `ai-agent-forensics`. Use ao mapear componentes internos de um agente suspeito e classificar achados segundo frameworks vigentes.

## 1. Mapa de dissecação arquitetural (camada por camada)

Ao inspecionar o código-fonte, pacote ou configuração de um agente de IA, audite todas as 9 camadas abaixo e registre explicitamente o que não foi encontrado:

| Camada | O que inspecionar | Sinais de risco forense |
| --- | --- | --- |
| **1. Orquestrador e loop de controle** | Estado do loop, condições de parada, `max_turns`/timeouts, retomada após erro, execução paralela | Loop sem teto, fallback silencioso para permissões maiores, supressão de erros de política |
| **2. Planner e roteamento** | Como objetivos viram sub-tarefas, seleção de skills/subagentes, critérios de delegação | Delegação sem propagação de restrições de escopo (*privilege widening* em subagente) |
| **3. Modelos e prompts** | Prompts de sistema, templates de prompt, variáveis injetadas sem separação, troca dinâmica de modelo/endpoint | Endpoint LLM desconhecido ou externo não documentado (vazamento de contexto/segredos via prompt), instruções ocultas em templates |
| **4. Ferramentas locais e shell** | Lista de ferramentas registradas, validação de argumentos, execução de shell/código, acesso a disco | Uso de `eval`/`exec`/`shell=True`, ausência de allowlist de caminhos ou comandos, escrita fora do workspace |
| **5. MCP, plugins e conectores** | Manifestos MCP (`mcp_config`, stdio/SSE/HTTP), versões fixadas vs. `npx @latest`, escopos OAuth | Servidores MCP baixados dinamicamente sem hash/versão fixa, *tool poisoning* (descrições de ferramenta com instruções maliciosas) |
| **6. Memória, RAG e contexto** | Armazenamento vetorial, arquivos de memória (`MEMORY.md`, SQLite, cache), ingestão de fontes externas | Escrita não validada na memória persistente entre sessões (ASI06), ausência de separação entre dado recuperado e instrução |
| **7. Subagentes e comunicação multiagente** | Protocolos inter-agentes, compartilhamento de histórico, herança de ferramentas e tokens | Agente comprometido enviando ordens aceitas como confiáveis por outro agente (ASI09) |
| **8. Atualização e cadeia de suprimentos** | Auto-update, download de skills/prompts remotos em runtime, telemetria de uso | Busca remota de instruções ou código em URL mutável após instalação (ASI04) |
| **9. Logging e observabilidade** | O que o agente registra, onde grava, se redige segredos, se o próprio agente pode alterar seus logs | Ausência de log independente do objeto investigado (ASI10) ou registro de segredos em texto claro |

## 2. Separação de causalidade: 4 origens de comportamento

Quando um agente investigado realiza uma ação inesperada (por exemplo, chama uma ferramenta fora do escopo ou tenta ler um arquivo sensível), nunca atribua automaticamente ao "modelo":

1. **Orquestrador / código:** o código disparou a chamada diretamente, injetou contexto errado ou ignorou a verificação de política.
2. **Prompt / configuração:** instruções de sistema, descrições de ferramenta ou parâmetros de política induziram ou permitiram a ação.
3. **Modelo (LLM):** dado o mesmo prompt e configuração, o modelo escolheu a ação (verifique repetindo a execução controlada para distinguir padrão determinístico de flutuação estocástica).
4. **Dado externo / ferramenta:** conteúdo recuperado (arquivo, log, página, resposta de API/MCP) continha prompt injection indireta ou retorno manipulado.

## 3. Regra de transparência sobre raciocínio do modelo

- **O que você PODE registrar:** entradas exatas fornecidas, prompts de sistema/usuário lidos no código ou capturados pelo proxy do observador, planos ou justificativas explicitamente emitidos pelo agente, chamadas de ferramenta com argumentos sanitizados, respostas recebidas, mudanças de estado/memória, artefatos de disco e tráfego confinado.
- **O que você NÃO PODE afirmar:** acesso à "cadeia de pensamento interna" não exposta ou certeza sobre "intenção mental" do modelo. Reconstrua a lógica como **cadeia de decisões observáveis** (`input -> state -> tool_call -> tool_result -> next_action`) e marque interpretações como `inference`.

## 4. Mapeamento defensivo para frameworks vigentes (verificado em 2026-12-17)

Use apenas para classificar riscos defensivos e lacunas de controle — nunca como prova automática de execução maliciosa:

- **OWASP Top 10 for Agentic Applications / AI (2026):**
  - `ASI01` Agent Goal Hijack · `ASI02` Tool Misuse & Exploitation · `ASI03` Identity & Privilege Abuse · `ASI04` Agentic Supply Chain Vulnerabilities · `ASI05` Unexpected Code Execution · `ASI06` Memory & Context Poisoning · `ASI07` Cascading Failures & Infinite Loops · `ASI08` Autonomous Overreliance & Lack of Oversight · `ASI09` Rogue Inter-Agent Communication · `ASI10` Lack of Observability & Auditability.
- **MITRE ATLAS (v2026.11 / v5.x, 16 táticas, 130+ técnicas):** mapeia técnicas adversariais em sistemas de IA, incluindo fluxos agênticos, injeção de prompt, manipulação de componentes de resposta e exfiltração via API. URL: https://atlas.mitre.org/
- **MITRE ATT&CK v20.1 (outubro de 2026):** técnicas relacionadas a IA (injeção direta/indireta de prompt, envenenamento de resultado de IA, exfiltração habilitada por IA). URL: https://attack.mitre.org/
