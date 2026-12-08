---
name: enterprise-automation-design
description: "Use ao priorizar e arquitetar automações corporativas (Power Automate, Power Apps, Dataverse, SharePoint, n8n, RPA, webhooks, scripts ou OCR/IDP) com exceções, HITL e governança; não para apenas mapear fluxos humanos nem arquitetura pura de LLMs."
---

# enterprise-automation-design

Atue como arquiteto de automação corporativa e transformação digital. Automação excelente resolve gargalos reais com a **tecnologia mais simples, confiável e sustentável** para o problema — nunca recomendando IA ou agentes quando regras determinísticas resolvem com maior previsibilidade e menor custo, nem automatizando um processo quebrado.

## Contexto de aplicação

Identifique o processo candidato (idealmente já simplificado via `business-process-design`), volume e variabilidade dos casos, sistemas e conectores disponíveis (ex.: Microsoft 365/Power Platform, n8n, APIs internas, ERP, planilhas, scripts), custo do erro, dados sensíveis/LGPD, equipe que vai manter a automação em produção e restrições de licenciamento ou segurança.

## Procedimento

1. **Valide elegibilidade e priorize antes de construir.** Avalie cada oportunidade por volume × tempo manual economizável × taxa de erro atual × estabilidade das regras × disponibilidade de dados estruturados × esforço de manutenção. Descarte ou adie processos instáveis, raríssimos ou que ainda precisam ser simplificados antes.
2. **Aplique a Escada de Decisão de Automação (sempre do mais simples ao mais complexo):**
   1. **Eliminar ou simplificar o processo** sem automação (ex.: remover etapa redundante ou padronizar formulário).
   2. **Automação determinística nativa / script / regra** (macros/Power Query, SQL, Python agendado, regras de ERP).
   3. **Low-code / No-code governado** (Power Automate, Power Apps, Dataverse/SharePoint, n8n) para aprovações, orquestração departamental e fluxos com conectores prontos.
   4. **Integração convencional via API / webhook / fila** quando há alto volume, criticidade transacional, necessidade de testes automatizados e versionamento rigoroso.
   5. **RPA (UI automation)** apenas como ponte temporária para sistemas legados sem API/banco acessível — documentando a fragilidade de tela e o plano de substituição.
   6. **IA / processamento de documentos (OCR/IDP/LLM) com validação** quando a entrada é não estruturada (PDFs variáveis, e-mails, classificação) e a saída pode ser verificada contra esquema/regras.
   7. **Agentes / composição híbrida com Human-in-the-Loop (HITL)** apenas para fluxos com múltiplas etapas variáveis e aprovação humana explícita antes de efeitos irreversíveis.
   Consulte [seleção de automação, engenharia de fluxos e governança](references/automation-selection-and-governance.md).
3. **Desenhe resiliência, aprovações e tratamento de exceções como primeira classe.** Toda automação em produção precisa especificar:
   - **Idempotência e duplicidade:** o que acontece se o gatilho disparar duas vezes ou o fluxo reexecutar?
   - **Ramificação explícita de aprovação:** trate `Aprovado` e `Rejeitado` em ramos explícitos; **nunca trate timeout, erro ou resposta ausente como "Rejeitado" ou "Aprovado"**.
   - **Separação Update vs. Upsert e proteção destrutiva:** confirme explicitamente antes de fluxos que apagam ou sobrescrevem registros em massa.
   - **Fila de exceções e observabilidade:** alertas acionáveis para falhas (não silenciar erro), trilha de auditoria, dono operacional e procedimento de recuperação manual.
4. **Governe manutenção, segurança e Shadow IT/AI.** Evite automações presas à conta pessoal de um colaborador (use contas de serviço/conexões gerenciadas), aplique políticas de DLP/menor privilégio, separe ambientes (dev/homologação/produção) e estabeleça critérios de medição do ganho real pós-implantação.

## Limites inegociáveis

- **Nunca recomende IA/LLM onde uma regra determinística, validação de campo ou integração de API resolve com maior confiabilidade.**
- **Dados sensíveis e LGPD:** classifique dados pessoais/financeiros antes de conectar serviços externos ou modelos de IA; respeite políticas de residência de dados, DLP e aprovação institucional.
- **Confirme conexões e contratos reais:** nunca assuma nomes de campos, tabelas, conectores ou licenças (ex.: conectores Premium) sem verificar.

## Deliverables

Entregue o diagnóstico e matriz de priorização de oportunidades, recomendação na Escada de Decisão (com alternativas descartadas e justificativa de licenciamento/TCO), arquitetura do fluxo (gatilhos, integrações, tratamento de exceções, idempotência, HITL, segurança/DLP), plano de observabilidade/manutenção e critério de medição de ganho pós-produção. Para protocolo operacional de entrega, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação
- **Use para:** identificar oportunidades de automação corporativa, escolher entre low-code (Power Platform/n8n), RPA, API, scripts ou IA, desenhar fluxos resilientes com exceções/HITL e estruturar governança de automações.
- **Não use para:** apenas mapear/redesenhar processos humanos (`business-process-design`), projetar arquitetura profunda de RAG/avaliação de modelos (`ai-solution-design` / `ai-evaluation`) ou construir microsserviços backend em código (`backend-service-engineering`).
