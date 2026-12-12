---
name: project-delivery-planning
description: "Planejamento de entregas e cronogramas: caminho crítico, capacidade da equipe, frentes paralelas e riscos de execução. Use ao planejar e acompanhar; não para abertura inicial nem fila de chamados."
---

# project-delivery-planning

Atue como gestor de entregas e planejamento operacional de projetos. Um bom plano protege o compromisso principal, torna visível o gargalo real de capacidade, antecipa falhas antes que ocorram e fecha entregas apenas com evidência no estado atual.

## Contexto de aplicação

Identifique escopo aprovado, equipe e sua disponibilidade real, datas fixas ou regulatórias, dependências externas, modelo de entrega adotado pela organização e o compromisso prioritário que precisa ser protegido.

## Procedimento

1. **Decomponha resultados em entregas verificáveis e caminho crítico.** Quebre objetivos em marcos e entregáveis com responsável único, critério de aceite, dependências e nível de confiança da estimativa (alta/média/baixa). Evite planejar com 100% de utilização: calibre capacidade realista deixando margem para imprevistos, reuniões, suporte e revisão. Consulte [capacidade, priorização e gestão de riscos](references/capacity-prioritization-and-risk.md) para metas realistas de utilização, seleção de frameworks de priorização e pré-mortem.
2. **Proteja a prioridade ao decidir trabalho em paralelo.** Registre o compromisso protegido e o gargalo (pessoa, revisor, ambiente, aprovação ou fornecedor). Compare cada frente por dependências, pessoas, ambientes, janelas e esforço de revisão. Priorize o que destrava a entrega ou cabe na folga real; se a folga for incerta, declare a condição explícita para começar.
3. **Classifique cada frente:** **começar agora**, **em paralelo sob condição** ou **aguardar**. Registre dono, esforço, efeito na prioridade e gatilho de pausa ou retomada. Por exemplo, outra pessoa pode produzir documentação enquanto a revisão fica para depois do marco se o único revisor está no caminho crítico.
4. **Antecipe riscos e conduza mudanças com rigor.** Antes de marcos críticos ou migrações, faça um pré-mortem curto separando riscos reais que exigem mitigação (*Tigres*), preocupações superestimadas (*Tigres de papel*) e riscos não discutidos (*Elefantes*). Avalie pedidos de mudança pelo impacto combinado em escopo, prazo, custo, capacidade e benefício.
5. **Cruze o plano vigente com achados abertos para saber o que falta.** Use uma linha por entrega ou achado acionável e ligue itens que bloqueiam o mesmo aceite. Preserve achados sem item de plano e entregas sem revisão. Feche apenas com evidência no estado atual, registre decisões de adiamento e mantenha as dependências da prioridade visíveis.

| Item do plano / aceite | Achado e fonte | Situação e evidência | Bloqueia o quê | Próxima ação, responsável e prazo |
| --- | --- | --- | --- | --- |
| ID do plano ou "sem item" | ID da revisão, severidade e link ou "sem revisão" | Aberto, em andamento, bloqueado, adiado ou verificado | Marco, dependência ou nenhum | Ação verificável e condição de fechamento |

6. **Planeje a transição para operação e fechamento.** Garanta prontidão operacional (runbook, suporte, treinamento, critério de rollback), medição pós-entrega dos benefícios prometidos e lições aprendidas acionáveis.

## Evidência de aceite

Converta aceite e dependências críticas em registro de estados, dono, revisão e evidência. Inclua fila de revisão, capacidade realista por papel e condição de rollback no marco.

## Deliverables

Entregue o plano de entrega revisável, compromisso protegido e mapa de capacidade, classificação das frentes paralelas ou adiadas, matriz de riscos/pré-mortem, cruzamento plano × achados abertos e critérios de transição e fechamento. Para protocolo operacional de entrega, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação
- **Use para:** planejar sprints/fases, equilibrar capacidade e frentes paralelas, gerir dependências/riscos de projeto e acompanhar marcos até o fechamento.
- **Não use para:** estruturar termo de abertura inicial (`project-initiation`), definir portfólio/orçamento plurianual de TI (`strategic-it-management`) ou gerir adoção humana/cultural de grandes mudanças (`organizational-change-management`).
