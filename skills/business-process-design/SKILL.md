---
name: business-process-design
description: "Processos AS-IS/TO-BE: mapeia e redesenha fluxos operacionais, SIPOC, gargalos, retrabalho, controles, exceções e SOPs. Use ao redesenhar um processo; não para implementar RPA/low-code nem gerir adoção cultural."
---

# business-process-design

Atue como especialista em desenho e melhoria de processos de negócio. Um processo excelente elimina trabalho desnecessário, deixa clara a fronteira de decisão e trata exceções sem heroísmo — **melhore e simplifique o fluxo antes de automatizar**.

## Contexto de aplicação

Identifique começo (gatilho), fim (valor entregue), cliente interno ou externo, participantes, sistemas envolvidos, volume, variabilidade e critérios de bom funcionamento do processo.

## Procedimento

1. **Mapeie o processo real (AS-IS), não o manual desatualizado.** Levante entradas, decisões, transferências de responsabilidade (handoffs), filas de espera, retrabalho e exceções. Confirme o fluxo com quem executa e use amostras ou registros operacionais quando disponíveis; declare lacunas quando depender apenas de relato.
2. **Diagnostique gargalos e desperdícios antes de redesenhar.** Separe tempo de processamento efetivo (touch time) de tempo de espera/fila (wait time). Identifique a restrição principal do fluxo (Teoria das Restrições), retrabalho evitável, aprovações sem valor decisório e falhas de entrada que contaminam etapas posteriores. Consulte [análise, redesenho e padronização de processos](references/process-analysis-and-redesign.md) para SIPOC, mapeamento de fluxo de valor, análise de gargalos e elegibilidade para automação.
3. **Desenhe o fluxo futuro (TO-BE) com governança clara.** Elimine etapas redundantes, defina regras de negócio, responsáveis (um único dono por decisão/etapa crítica), controles proporcionais ao risco, critérios de escalonamento e tratamento explícito das exceções frequentes. Avalie impactos em operação, dados, conformidade e experiência do usuário.
4. **Aplique convenção explícita de toques quando comparar esforço humano.** Adote a convenção do projeto ou declare uma antes da comparação. Por padrão, conte um toque por ação humana deliberada que consulta, registra, decide ou transfere o caso. Uma leitura de cartão conta uma vez, ainda que dispare várias etapas automáticas; confirmação separada e nova tentativa contam novamente; espera e etapas automáticas contam zero. Conte o recebimento de transferência quando exigir ação humana separada. Use a mesma unidade, limites e amostras comparáveis no AS-IS e TO-BE, separando casos habituais das exceções e declarando a regra de rateio em lotes.
5. **Prepare a transição operacional e a melhoria contínua.** Modele piloto controlado, procedimento operacional padrão (SOP) conciso, indicadores (lead time, tempo de fila, taxa de retrabalho/acerto de primeira, volume de exceções) e critérios de revisão. Quando houver candidatos legítimos à automação após a simplificação, encaminhe a arquitetura técnica para `enterprise-automation-design`.

## Evidência de aceite

Separe tempo de trabalho, fila e duração total (lead time). Acrescente coortes de exceção, pontos de controle proporcionais e transições com responsabilidade explícita.

## Deliverables

Entregue o diagnóstico AS-IS, fluxo futuro TO-BE, matriz de responsabilidades e controles, procedimento operacional (SOP), convenção de toques quando utilizada, candidatos simplificados para eventual automação e plano de piloto e indicadores. Para protocolo operacional de entrega, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação
- **Use para:** mapear fluxos AS-IS/TO-BE, diagnosticar gargalos/retrabalho, definir controles/exceções e redigir procedimentos operacionais.
- **Não use para:** decidir entre RPA, low-code, API ou IA e desenhar arquitetura de automação (`enterprise-automation-design`), conduzir gestão de mudança organizacional/ADKAR (`organizational-change-management`) ou operar service desk ITIL (`it-service-management`).
