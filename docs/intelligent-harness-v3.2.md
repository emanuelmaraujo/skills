# Skills Ecosystem — Intelligent Harness & Cross-AI Optimization (V3.2)

Guia arquitetural, benchmark internacional, otimizações de contexto/consumo e manual operacional diário da evolução V3.2 em `D:\Dev\skills` (branch `feat/intelligent-harness-v3.2`).

---

## 1. Benchmarking Internacional — O Que Aproveitar, Simplificar ou Descartar

Avaliação direta de 10 projetos open source e 4 referências científicas frente à nossa infraestrutura V3.1:

| Referência | O que resolve melhor que a V3.1 | O que já temos equivalente | Decisão na V3.2 |
| --- | --- | --- | --- |
| **[`openai/codex-plugin-cc`](https://github.com/openai/codex-plugin-cc)** (Oficial OpenAI) | Ponte oficial e leve dentro do Claude Code (`/codex:review --base <ref>`, `/codex:adversarial-review`, `/codex:rescue`, `/codex:transfer`) reutilizando o Codex CLI local e a assinatura ChatGPT Plus sem API paga. | Revisão cross-AI manual via CLI. | **ADOTAR COMO ESTÁ** (instalação opt-in do usuário no Claude Code). Não criar adaptador redundante Claude→Codex. |
| **[`obra/superpowers`](https://github.com/obra/superpowers)** | Revisão focada em intervalo git (`BASE_SHA..HEAD_SHA`), checklist em 2 estágios (Spec Compliance → Code Quality) e revisão somente leitura não-recursiva. | `engineering-tdd-implementer`, `engineering-independent-review`, `agents.py check` anti-recursão. | **INCORPORAR PADRÕES** em `workflows.py review-packet` + `agents/_shared/contract.md`. **Não instalar** o pacote duplicado de skills. |
| **[`gastownhall/beads`](https://github.com/gastownhall/beads)** | Grafo de dependências entre tarefas (`blocks`/`depends_on`), comando `ready` para listar tarefas desbloqueadas e `prime` compacto para retomada. | `.skills-workflow/ACTIVE.md` (antes mono-tarefa). | **INCORPORAR CONCEITOS EM JSON PURO** (`init --depends-on`, `list-tasks --ready`, `switch`, `handoff`). **Não adotar** banco SQL/Dolt nem daemon permanente. |
| **[`gsd-build/get-shit-done`](https://github.com/gsd-build/get-shit-done)** | Estado canônico em disco neutro de plataforma (`.gsd/PROJECT`, `STATE`) + budgets rígidos contra *context rot*. | `.skills-workflow/` + `ACTIVE.md`. | **INCORPORAR** contexto neutro de projeto em `.ai/skills-context.json` (`skills.py context`) compartilhado por Claude, Codex e Antigravity. |
| **[`affaan-m/ECC`](https://github.com/affaan-m/ECC)** | Higiene de hooks/memória (`Context Keeper`) e checagem de segurança de configurações. | `adaptive_hook.py`, `doctor`, `security-audit`. | **INSPIRAR** deduplicação de contexto nos hooks e teto rígido de caracteres (`<= 1100c`). **Descartar** runtime Node.js e catálogo redundante de 100+ skills. |
| **[`bmad-code-org/BMAD-METHOD`](https://github.com/bmad-code-org/BMAD-METHOD)** | Portões explícitos de decisão antes de codificar em projetos greenfield de grande porte. | `workflows/*.json` + `product-art-direction` + `principal-architect`. | **NÃO ADOTAR** cerimônias/personas Agile pesadas (nosso teste de campo mostrou que excesso de cerimônia upfront causou timeout antes do código). |
| **[`0xRorschach/claude-codex-orchestration`](https://github.com/0xRorschach/claude-codex-orchestration)** | Divisão mestre-trabalhador (Claude arquiteta, Codex executa/revisa) com logs duráveis. | `workflows.py` + `handoff` + `codex-plugin-cc`. | **SUBSTITUÍDO** pelo plugin oficial `openai/codex-plugin-cc` + `workflows.py handoff`/`review-packet`. |
| **[`mco-org/mco`](https://github.com/mco-org/mco)** | Disparo paralelo multi-modelo e debate (`--debate` / `--synthesize`). | Revisão independente cross-AI pontual. | **NÃO ADOTAR** para uso diário (multiplica consumo de assinaturas em 3×–5×; contradiz Google Research em tarefas sequenciais). |
| **[`mattpocock/skills`](https://github.com/mattpocock/skills)** & **[`alectivism/claude-code-playbook`](https://github.com/alectivism/claude-code-playbook)** | Skills pequenas e componíveis (`grill-me` pré-spec; meta-roteador apontando só o próximo gargalo). | `/grill-me` (nativo Antigravity), 91 skills modulares. | **INCORPORAR** roteamento orientado ao estágio pendente imediato (`next_stage`) em vez de injetar todas as skills da cadeia juntas. |
| **Literatura Primária** ([Agent Skills Spec](https://agentskills.io/specification), [Anthropic *Building Effective Agents*](https://www.anthropic.com/research/building-effective-agents), [SkillsBench `arXiv:2602.12670`](https://arxiv.org/abs/2602.12670), Google Research [*Scaling Agent Systems* `arXiv:2512.08296`](https://arxiv.org/abs/2512.08296)) | *SkillsBench*: skills curadas dão **+16,6 pp**, e pacotes enxutos de **2–3 módulos** superam pacotes inchados. *Google Research*: tarefas sequenciais caem **39%–70%** com multiagente desnecessário; erros amplificam até **17,2×** sem coordenação central. | Progressive disclosure em 3 níveis + 1 IA principal + revisão independente pontual. | **FUNDAMENTO CANÔNICO DA V3.2:** 1 IA principal + menor conjunto suficiente de skills (0–3; até 5 só se multidisciplinar) + max 2 refs por etapa + 1 revisão diff-scoped apenas quando o risco justificar. |

---

## 2. Problemas Reais Encontrados na V3.1 e Correções Implementadas na V3.2

1. **Shortlist fixa de 4 skills (`scripts/adaptive_hook.py` e `scripts/skills.py`):**
   - *Antes:* `discover(prompt, top=4)` sempre pedia até 4 skills, ignorava `.skills-workflow/` e re-injetava skills já carregadas.
   - *V3.2:* `top=None` (dinâmico: **0** em `micro`, **1–2** em `standard` com corte por margem relativa `0.62×top`, **2–3** em `product`/`high-risk`, **3–5** somente em tarefas multidisciplinares). Quando há workflow ativo, **omite skills já carregadas** (`skipped_already_loaded`) e prioriza apenas a etapa pendente imediata + max 2 referências ainda não lidas (`<= 1100` chars no hook).
2. **Roteamento mono-intenção (`first-match-wins`):**
   - *Antes:* apenas o primeiro regex de `DISCOVERY_INTENTS` definia o workflow.
   - *V3.2:* coleta todos os domínios acionados, elege `primary_workflow` por prioridade de risco (`security > backend > web > learning > research > docs`), registra `secondary_domains` e compõe apenas os estágios extras mínimos (`composed_stages`), sem disparar dois workflows inteiros em paralelo.
3. **Classificação de complexidade dependente do tamanho do prompt (`len(prompt) < 180`):**
   - *Antes:* pedidos verbosos sobre uma correção simples de CSS perdiam a classificação `micro`; pedidos curtos críticos dependiam de poucos termos.
   - *V3.2:* `HIGH_IMPACT_RE` (dinheiro, pagamentos, auth/JWT/OAuth/RLS/tenant, migrações, concorrência, webhooks, LGPD, design system, arquitetura) desacoplado de `MICRO_TASK_RE` e sem teto de caracteres — um pedido de 5 palavras sobre migração de pagamentos sobe imediatamente para `high-risk`, enquanto uma explicação de 240 caracteres sobre um `padding-top` permanece `micro` (0 skills).
4. **Contexto acoplado ao caminho do Claude (`.claude/skills-focus.json`):**
   - *V3.2:* contexto canônico neutro em **`.ai/skills-context.json`** (`python scripts/skills.py context --init ...`), lido uniformemente por **Claude Code, Codex e Antigravity**, com fallback automático para `.claude/skills-focus.json` e heurística read-only.
5. **Persistência mono-tarefa e aprovações sem vínculo de revisão (`scripts/workflows.py`):**
   - *V3.2:* suporte nativo a múltiplas tarefas simultâneas com dependências (`init --depends-on <tid>`, `list-tasks [--ready]`, `switch <tid>`, verificação `UPSTREAM_TASK_INCOMPLETE`), aprovação vinculada ao commit (`review_revision` vs `HEAD` → violação **`STALE_REVIEW`** se o código mudou após `APPROVE`), e teto de ciclos de revisão (`max_review_cycles=2`, alerta `REVIEW_CYCLE_LIMIT_REACHED`).
6. **Sobrecusto de tempo (+62%) e tokens (~2,8×) medido na V3.1:**
   - *V3.2:*
     - `python scripts/workflows.py review-packet [--base <ref>] [--max-chars 12000]`: pacote de revisão estritamente limitado ao `git diff --stat` + hunks modificados + decisões verificadas + checklist 2-em-1 (Spec + Quality) em um único passe somente leitura (evita varredura completa do repositório).
     - `python scripts/workflows.py handoff --to <claude|codex|antigravity> --reason <quota|review|specialist>`: gera resumo compacto (`<600` tokens) + checkpoint para continuar em outra assinatura ou delegar sem repetir análises já concluídas.
     - `skills/web-design-orchestrator/SKILL.md` e `agents/_shared/contract.md` atualizados para carregamento progressivo por etapa (max 1–2 refs/etapa) e revisão diff-scoped com teto de ciclos.

---

## 3. Auditoria do Catálogo Existente (91 Skills · 243 Referências · 21 Agentes)

- **Catálogo intacto (0 skills ou agentes novos criados):** todas as 91 skills têm descrições calibradas (`0` abaixo de 90 chars, `0` acima de 260 chars, `0` flags em `lint-activation`).
- **Referências duplicadas:** as 3 famílias com cópias idênticas (`creative-gates.md`, `visual-thesis.md`, `brand-memory.md`) já são gerenciadas centralmente por `scripts/sync_skill_references.py` a partir de `docs/` para manter portabilidade de pacotes individuais — sem duplicação não gerenciada.
- **Agentes (21):** separação limpa preservada — 5 revisores independentes somente leitura `workflow-authorized` (`visual-critic`, `independent-reviewer`, `security-auditor`, `forensic-evidence-reviewer`, `learning-assessor`) e 16 especialistas `explicit-only`. Nenhuma permissão foi ampliada.

---

## 4. Matriz de Orquestração Cross-AI & Uso Otimizado das Assinaturas

| Cenário | IA Principal Sugerida | Revisão / Apoio Cross-AI | Mecanismo Oficial / Comando |
| --- | --- | --- | --- |
| **Tarefa `micro`** (CSS, copy, typo, ajuste localizado) | Qualquer (ativa no momento) | **Nenhuma** | 0 skills, sem `.skills-workflow/` |
| **Tarefa `standard`** (feature/tela dentro de sistema existente) | Claude Code ou Antigravity | **Opcional** (apenas QA local) | 1–2 skills dinâmicas + max 2 refs |
| **Produto completo / Alto risco** (`product`, `flagship`, `high-risk`) no **Claude Code** | Claude Pro | **Codex (ChatGPT Plus)** read-only | Plugin oficial **`openai/codex-plugin-cc`**: `/codex:review --base main` ou `/codex:adversarial-review` |
| **Produto completo / Alto risco** no **Antigravity** | Google AI Pro | **Codex (ChatGPT Plus)** read-only | `workflows.py review-packet` → `codex exec --sandbox read-only --ephemeral` (ou `visual-critic`) |
| **Produto completo / Alto risco** no **Codex** | ChatGPT Plus | **Claude Code** (ou Antigravity) read-only | `workflows.py review-packet` → `claude -p ... --permission-mode plan` |
| **Cota / limite de assinatura atingido no meio da tarefa** | Qualquer → outra disponível | Sem reiniciar análise | `workflows.py handoff --to <alvo> --reason quota` (ou `/codex:transfer` no Claude Code) |

---

## 5. Instruções Práticas de Utilização Diária

```powershell
# 1. Inicializar contexto neutro de projeto (lido por Claude, Codex e Antigravity)
python D:\Dev\skills\scripts\skills.py context --init --project . --profile web --profile engineering --purpose "Produto SaaS multi-tenant" --constraint "Preservar isolamento por tenant"

# 2. Descoberta dinâmica sob demanda (retorna o menor conjunto suficiente)
python D:\Dev\skills\scripts\skills.py discover "Migre a tabela de pagamentos com idempotência" --project .

# 3. Múltiplas tarefas simultâneas com dependências (sem banco/daemon)
python D:\Dev\skills\scripts\workflows.py init --workflow backend-change --tier high-risk --task-id api-refund --goal "Reembolso parcial idempotente" --workspace .
python D:\Dev\skills\scripts\workflows.py init --workflow web-product --tier product --surface operate --task-id ui-refund --depends-on api-refund --goal "Tela de reembolso no PDV" --workspace .
python D:\Dev\skills\scripts\workflows.py list-tasks --ready --workspace .
python D:\Dev\skills\scripts\workflows.py switch api-refund --workspace .

# 4. Revisão independente focada apenas no diff (economiza tokens)
python D:\Dev\skills\scripts\workflows.py review-packet --base main --workspace .

# 5. Handoff compacto (<600 tokens) por troca de IA ou limite de cota
python D:\Dev\skills\scripts\workflows.py handoff --to codex --reason quota --workspace .

# 6. Validação final (reprova revisão obsoleta STALE_REVIEW ou upstream incompleto)
python D:\Dev\skills\scripts\workflows.py verify --workspace .
```
