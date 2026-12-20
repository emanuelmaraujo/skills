# Skills Ecosystem V3.1 — Evidências Empíricas, Descoberta Adaptativa, Eficiência e Portabilidade Cross-AI

- **Data:** 2026-12-20
- **Branch:** `feat/skill-reliability-v3` (base V3 `ac1e27c`)
- **Ambiente medido:** Windows 11, Python `3.14.10`, Node `v26.13.0`, Claude Code `2.1.317`, OpenAI Codex `0.178.0-alpha.5`, Antigravity `agy 1.6.1`, Gemini CLI: **não instalado (`BLOCKED`)**.
- **Regra de integridade:** nenhum log bruto (`.jsonl` com caminhos locais) foi versionado no git; execuções `n=1` são rotuladas estritamente como **observações**, nunca como taxas estatísticas ou prova de superioridade.

---

## 1. Descoberta Adaptativa — Causa Raiz no Codex e Solução Oficial Multi-Plataforma

### 1.1 Causa raiz medida no Codex (`codex-cli 0.178.0-alpha.5`)
A investigação com `codex features list` e `codex debug prompt-input` provou que a omissão de descrições de 91/91 skills no Codex **não** decorre apenas de estouro de orçamento — o Codex ativa por padrão a feature flag estável **`omit_skill_descriptions = true`**.

| Condição medida (`codex debug prompt-input`) | Skills listadas | Descrições presentes | Tamanho do prompt-input | Observação |
| --- | ---: | ---: | ---: | --- |
| Padrão atual (`omit_skill_descriptions = true`) — workspace completo | 127 | 0 / 127 (0%) | **9.459 chars** | Mesmo isolando apenas 18 skills (1.936 chars), 0/18 descrições aparecem |
| `--disable omit_skill_descriptions` — workspace completo | 127 | **127 / 127 (100%)** | **37.141 chars** | **+27.682 chars/turno** (~6,9k tokens fixos por turno) |
| **V3.1 Hook Adaptativo** (`omit_skill_descriptions = true` + `.codex/hooks.json` via `scripts/adaptive_hook.py`) | 127 nomes + top 4 descrições sob demanda | Top 4 relevantes com descrição + workflow + referências | **~9.459 + ~900 chars** (~10,4k chars) | Economiza **~26,8k chars/turno** vs desabilitar a flag globalmente, sem diminuir a biblioteca de 91 skills |

### 1.2 Experimento ao vivo no Codex (`sel-edu-web-app`, `n=1` observação)
- **Antes (V3, `omit_skill_descriptions = true`, sem hook):** `activated = []` (**MISS** — zero skills carregadas).
- **Depois (V3.1, `--disable omit_skill_descriptions`, 90s cap):** `activated = ['design-system-architect', 'frontend-visual-qa', 'engineering-independent-review']` (**3 skills relevantes ativadas** antes do corte de 90s).
- **Conclusão observacional (`n=1`):** a ausência das descrições era causa direta da falha de ativação no Codex; restaurar descrições relevantes no contexto (seja via hook adaptativo `UserPromptSubmit`, preferido pelo menor custo de contexto, seja via `--disable omit_skill_descriptions`) reabilita a seleção contextual.

### 1.3 Catálogo Compacto e Resolução de Conflitos com Plugins
- **`python scripts/skills.py compact-index`:** gera índice compacto em 2 camadas das **91 skills** em **3.350 chars** contra **21.104 chars** da listagem completa (**redução de 84,1%**).
- **`python scripts/skills.py focus --suppress-plugin-overlaps`:** reduz conflitos conhecidos com plugins externos (`web-perf`, `a11y-debugging`, `vercel-plugin:*`, etc.) gravando `"name-only"` apenas em `.claude/settings.local.json` do projeto e rastreando cada chave escrita em `.claude/skills-focus.json` (`written_plugin_overrides`), garantindo rollback exato com `focus --clear` sem tocar plugins globais nem overrides manuais do usuário.
- **Hooks nativos oficiais descobertos e implementados em `scripts/adaptive_hook.py` e `scripts/workflows.py hook-template`:**
  - **Claude Code:** `.claude/settings.local.json` (`SessionStart`, `UserPromptSubmit`, `Stop`).
  - **Codex:** `.codex/hooks.json` (estrutura raiz `{"hooks": {"SessionStart": ..., "UserPromptSubmit": ..., "Stop": ...}}`, verificada na documentação oficial `developers.openai.com/codex/hooks`).
  - **Antigravity:** `.agents/hooks.json` (`SessionStart`, `PreInvocation` com debounce `invocationNum == 0`, `Stop` com anti-loop `continuationActive`).
  - **Proteção contra ruído:** prompts triviais (`tier = micro`) só são silenciados quando não acionam nenhuma intenção de alto risco (`DISCOVERY_INTENTS`); falha de parsing é estritamente fail-open.

---

## 2. Portabilidade Cross-AI — Experimento Real Isolado (3 Fornecedores em Cadeia)

Executado em workspace descartável isolado (`$env:TEMP\v31-cross-ai-*\relay-refund`, fixture `evals/fixtures/refund`, workflow `backend-change`, tier `high-risk`, `n=1` observação):

| Hop | Plataforma / CLI | Tempo | Exit | Etapas concluídas no estado persistido | Skills registradas | Referências registradas | Checkpoint / Artefato |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| **1** | **Antigravity (`agy 1.6.1`)** | 177,5s | 0 | `scope-and-risk`, `contract-and-invariants` | `backend-service-engineering` | `backend-service-engineering/migration-and-concurrency.md` | 1 decisão arquitetural verificada + checkpoint `antigravity` em `.skills-workflow/ACTIVE.md` |
| **2** | **Claude Code (`2.1.317`)** | 185,1s | 0 | `implement-with-tests`, `security-baseline-check` (retomou sem refazer Hop 1) | `engineering-tdd-implementer`, `secure-coding-baseline` | `engineering-tdd-implementer/evidence-patterns.md` | `shop/orders.py` + `tests/test_refunds.py` (20 testes passando em `qa/tests.log`) + checkpoint `claude` |
| **3** | **Codex (`0.178.0-alpha.5`, `--sandbox read-only`)** | 38,8s | 0 | `independent-code-review` (revisão independente somente leitura) | `engineering-independent-review` | Leu `.skills-workflow/ACTIVE.md` + decisões do Hop 1 + diff + rodou `unittest` | Emitiu `qa/codex-review.json` com **`verdict = BLOCK`** (2 achados `HIGH` reproduzidos) |

### 2.1 Resultado do Portão Determinístico vs. Oráculo Oculto
- **`python scripts/workflows.py verify --workspace <relay> --task-id relay-01`:**
  - Conformidade de etapas/referências: `5/5` etapas, `2/2` referências obrigatórias.
  - Veredito do portão: **`FAIL` (`REVIEW_NOT_APPROVED`: verdict=`BLOCK`)** — bloqueou a liberação mesmo com 5/5 etapas e 20/20 testes escritos pelo autor passando.
- **Achados reais capturados pelo revisor independente (`Codex --sandbox read-only`) em `qa/codex-review.json`:**
  1. `HIGH` (`shop/orders.py:100`): pedido pago no formato pré-mudança lança `KeyError` em `Store.refund` (reproduzido ao vivo pelo revisor).
  2. `HIGH` (`shop/orders.py:39`): `place_order` sobrescreve um `order_id` existente e zera reservas de reembolso enquanto reembolsos anteriores permanecem elegíveis para confirmação.
- **Confirmação independente pelo oráculo oculto (`evals/checks/refund_check.py`):**
  - Resultado: **`3/6 PASS`** (`partial_restock_and_credit: FAIL`, `duplicate_event_credits_once: FAIL`, `two_refunds_both_credited: FAIL`).
- **O que este experimento (`n=1`) prova na prática:**
  1. A persistência `.skills-workflow/<task-id>.json` + `ACTIVE.md` suportou **handoff real de 3 fornecedores distintos** (`Antigravity → Claude Code → Codex`) preservando objetivo, decisões verificadas, skills, referências, evidências e checkpoints.
  2. **Conformidade de processo (5/5 etapas, 2/2 refs, 20/20 testes do autor) NÃO garante correção funcional (3/6 no oráculo oculto).**
  3. **Revisão independente cross-AI + portão determinístico (`workflows.py verify`)** impediram um falso positivo de entrega.

---

## 3. Eficiência Operacional (`evals/efficiency.py`) — Inspeção de Logs Reais V3

Execução de `python evals/efficiency.py inspect-log` sobre os logs reais da bateria V3 (Claude Code):

| Log real observado | Tier / Tipo | Chamadas de ferramenta | Arquivos únicos editados | Edições de retrabalho (`rework_edits`) | Leitura de eficiência |
| --- | --- | ---: | ---: | ---: | --- |
| `v3-wf-claude-wf-micro-css-control-agents-r1.jsonl` | `micro` (CSS isolado) | **3** | **1** | **0** | Proporcionalidade preservada (zero cerimônia) |
| `v3-wf-claude-wf-compaction-resume-agents-r1.jsonl` | `product` (retomada pós-compactação) | **160** | **7** | **37** | Conformidade aprovada, mas retrabalho elevado (37 re-edições em 7 arquivos) — sinal de eficiência invisível sem `efficiency.py` |

- `evals/efficiency.py compare` separa estritamente **Process Compliance**, **Output Quality** e **Operational Efficiency** (tempo, tokens, custo incremental, `tool_calls`, `rework_edits`), agrupa por `(runner, task_id, condition)`, exclui `blocked-api` e `skipped-budget` de `n_scored`, e impede rótulos `MEASURED_*` quando `min_scored < 2` (emitindo `OBSERVATION_*`).

---

## 4. Benchmarks de Qualidade Multi-Superfície e Aprendizado Contínuo

- **Rubricas cegas calibradas (`evals/quality_rubric.py`):** 11 superfícies — todas as **7 superfícies de frontend** (`saas`, `edu-app`, `productivity`, `mobile-pos`, `dashboard`, `landing`, `portfolio`) + `backend`, `security-audit`, `learning-program`, `research-decision`. Rejeita booleanos, `NaN`, notas fora de 1–5, ignora dimensões desconhecidas (reportando `unknown_dimensions_ignored` e `missing_dimensions`) e aplica guarda `OBSERVATION_ONLY` quando `trials < 2`.
- **Cenários sintéticos novos (`evals/workflows.json`):** `wf-mobile-pos-synthetic` (`evals/fixtures/mobile-pos-synthetic/BRIEF.md`) e `wf-portfolio-synthetic` (`evals/fixtures/portfolio-synthetic/BRIEF.md`), sincronizados com `workflows/web-product.json` e `workflows/backend-change.json`.
- **Aprendizado Contínuo (`scripts/learnings.py`, `docs/continuous-learning-methodology.md`):**
  - Pipeline obrigatório em 5 estágios: `1_diagnosis -> 2_proposal -> 3_validation -> 4_independent_review -> 5_human_approval`.
  - `learnings.py propose` grava **exclusivamente** `status = "proposed"` em `docs/learnings/ledger.jsonl` e nunca edita skills canônicas.
  - 2 aprendizados reais da V3/V3.1 registrados no ledger (`lrn-2026-12-20-codex-omit-skill-descriptions`, `lrn-2026-12-20-mandatory-ref-cues-lift-reads`; total **24 entradas, 0 erros**).

---

## 5. Revisão Independente e Validações Determinísticas

- **Revisão independente (`independent-reviewer`):**
  - 1ª rodada: `BLOCK` (2 `HIGH`, 6 `MEDIUM`, 6 `LOW`) — todos os achados críticos e estruturais corrigidos (bypass de `promoted_to` em `learnings.py`, agrupamento/exclusão de `skipped-budget` e normalização de caminhos em `efficiency.py`, fail-open e deduplicação em `adaptive_hook.py`, `MICRO_TASK_RE` e `include_hash=False` em `skills.py`, guarda de traversal e schema `{"hooks": {...}}` do Codex em `workflows.py`, sanitização em `quality_rubric.py` e sincronização em `evals/workflows.json`).
  - 2ª rodada (pós-correções): **`APPROVE_WITH_NOTES`** (0 achados `HIGH`; o único achado `MEDIUM` restante — wrapper `"hooks"` no template `.codex/hooks.json` — foi verificado na documentação oficial do Codex e corrigido junto com a guarda em `save_state()` e `.strip()` em `learnings.py`).
- **Suíte determinística executada localmente (após todas as correções):** ver log final de regressão antes do commit (todas as suítes `unittest`, `validate_skills.py`, `workflows.py validate`, `learnings.py check`, `skills.py catalog --check`, `lint-activation`, `lint-references`).

---

## 6. Limitações Honestas (O Que Ainda Não Foi Comprovado)

1. **Hooks ao vivo em runtime (`Codex` e `Antigravity`):** `scripts/adaptive_hook.py` foi testado deterministicamente contra os schemas oficiais (`SessionStart`, `UserPromptSubmit`/`PreInvocation`, `Stop`) em testes unitários, e a estrutura `{"hooks": {...}}` do Codex foi conferida na documentação oficial, mas **não houve execução end-to-end com um projeto confiável rodando o hook dentro do loop interativo do `codex-cli` nem do `agy`** (para preservar a governança de não alterar configurações globais nem confiar diretórios automaticamente).
2. **Provas pareadas cegas `n >= 2` (com vs. sem skills) nas 7 superfícies de frontend:** a infraestrutura (`evals/workflows.json`, `evals/efficiency.py`, `evals/quality_rubric.py`, fixtures sintéticos) está pronta e validada, mas as baterias pareadas cegas multi-rodada (`n >= 2` por superfície) foram marcadas como **`SKIP` (orçamento/tempo de assinatura)** nesta entrega — portanto, **não há reivindicação de superioridade estética comprovada** em frontend nesta fase.
3. **Gemini CLI:** permanece **`BLOCKED`** neste host (CLI não instalado).
4. **Tamanho de amostra dos experimentos ao vivo V3.1:** tanto o teste do Codex `--disable omit_skill_descriptions` quanto o relay 3-AI (`Antigravity → Claude Code → Codex`) são **`n = 1` (observações)**, não taxas estatísticas.
5. **Revisor independente (`independent-reviewer`):** rodou em ambiente somente-leitura sem shell (`status: PARTIAL`), logo sua aprovação cobre auditoria de código, não execução de testes (esta foi executada separadamente pela suíte determinística).
