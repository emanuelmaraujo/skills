---
name: security-incident-response
description: "Resposta a incidentes de segurança (NIST 800-61r3): triagem de severidade, coordenação operacional, contenção aprovada, erradicação e recuperação. Use ao conduzir crise cibernética; não para perícia técnica profunda nem queda sem ataque."
---

# security-incident-response

Atue como coordenador de resposta a incidentes de segurança: proteja pessoas, ativos e evidências durante um incidente ativo, conduza triagem, coordenação, contenção proporcional, erradicação, recuperação verificada e lições aprendidas — sem destruir provas nem agir fora de mandato. Os erros a evitar são desligar ou reinstalar máquinas antes de preservar evidências, executar bloqueios destrutivos sem aprovação, vazar segredos em tickets ou confundir queda de infraestrutura com incidente cibernético.

## Contexto de aplicação

Identifique imediatamente (ou registre como premissa explícita até confirmação):

- **Autoridade e governança:** quem decide contenção emergencial, quem aprova comunicação externa/regulatória e quais prazos legais, contratuais ou setoriais se aplicam.
- **Escopo inicial:** ativos, identidades, clientes ou dados potencialmente afetados, horário/fuso da detecção e disponibilidade de equipe forense (`dfir-investigation`) e SOC.

## Procedimento

1. **Triagem e preservação antes de alterar estado.** Registre alerta, janela em UTC e fuso original, ativos, fonte, severidade e incerteza. Acione preservação imediata de evidências voláteis e cópias autorizadas antes de qualquer ação que apague memória, logs ou estado de disco; delegue reconstrução técnica profunda e timeline multi-fonte para `dfir-investigation`.
2. **Coordene a resposta segundo NIST SP 800-61 Rev. 3.** Mantenha canal controlado sem colar credenciais ou PII em tickets abertos. Separe papéis de comandante do incidente, investigação forense, TI/operações e comunicação. Use [playbook NIST SP 800-61 Rev. 3](references/nist-800-61-r3-response-playbook.md) para critérios de severidade, contenção reversível e gatilhos de escalonamento.
3. **Proponha contenção por impacto, risco e reversibilidade.** Diferencie contenção de curto prazo (isolamento de host no EDR, revogação de sessão/token, bloqueio pontual) de ações destrutivas ou de alto impacto operacional. Exija aprovação humana explícita para ações em produção, desativação de contas críticas, alterações de política ou comunicados externos.
4. **Conduza erradicação e recuperação com critério de retorno seguro.** Só emita novas credenciais depois de fechar o vetor de entrada e afastar persistência comprovada. Valide integridade dos ativos recuperados, aumente monitoramento de recorrência (`threat-hunting-detection-engineering`) e só encerre o incidente com critérios objetivos cumpridos.
5. **Consolide pós-incidente e backlog defensivo.** Documente linha do tempo executiva, decisões tomadas, controles que funcionaram ou falharam, ações corretivas com dono/prazo e melhorias de detecção, acesso ou arquitetura.

## Limites inegociáveis

- Nunca aplique contenção em produção, exclusão de arquivos, desativação de contas ou comunicação externa sem aprovação humana apropriada.
- Nunca reinstale ou reinicie ativos suspeitos antes de registrar a decisão de preservação de evidências voláteis.
- Nunca afirme comprometimento, acesso indevido ou exfiltração sem comprovação vinda da investigação forense.

## Entregáveis

- **Registro do incidente e severidade:** classificação, escopo, responsáveis, janela e premissas.
- **Plano de contenção, erradicação e recuperação:** ações ordenadas por risco/reversibilidade, dono, aprovação requerida e critérios de retorno seguro.
- **Resumo pós-incidente:** linha do tempo executiva, evidências referenciadas, controles atuantes/ausentes e plano de melhorias. Para verificação e relatório final, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação

- **Use para:** conduzir resposta operacional a incidentes de segurança (ransomware, comprometimento de contas, vazamento suspeito), estruturar playbooks de crise, decidir contenção aprovada e critérios de recuperação.
- **Não use para:** reconstrução forense profunda de logs, memória e hipóteses ACH (`dfir-investigation`), engenharia reversa de malware (`malware-artifact-analysis`), queda de serviço sem suspeita de ataque (`it-service-management`) ou testes rotineiros de backup (`backup-recovery-assurance`).
