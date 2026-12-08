# Práticas de ITSM, Triagem, Mudanças (CAB), RCA e ITAM

Referência sob demanda para `it-service-management`.

## 1. Matriz objetiva de prioridade (Impacto × Urgência)

Substitua "urgente porque o diretor pediu" por critérios verificáveis de negócio:

| Impacto \ Urgência | Alta (operação parada, prazo regulatório/financeiro imediato) | Média (degradação relevante, existe contorno parcial) | Baixa (inconveniente localizado, sem prazo crítico) |
| --- | --- | --- | --- |
| **Alto** (empresa inteira, agência/unidade ou processo crítico parado) | **P1 — Crítico** | **P2 — Alto** | **P3 — Médio** |
| **Médio** (departamento/equipe ou grupo significativo afetado) | **P2 — Alto** | **P3 — Médio** | **P4 — Baixo** |
| **Baixo** (usuário individual com contorno ou impacto restrito) | **P3 — Médio** | **P4 — Baixo** | **P4 — Baixo** |

**Regra de incidente massivo (Major Incident):** quando múltiplos chamados apontam para o mesmo serviço ou sintoma, vincule-os a um incidente-pai, nomeie um coordenador de incidente, centralize atualizações de status em cadência definida (evitando que 50 pessoas liguem para o service desk) e separe a investigação técnica da comunicação ao negócio.

## 2. Gestão de mudanças proporcional ao risco (sem teatro de CAB)

| Tipo de mudança | Critério | Aprovação | Requisitos mínimos |
| --- | --- | --- | --- |
| **Padrão** | Baixo risco, repetitiva, procedimento testado | Pré-aprovada no catálogo | Registro automático e verificação pós-execução |
| **Normal** | Impacto moderado/alto ou alteração não rotineira | Autoridade de mudança / CAB leve proporcional ao risco | Análise de impacto (usuários, sistemas, processos), janela, testes prévios, **plano de rollback testável e gatilho explícito de reversão** |
| **Emergencial** | Necessária para restaurar P1 ou corrigir vulnerabilidade ativa crítica | Aprovação rápida por autoridade de plantão | Registro mínimo imediato + revisão pós-implementação (PIR) obrigatória em até 48–72h |

**Armadilha clássica:** exigir reunião semanal de CAB para toda alteração simples gera filas enormes, estimula "mudanças escondidas" fora do registro e reduz a atenção real sobre mudanças perigosas.

## 3. Gestão de problemas e Análise de Causa Raiz (RCA)

- **Quando abrir um Problema:** após todo P1/P2 relevante, ou quando um mesmo tipo de incidente P3/P4 se repete (análise de Pareto mensal do service desk — frequentemente 5–8 causas respondem por >40% do volume de chamados!).
- **Não pare na culpa humana:** "analista esqueceu de conferir" é sintoma, não causa raiz. Pergunte por que o processo ou sistema permitiu que um esquecimento derrubasse a produção (5 Porquês + Espinha de Peixe / Ishikawa + linha do tempo factual).
- **Separe causa imediata, causa raiz e fatores contribuintes.**
- **Base de Erros Conhecidos (KEDB):** enquanto a correção definitiva não entra, documente sintoma exato, diagnóstico rápido e contorno seguro para o N1 resolver em minutos.

## 4. CMDB enxuta e IT Asset Management (ITAM)

Uma CMDB que tenta cadastrar cada cabo e mouse apodrece em 60 dias. Comece pelo núcleo que gera decisão:
- **Serviços críticos de negócio** → sistemas/aplicações → servidores/nuvem/bancos → fornecedor/contrato → dono técnico e dono de negócio.
- **Ciclo de vida de ativos (ITAM):** solicitação → aquisição → recebimento/etiquetagem → alocação a colaborador/setor → manutenção/licenciamento → **recolhimento no desligamento** → descarte seguro (apagamento certificado de mídia/LGPD).
- **Descoberta contínua:** sempre que possível, alimente inventário via ferramentas de MDM/EDR/AD/nuvem em vez de planilhas manuais.

## 5. Indicadores ITSM e seus guardrails (anti-gaming)

| Métrica primária | O que mede | Guardrail obrigatório contra distorção |
| --- | --- | --- |
| Tempo médio de resolução (MTTR) / Cumprimento de SLA | Agilidade na restauração | **Taxa de reabertura** (impede "fechar rápido" sem resolver) |
| Resolução no 1º contato (FCR) | Eficiência do N1 e da base de conhecimento | **Satisfação do usuário (CSAT)** e amostragem de qualidade |
| Volume de incidentes por categoria | Estabilidade do ambiente | **Percentual de incidentes recorrentes** e ações de Problema concluídas |
| Taxa de sucesso de mudanças | Qualidade do controle de mudanças | **Mudanças não autorizadas / emergenciais** (mostra se o fluxo está burocrático ou falho) |

## 6. Diagnóstico rápido de maturidade operacional

1. **Reativo:** atendimento por telefone/mensagem informal, sem fila estruturada, conhecimento preso na cabeça de 1–2 pessoas.
2. **Registrado:** ferramenta de chamados ativa, mas sem catálogo claro, sem separação incidente/solicitação e sem análise de recorrência.
3. **Padronizado:** matriz P1–P4 respeitada, catálogo e SLAs definidos, controle de mudanças com rollback, KEDB ativa para o N1.
4. **Proativo / Orientado a valor:** monitoramento antecipa falhas antes do usuário abrir chamado, problemas crônicos são eliminados por Pareto, autoatendimento absorve pedidos repetitivos e TI reporta impacto no negócio.
