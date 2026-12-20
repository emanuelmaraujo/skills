# Metodologia de Aprendizado Contínuo da Biblioteca de Skills (V3.1)

Este guia estabelece o fluxo controlado para transformar falhas reais, aprendizados operacionais e descobertas de projetos (`learning-os`, `learning-os-web`, `pdv`/`pdv-saas`/Tilinto, `Torvya`, `Prumo`, `portifolio`, `market-evidence-desk` e futuros projetos) em evoluções verificadas da biblioteca `D:\Dev\skills` — **sem jamais permitir alterações automáticas não validadas nas skills canônicas**.

---

## Princípio Central: Ledger de Triagem ≠ Memória Automática

O livro-razão [`docs/learnings/ledger.jsonl`](learnings/ledger.jsonl) é um **índice auditável de hipóteses e lições**, gerenciado por [`scripts/learnings.py`](../scripts/learnings.py).
- **Nunca** é injetado automaticamente em sessões.
- **Nunca** sobrescreve `SKILL.md` ou `references/*.md` automaticamente.
- Toda lição nasce com escopo estreito (`scope.projects: ["learning-os-web"]`, nunca `["all"]`) e status `proposed`.

---

## Fluxo Obrigatório em 5 Portões (`learnings.py promotion-gate`)

```
[1. Diagnóstico] -> [2. Proposta] -> [3. Experimento] -> [4. Revisão Independente] -> [5. Aprovação Humana & PR]
```

| Portão | O que acontece | Ferramenta / Artefato | Regra de Bloqueio |
| --- | --- | --- | --- |
| **1. Diagnóstico** | Registrar o incidente real com proveniência (sessão, commit, log ou evidência), sintomas observáveis e escopo exato do projeto de origem. | `python scripts/learnings.py propose ...` | Bloqueia se faltar `provenance`, `evidence` ou `scope.projects` específico (nunca `all` em `proposed`). |
| **2. Proposta** | Formular uma tese enxuta (≤ 80 palavras), decidir se pertence a uma `reference/` sob demanda, ajuste de `SKILL.md`, workflow declarativo ou caso de eval — e declarar limitações. | Campo `claim`, `scope.skills`, `limitations`, `review_by` | Bloqueia claims > 80 palavras, skills inexistentes ou ausência de limitações. |
| **3. Experimento / Validação** | Validar a hipótese em fixture sintética isolada (sem dados reais de clientes) usando o tipo adequado ao domínio (`automated-test`, `adversarial-test`, `measurement`, `blind-visual-review`, `case-study`). Comparar baseline vs. candidato com `evals/efficiency.py` e `evals/quality_rubric.py`. | `evals/run_agents.py`, `evals/efficiency.py`, `evals/quality_rubric.py` | Bloqueia promoção se `validation.kind` ou `validation.result` estiver vazio. `n=1` permanece observação. |
| **4. Revisão Independente** | Um revisor que **não** escreveu a alteração (`independent-reviewer`, `visual-critic`, `security-auditor` ou `forensic-evidence-reviewer`) audita o diff da skill/referência contra regressão de ativação (`lint-activation`), orçamento de listagem e sobreposição. | Campo `review_evidence` + parecer do agente revisor | Autor da proposta nunca aprova a própria promoção. |
| **5. Aprovação Humana & Promoção** | O operador aprova o PR na branch dedicada. Só então a skill canônica é atualizada, `status` muda para `promoted`, `approved_by` e `promoted_to` recebem a referência do PR/commit e a regressão é fixada em `tests/` ou `evals/`. | `approved_by`, `promoted_to`, PR revisado | Sem aprovação humana explícita, o aprendizado permanece `proposed` ou `validated` no ledger. |

---

## Comandos Práticos

```powershell
# 1. Registrar aprendizado de um projeto real (somente status=proposed; não toca em SKILL.md):
python scripts/learnings.py propose `
  --id lrn-2026-12-20-exemplo-pdv `
  --title "Resumo curto da falha" `
  --kind pitfall --project pdv-saas --skill premium-dashboard-builder `
  --claim "Descrição objetiva da causa e correção em até 80 palavras." `
  --source-type incident --ref "pdv-saas commit abc123" `
  --evidence-summary "Observado em 390px no fluxo de comanda" --n 1 `
  --validation-method "Fixture sintética em wf-mobile-pos-synthetic" `
  --limitations "n=1 em um projeto" --review-by 2027-03-20

# 2. Verificar se uma lição já cumpriu os 5 portões antes de editar uma skill canônica:
python scripts/learnings.py promotion-gate lrn-2026-12-20-exemplo-pdv

# 3. Consultar lições validadas sob demanda antes de iniciar uma tarefa difícil:
python scripts/learnings.py find --skill backend-service-engineering --usable --brief

# 4. Validar integridade e vencimentos (review_by) do ledger em CI:
python scripts/learnings.py check
```

## Critérios de Rejeição ou Expiração

Uma lição deve ir para `rejected` (preservada no ledger para evitar retrabalho futuro, como `lrn-2026-12-07-greatest-null-postgres`), `superseded` ou `expired` quando:
- O experimento desmentir a hipótese ou mostrar regressão de eficiência/ativação sem ganho de qualidade;
- Uma nova versão de plataforma/framework tornar a regra obsoleta (sinalizada automaticamente por `review_by` vencido em `learnings.py check`);
- A regra for específica de um único projeto privado (deve ficar no `AGENTS.md` daquele projeto, nunca na skill canônica).
