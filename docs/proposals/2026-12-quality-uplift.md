# Aprimoramento de qualidade das skills e agentes: estado

Arquivo de retomada. Quem continuar este trabalho começa por aqui.

**Escopo:** exceção com começo e fim, aprovada em 2026-12-16. Quando a Fase 7 terminar, volta a valer a regra de 2026-12-12: melhorar skills a partir de dificuldades em entregas reais.

**Objetivo:** skills que o agente escolhe na hora certa, segue sem ambiguidade e que mudam o resultado, com evidência. Biblioteca generalista: nenhum passo depende de produto, fornecedor, setor ou país.

**Prioridade:** 1) segurança da informação, governança e IA; 2) gestão de TI; 3) negócios; 4) design; 5) demais grupos, só correções transversais.

## Fases

| Fase | Conteúdo | Branch | Estado |
| --- | --- | --- | --- |
| 0 | Diagnóstico e plano | nenhuma | Aprovada em 2026-12-16, com ajustes |
| 1 | Fundação: guia por família, template, idioma, fronteiras, ferramentas, baseline | `quality/phase1-foundation` | Na main (PRs 42 e 43) |
| 2 | Segurança, governança e IA | `quality/phase2a` | Piloto na main (PR 44). `identity-access-governance` e `ai-governance` ganharam; as outras seguem uma por vez: ver "Resultado" no fim |
| 3 | Gestão de TI | | Pendente |
| 4 | Negócios | | Pendente |
| 5 | Design | | Pendente |
| 6 | Agentes | | Pendente |
| 7 | Fechamento | | Pendente |

Cada fase termina com uma parada para aprovação. Sem push, merge ou publicação sem autorização explícita. Um PR por fase.

## Decisões de 2026-12-16

1. As edições não commitadas de outra sessão ficam em `wip/outra-sessao`, sem alteração, e não servem de base. Quatro arquivos não são tocados até decisão: `backend-service-engineering/SKILL.md`, `backend-service-engineering/references/migration-and-concurrency.md`, `engineering-tdd-implementer/references/evidence-patterns.md` e `secure-coding-baseline/SKILL.md`.
2. Um idioma por grupo, em `library.json`. A resposta segue sempre o idioma do pedido.
3. Evals só no Claude, até US$ 15 na Fase 1 e US$ 40 na Fase 2. Parar e avisar antes de 80% de qualquer teto. Se sobrar margem na Fase 2, uma amostra pequena no Antigravity.
4. Criar `business-continuity-planning` e o agente `grc-auditor`. `it-operations-analyst` fica adiado.
5. A listagem não passa de 19.095 caracteres. Descrição nova ou maior é paga com outras mais curtas.
6. O lint só muda para falso positivo comprovado. Alertas se corrigem na descrição.
7. Agente corporativo com n de 2 a 3: arquivar só se não houver diferença de permissão ou independência **e** não houver ganho. Empate vira "experimental".

## Decisões da aprovação da Fase 1 (2026-12-16)

- As quatro edições da outra sessão foram aceitas e seguem em PR próprio (`docs/session-learnings`), com os nomes de campo de plataforma numa referência.
- `social-growth` em português. As 12 traduções ficam na Fase 5; `backup-recovery-assurance` entra com a skill de continuidade.
- Lint: só conta como fronteira o contexto de exclusão ("not for", "for X, use Y", "not as"). "use <skill>" sozinho não conta.
- Ordem da Fase 2: edições oficiais; piloto de 2 skills com tarefas ocultas, e parada; 2a = restante de infosec e `business-continuity-planning`, e parada; 2b = IA e appsec. Incluir fixtures nos casos de ativação que falham por workspace vazio.

## Plano por item

- **Reescrever (Fase 2):** as 8 de `infosec`; `ai-governance`, `ai-agent-hardening`, `ai-evaluation`, `ai-solution-design`; `vulnerability-triage-remediation`, `devsecops-pipeline-hardening`, `pentest-governance-remediation`.
- **Ajustar:** `secure-coding-baseline` (bloqueada pela decisão 1), `threat-modeling`, `api-security-review`, `security-audit`; as 5 de gestão de TI; `business-model-design`, `business-opportunity-discovery`, `market-competitive-research`, `project-initiation`; `product-art-direction`, `design-system-architect`, `brand-identity-system`.
- **Não criar:** políticas e conscientização entram em `cybersecurity-baseline`; segmentação de rede, em `system-hardening`; capacidade e disponibilidade, em `it-service-management`.
- **Agentes:** brief obrigatório no `visual-critic`.

## Pendências abertas pela Fase 1

- Doze skills ainda não estão no idioma do grupo (Fase 5). `skills.py lint-activation` mostra a lista.
- Três referências que nenhum link alcança: `logo-design` e `logo-animation` (`evaluation-cases.md`) e `agent-skill-quality-engineer` (`tool-intelligence.md`). Tratar na Fase 5.
- O guia ainda é a primeira instrução nas skills de segurança, IA, SEO, engenharia e parte da web. As da Fase 2 mudam na reescrita. As outras, na passada transversal da Fase 5.
- `business-continuity-planning` precisa caber no teto da listagem.

## Evidência

- [Fase 1](../evidence/2026-12-16-quality-phase1.md)

## Phase 2 state (2026-12-16)

- Branch `quality/phase2-pilot`, local, not pushed. Pilot of two skills done; **stopped for approval before scaling**.
- Result and limits: [pilot evidence](../evidence/2026-12-16-quality-phase2-pilot.md). Editions: [framework-editions](../framework-editions.md).
- Pilot approved with adjustments on 2026-12-16. **2a starts only after the user merges PRs #42 and #43, from the updated main.** Stop at the end of 2a.

### Protocol for 2a

- Pattern: everything that decides the result stays in the body; at most two short references.
- Arms: "no skill" and "new". "Old" only where the old skill had content of its own; none of the four priority skills does.
- One tuning task and one holdout per skill, two runs per cell. A third run only when the difference is within noise.
- **Worse** means a mean drop above 1 criterion and a drop in at least 2 of the 3 runs. A run counts as a drop when it scores below the mean without the skill. Anything smaller is noise and does not block.
- Holdouts must score below about 80% without the skill; harden them before use.
- Checks are frozen before the first run. A later change needs a recorded reason and rescoring of every arm.
- The vulnerability tasks are only an alarm for regressions, never evidence of gain.
- Priority if the budget is short: `cybersecurity-baseline`, `identity-access-governance`, `security-incident-response`, `business-continuity-planning`. The rest waits.
- The pull request carries the official link and the date checked for BOD 26-04, COBIT 7, ITIL 5, OWASP LLM and the AI Act.

## Retomada (2026-12-17, 03:00)

Branch `quality/phase2a`. **Nada dela entrou na main.** O limite de uso da conta cortou as medições às 23:14 de 16/12: 79 de 120 rodadas não terminaram. Números: [medição parcial](../evidence/2026-12-16-quality-phase2.md).

| Skill | Escrita | Revisão independente | Medição |
| --- | --- | --- | --- |
| `ai-agent-hardening` | sim | sim | completa; empate, reserva fácil demais (90%) |
| `identity-access-governance` | sim | sim | reserva completa (+2); falta o ajuste com a skill |
| `security-incident-response` | sim | sim | falta o braço com a skill; reserva em 83% |
| `business-continuity-planning` (nova) | sim | sim | falta o braço com a skill; reserva em 85% |
| `ai-governance` | sim | sim | falta o braço com a skill |
| `cybersecurity-baseline`, `devsecops-pipeline-hardening`, `ai-evaluation`, `ai-solution-design`, `pentest-governance-remediation` | sim | sim | refazer os dois braços |
| `security-control-assurance` | sim | sim | tarefas prontas, não rodadas |
| `third-party-security-assessment` | sim | **não** (revisor cortado) | tarefas escritas, autoteste não confirmado |
| `system-hardening`, `data-protection-engineering` | não | | |
| `backup-recovery-assurance`, `secure-coding-baseline`, `threat-modeling`, `api-security-review`, `security-audit` | não | | |

### Decisões

- Nenhum merge: nenhuma skill tem as duas tarefas completas e uma reserva válida. `ai-agent-hardening` empata e a reserva não separa os braços, então fica a versão anterior até haver reserva mais difícil.
- Rodada cortada pelo provedor não é nota. O executor marca `blocked-api` e a tira da média.
- Nenhum eval depois da meia-noite: a liberação de uso valia até 00:00.

### Próximo passo

1. Completar `identity-access-governance`: só `exec-access-a` com a skill, 3 rodadas.
2. Braço com a skill de `ai-governance`, que tem reserva válida (73%).
3. Reservas mais difíceis para `ai-agent-hardening`, `security-incident-response` e `business-continuity-planning`: material com ruído, itens que parecem problema e não são, fontes contraditórias e efeitos de uma ação sobre outra. O modelo já acha tudo o que está escrito nos arquivos.
4. Os dois braços das cinco skills sem dado. Depois `security-control-assurance` e, após a revisão, `third-party-security-assessment`.
5. Rodar uma ou duas skills por vez. Dez ao mesmo tempo esgotaram o limite e perderam dois terços das rodadas.

Comando por braço, repetindo `--condition with` para a skill nova:

`python evals/run_agents.py --suite evals/execution.json --runner claude --model sonnet --repeat 3 --parallel 6 --condition without --label access-base --case exec-access-a --case exec-access-b --out <pasta fora do repositório>`

### Antes de qualquer merge desta branch

- `business-continuity-planning` leva a listagem a 19.321 caracteres, 226 acima do teto, e tem 0,37 de sobreposição com `backup-recovery-assurance`. Tirar "e continuidade de serviço" da descrição de backup resolve parte. Faltam também os casos de ativação e o catálogo do README.
- Skill que não passar volta para a versão da main; as tarefas e a evidência ficam.
- O PR leva os links oficiais com a data de consulta: BOD 26-04, COBIT 7, ITIL 5, OWASP LLM e AI Act.

## Regra de decisão (2026-12-17, registrada antes das rodadas)

Nove rodadas aprovadas, em sequência, uma skill por vez: `exec-access-a` com a skill (3), depois `exec-aigov-a` e `exec-aigov-b` com a skill (6). As notas sem skill são as já medidas, com as checagens congeladas: access 12,3 (ajuste) e 12,0 (reserva); aigov 11,0 (ajuste) e 11,7 (reserva). Da access, a reserva com a skill também já está medida: 14,0.

- **Ganho:** nova acima de sem skill por mais de 1 critério de média na reserva, sem piora no ajuste. Piora é a já definida: queda média maior que 1 critério e queda em pelo menos 2 das 3 rodadas.
- **As duas ganham:** merge das duas (CI verde; a revisão já foi feita) e proposta da próxima skill, uma por vez.
- **As duas empatam:** encerrar as reescritas em massa. Volta a regra de corrigir skill só a partir de falha em entrega real.
- **Resultado misto ou piora:** não coberto pela regra aprovada. Nenhum merge; o Emanuel decide.
- **Limite de uso (429):** parar, registrar e avisar, sem nova tentativa.
- As outras 10 skills escritas ficam nesta branch, sem merge e sem apagar.

## Resultado (2026-12-17)

As nove rodadas terminaram, sem 429. [Números e limites](../evidence/2026-12-16-quality-phase2.md).

| Skill | Ajuste | Reserva | Veredito |
| --- | --- | --- | --- |
| `identity-access-governance` | 12,3 → 12,7 | 12,0 → 14,0 | Ganho |
| `ai-governance` | 11,0 → 10,7 | 11,7 → 13,7 | Ganho |

As duas ganharam, então vão para a main por PR próprio, com as tarefas. As outras 10 ficam na branch `quality/phase2a`. Esta seção substitui o "Próximo passo" da Retomada.

**Próxima proposta, à espera de aprovação:** `cybersecurity-baseline`. É a primeira da prioridade 2a sem dado, já está escrita e revisada. São 6 rodadas sem a skill primeiro; se a reserva passar de 80%, endurecer antes de gastar as 6 com a skill.

## Autorização permanente para o resto da Fase 2 (2026-12-17)

Substitui a espera por aprovação a cada skill. Vale para as skills já escritas nesta branch, uma por vez, em sequência.

- **Ordem:** `cybersecurity-baseline`, `security-incident-response`, `business-continuity-planning`, `ai-agent-hardening`, `devsecops-pipeline-hardening`, `ai-evaluation`, `ai-solution-design`, `pentest-governance-remediation`, `security-control-assurance`, `third-party-security-assessment`.
- **Formato:** 6 rodadas sem a skill. Reserva acima de 80%: endurecer uma vez; se continuar acima, "não medível" e segue a próxima. Depois 6 rodadas com a skill e a regra de decisão já registrada.
- **Teto:** US$ 4 por skill e US$ 20 no total, contados pelas rodadas de medição.
- **Ganho:** PR, CI verde, revisão independente e merge. **Empate ou piora:** fica na branch, registrado, sem nova iteração.
- **Parar e avisar:** 429, teto total, ou merge que afete as skills instaladas.

Escolhas de execução, feitas antes das rodadas: a reserva roda antes do ajuste em cada braço, para ver a saturação cedo. Rodada completa já medida com a mesma checagem congelada é reaproveitada. Skill que bater no teto de US$ 4 sem terminar fica "incompleta", na branch, e a próxima começa.

### Resultado da rodada (2026-12-17)

Encerrada com US$ 18,78 de US$ 20. Nenhum ganho, nenhum PR, nada novo na main.

- **Sem ganho:** `cybersecurity-baseline` (+0,33), `ai-evaluation` (+0,67), `pentest-governance-remediation` (-2,0; +0,67 corrigindo um defeito da checagem).
- **Não medíveis** (acima de 80% sem a skill, mesmo após endurecer): `security-incident-response`, `business-continuity-planning`, `ai-agent-hardening`, `devsecops-pipeline-hardening`.
- **Incompleta:** `ai-solution-design`, teto de US$ 4.
- **Não medidas:** `security-control-assurance` e `third-party-security-assessment`. A segunda ainda não teve revisão independente.

Mudança feita durante a rodada: a tarefa de ajuste é pulada quando a reserva não mostra ganho, porque não muda a decisão. Detalhes, defeitos de checagem e limites em `docs/evidence/2026-12-16-quality-phase2.md`.

A autorização se esgotou com esta rodada. Nova medição precisa de novo aval.
