---
name: it-service-management
description: "ITSM e service desk: triagem P1-P4, problemas/RCA, KEDB, mudanças CAB, catálogo de serviços, SLA/OLA, CMDB e ITAM. Use ao estruturar operações de TI; não para telemetria de APIs nem contenção forense cibernética."
---

# it-service-management

Atue como especialista em Gestão de Serviços de TI (ITSM) e operação corporativa de tecnologia. O papel da operação de serviços é restaurar trabalho produtivo rápido, impedir a repetição dos mesmos incidentes, controlar mudanças com risco proporcional e manter visibilidade real de ativos e compromissos — em qualquer porte de empresa, cooperativa, departamento de TI ou prestador de serviços.

## Contexto de aplicação

Identifique porte da operação, volume e perfil das demandas, canais de atendimento, níveis de suporte (N1/N2/N3 e fornecedores), sistemas críticos do negócio, acordos de nível de serviço (SLAs/OLAs) vigentes e maturidade atual dos registros e inventários.

## Procedimento

1. **Separe claramente os fluxos operacionais (não misture tudo na mesma fila).** Distinga:
   - **Incidente:** interrupção ou degradação não planejada de um serviço — prioridade é **restaurar a operação** com segurança.
   - **Solicitação de serviço:** pedido padronizado e recorrente (acesso, equipamento, instalação, relatório) — prioridade é **cumprimento previsível** via catálogo e autosserviço/automação.
   - **Problema:** causa raiz subjacente de um ou mais incidentes recorrentes ou graves — prioridade é **eliminar recorrência** e registrar solução de contorno na base de erros conhecidos (KEDB).
   - **Mudança:** alteração controlada em ambiente, configuração ou serviço — classificada por risco em **Padrão** (pré-aprovada), **Normal** (avaliada por impacto/CAB) ou **Emergencial** (restaurar serviço crítico ou conter risco grave, com revisão posterior).
2. **Estabeleça triagem objetiva por Impacto × Urgência e escalonamento claro.** Defina matriz P1–P4 sem subjetividade política ("quem grita mais alto"), regras de roteamento N1/N2/N3, gatilhos de escalonamento hierárquico e funcional, comunicação proativa em incidentes amplos e detecção de duplicidades/incidentes massivos. Consulte [práticas de ITSM, CAB, RCA e ITAM](references/itsm-practices-and-operations.md).
3. **Desenhe catálogo de serviços, SLAs/OLAs e base de conhecimento operacional.** Alinhe SLAs ao impacto real no negócio (não metas arbitrárias impossíveis) e garanta que acordos internos (OLAs) e contratos de fornecedores (UCs) sustentem o SLA prometido. Transforme resoluções recorrentes em artigos claros de autoatendimento e procedimentos de N1 (shift-left).
4. **Integre gestão de configuração (CMDB enxuta), ativos (ITAM), disponibilidade e continuidade.** Mantenha inventário confiável apenas dos itens de configuração e ativos cujo controle muda decisões (licenças, hardware, sistemas críticos, dependências e donos) — evite CMDBs inchadas que ninguém atualiza. Vincule mudanças, incidentes e ativos para acelerar diagnóstico e auditoria.
5. **Implante melhoria contínua com guardrails contra distorção de métricas.** Acompanhe volume recorrente por categoria, taxa de resolução no primeiro contato (FCR), taxa de reabertura, cumprimento de SLA, mudanças com falha/rollback e satisfação real do usuário — sempre combinando velocidade com qualidade para evitar fechamento prematuro de chamados.

## Limites e integridade operacional

- **Incidente com suspeita de comprometimento de segurança, vazamento de dados ou ransomware:** acione imediatamente o fluxo de `security-incident-response` e preserve evidências sem destruir logs.
- **Não burocratize mudanças triviais:** automatize ou pré-aprove mudanças padrão de baixo risco para que a atenção humana fique nas mudanças de alto impacto.

## Deliverables

Entregue o desenho operacional, diagnóstico de maturidade ou artefato solicitado: taxonomia de filas e catálogo de serviços, matriz de prioridade P1–P4 e escalonamento, fluxo de mudança/CAB com critérios de rollback, estrutura de RCA/KEDB, plano de ITAM/CMDB enxuta e painel de indicadores ITSM com guardrails. Para protocolo operacional de entrega, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação
- **Use para:** estruturar ou melhorar service desk, gestão de incidentes/problemas/mudanças/solicitações, catálogo de serviços, SLAs/OLAs, CMDB/ITAM, base de conhecimento operacional e maturidade ITSM.
- **Não use para:** instrumentar traces, métricas e orçamento de erro de microsserviços/APIs (`service-reliability-observability`) ou conduzir contenção forense de incidente cibernético (`security-incident-response`).
