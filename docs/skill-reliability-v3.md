# Skills Ecosystem Reliability & Orchestration V3

Documento técnico de arquitetura, auditoria completa, causas raízes, mecanismos de persistência de workflow, delegação controlada de agentes, validação multi-skill e guia prático de adoção para a biblioteca `D:\Dev\skills`.

---

## 1. Modelo de Observabilidade em 10 Estados

A biblioteca substitui o modelo anterior de 4 estados por uma escada de **10 estados distintos e verificáveis separadamente**, evitando que presença de arquivo ou listagem nominal seja confundida com eficácia entregue:

| Estado | Pergunta verificada | Ferramenta / Fonte | Pode ser não verificável? |
| --- | --- | --- | --- |
| **S1. Skill existente** | Pacote válido, frontmatter portável, links íntegros e grupo único em `library.json`? | `scripts/validate_skills.py`, `scripts/skills.py lint-activation` | Não (determinístico) |
| **S2. Skill instalada** | Junction/symlink ou entrada de manifesto aponta para este checkout sem drift? | `scripts/skills.py doctor` | Não (determinístico) |
| **S3. Skill descoberta** | O runtime do agente inclui o nome da skill na sessão? | `scripts/skills.py doctor --probe` | Sim se o CLI não estiver instalado |
| **S4. Visível com descrição suficiente** | A descrição sobreviveu ao orçamento de contexto (sem corte destrutivo, `name-only` ou sombreamento por plugin)? | `doctor --probe` + `project_focus` + `lint-activation` | **Sim no Claude Code e Antigravity** (init/prompt-list não expõem descrições renderizadas; marcado explicitamente como `unverifiable`) |
| **S5. Skill selecionada** | O modelo/orquestrador escolheu a skill para a intenção sem citá-la? | `evals/activation.json` + `evals/workflows.json` | Não (event stream) |
| **S6. Skill carregada** | O corpo `SKILL.md` foi realmente lido (ferramenta `Skill` ou leitura direta)? | Log JSONL de ações do agente (`workflows.py verify --log`) | Não |
| **S7. Referência relevante consultada** | O arquivo `references/*.md` exigido antes da decisão foi realmente aberto? | `lint-references` + `workflows.py verify --log` | Não (quando há log de ações) |
| **S8. Instrução aplicada** | O código/artefato entregue reflete a orientação da skill e das referências? | `evals/checks/workflow_check.py` (Scorecard B) | Parcial (critérios estéticos exigem inspeção visual) |
| **S9. Resultado validado** | Observador real (testes, navegador, checagem oculta, revisor independente) rodou e passou? | `workflows.py verify` + `evals/checks/*` | Marcado `BLOCKED` se o observador não puder rodar |
| **S10. Ganho de qualidade comprovado** | Entrega supera baseline sem skills em avaliação pareada cega e critérios por tipo de produto? | `evals/quality_rubric.py` (`blind-pack` / `unblind`) | Exige `n >= 2` rodadas pareadas; `n=1` é observação |

---

## 2. Auditoria Completa & Classificação de Causas Raízes (Transversal aos 16 Grupos)

A auditoria cobriu **91 skills**, **243 arquivos em `references/`** (130 de domínio + 87 guias compartilhados + 28 exemplos), **21 agentes canônicos**, scripts de diagnóstico/instalação, suítes de avaliação e configurações reais das plataformas. O problema observado no caso de estudo (Learning OS Web) **não é exclusivo de frontend** — ele se repete estruturalmente em engenharia, aprendizagem, pesquisa, gestão, segurança, análise de dados e carreira.

| ID | Causa Raiz | Evidência Medida no Ecossistema | Impacto Transversal |
| --- | --- | --- | --- |
| **RC1** | **Estouro silencioso do orçamento de listagem e perda invisível de descrições** | Biblioteca com 91 skills = ~21.104 chars (~5.276 tokens/turno), >2,6× o teto de ~8.000 chars (1% de 200k). Sonda real mediu **178 skills** no Claude Code (87 externas/plugins), **127** no Codex com **91/91 descrições degradadas**, e **24 plugins duplicados** no Antigravity (`~/.agents/skills` vs `~/.gemini/config/plugins/cloudflare/skills`). Antes da V3, `doctor --probe` marcava `healthy: true`. | Todas as 91 skills competem com ~87–100+ skills de plugins; descrições desaparecem sem alerta. |
| **RC2** | **Orquestração efêmera (sem estado persistido fora do chat)** | Sequências multi-skill viviam apenas em prosa dentro da janela de contexto. Após compactações (`/compact` ou auto-compact), retomadas ou troca de provedor, o plano, as decisões verificadas e as etapas pendentes evaporavam. | Frontend completo, mudanças backend de alto risco, auditorias DFIR/segurança e programas de estudo longos. |
| **RC3** | **Referências de domínio com redação passiva** | Na auditoria pré-V3: **4 referências completamente sem link** (`agent-skill-quality-engineer/tool-intelligence.md`, `web-motion-engineer/navigation-continuity.md`, `logo-design/evaluation-cases.md`, `logo-animation/evaluation-cases.md`) e **125 de 126** links de domínio usando redação consultiva passiva (`Consulte...`, `See...`). Resultado nos 6 experimentos do caso de estudo: **0/6 leituras de referências**. | Todos os 16 grupos (aprendizagem, carreira, BI, segurança, frontend, engenharia). |
| **RC4** | **Ambiguidade de taxonomia e roteamento em frontend + ausência de `product-art-direction` no perfil `web`** | `web-design-orchestrator` não mapeava explicitamente aplicativos educacionais, ferramentas de produtividade e apps mobile-first; `premium-dashboard-builder` focava apenas "data-heavy admin screens"; o perfil `web` em `library.json` excluía `product-art-direction` (demovendo-a para `name-only` sob `focus --profile web`). | Aplicativos educacionais (Learning OS), operacionais (Tilinto/Torvya/Prumo) e produtividade web. |
| **RC5** | **Política nominal indiscriminada bloqueando revisão independente** | `scripts/agents.py` acrescentava `"Run only when the user asks for this agent by name."` em **todos os 21 agentes**, impedindo que workflows de produto/alto risco encaminhassem revisão independente a `visual-critic`, `independent-reviewer`, `security-auditor`, `forensic-evidence-reviewer` ou `learning-assessor`. | Qualquer entrega que exija independência entre autor e revisor. |
| **RC6** | **Avaliações permissivas (single-skill) e sem separação Conformidade vs. Qualidade** | `evals/activation.json` aprovava se *qualquer uma* das skills esperadas carregasse; `evals/execution.json` não reprovava etapas obrigatórias puladas, ordem invertida, falta de referências ou auto-declaração sem evidência; não havia teste de compactação nem controle de superativação em tarefas micro. | Regressões de orquestração passavam despercebidas em CI e nos evals. |

---

## 3. Arquitetura Implementada (V3)

### 3.1 Comparativo de Arquiteturas de Orquestração

| Abordagem | Prós | Contras | Decisão |
| --- | --- | --- | --- |
| Prosa apenas em `SKILL.md` | Zero código | Perde plano na compactação; não valida evidências | **Descartada** (causa do incidente) |
| Motor externo pesado (LangGraph / Temporal) | Máquina de estados rica | Dependência pesada, acoplamento de runtime, inviável em CLI multi-fornecedor | **Descartada** |
| **Manifestos declarativos (`workflows/*.json`) + CLI leve sem dependências (`scripts/workflows.py`) + estado local (`.skills-workflow/`) + hooks opt-in** | Portável entre Claude Code, Antigravity, Codex e Gemini CLI; stdlib puro; proporcional ao risco (`micro` a `flagship`); validação determinística contra arquivos em disco e log de eventos | Fiscalização automática de hooks só existe onde a plataforma oferece (`SessionStart`/`Stop` no Claude Code); demais plataformas usam contrato comportamental + CLI `verify` | **Adotada** |

### 3.2 Workflows Declarativos Canônicos (`workflows/*.json`)

Foram criados 5 workflows declarativos cobrindo as principais famílias da biblioteca:
1. [`workflows/web-product.json`](../workflows/web-product.json) — 5 modos de superfície (`persuade`, `operate`, `learn`, `read`, `experience`) e 4 tiers proporcionais (`micro`, `standard`, `product`, `flagship`). Um ajuste de CSS (`micro`) **não** cria cerimônia nem carrega orquestrador; um app educacional/SaaS completo (`product`/`flagship`) exige tokens (`design-system-architect`) antes da implementação (`premium-dashboard-builder`), QA renderizado (`frontend-visual-qa`) e revisão independente (`visual-critic`).
2. [`workflows/backend-change.json`](../workflows/backend-change.json) — `micro`, `standard`, `high-risk` (exigindo invariantes/concorrência + `migration-and-concurrency.md` + `independent-reviewer`).
3. [`workflows/security-audit.json`](../workflows/security-audit.json) — `standard` e `deep` (exigindo esquema de evidências + `forensic-evidence-reviewer`).
4. [`workflows/learning-program.json`](../workflows/learning-program.json) — `standard` e `multi-goal` (exigindo diagnóstico + avaliação cega via `learning-assessor`).
5. [`workflows/research-and-decision.json`](../workflows/research-and-decision.json) — `standard` e `high-stakes` (exigindo red team/revisão antes da síntese executiva).

### 3.3 Persistência Resistente à Compactação e Portões Verificáveis (`scripts/workflows.py`)

Cada tarefa multi-skill grava em `<workspace>/.skills-workflow/`:
- `<task-id>.json`: estado versionado com objetivo, requisitos, skills obrigatórias/carregadas, referências obrigatórias/consultadas, decisões verificadas, etapas com sequência (`order_seq`), caminhos de evidência em disco, estado da revisão independente, bloqueadores e checkpoints de compactação/handoff.
- `ACTIVE.md`: resumo enxuto (<45 linhas) pronto para leitura imediata após `/compact`, reinício de sessão, delegação ou troca de fornecedor de IA.
- `verify [--log <jsonl>]`: **nunca aceita autodeclaração textual de conclusão**. Reprova com códigos explícitos (`MISSING_REQUIRED_STAGE`, `SKIPPED_MANDATORY_STAGE`, `STAGE_OUT_OF_ORDER`, `MISSING_SKILL`, `MISSING_REFERENCE`, `UNVERIFIED_SKILL_CLAIM`, `UNVERIFIED_REFERENCE_CLAIM`, `MISSING_EVIDENCE_FILE`, `MISSING_INDEPENDENT_REVIEW`, `REVIEW_NOT_APPROVED`). Se o revisor independente estiver indisponível no runtime, retorna `BLOCKED` (exit 2), nunca `PASS`.

### 3.4 Matriz de Compatibilidade entre Plataformas (Técnico vs. Comportamental)

| Capacidade | Claude Code | Antigravity (`agy`) | OpenAI Codex | Gemini CLI |
| --- | --- | --- | --- | --- |
| **Descoberta de nomes (`doctor --probe`)** | Exato (`init.skills`) | Reportado pelo modelo (`agy -p`) | Exato (`codex debug prompt-input`) | CLI (`gemini skills list`) — *não instalado localmente (BLOCKED)* |
| **Visibilidade de descrições (`S4`)** | **Não verificável via `init`** (marcado `unverifiable`; risco inferido pelo orçamento + `focus`) | **Não verificável via sonda** (limite observado ~295 chars/item; 20k tokens compartilhados) | **Exato** via `prompt-input` (causa raiz V3.1: `omit_skill_descriptions = true` por padrão remove 100% das descrições; mitigável via hook adaptativo `.codex/hooks.json` ou `--disable omit_skill_descriptions`) | Não verificável localmente |
| **Foco por projeto (`focus`)** | **Técnico nativo** (`.claude/settings.local.json` `skillOverrides: name-only` + `--suppress-plugin-overlaps`) | `.agents/skills.json` (`include_only`/`exclude`, match literal) + hook adaptativo | Sem `name-only` por projeto (`enabled=false` global remove acesso); usar hook adaptativo `UserPromptSubmit` | `/skills disable --scope workspace` (interativo; remove acesso) |
| **Recuperação pós-compactação e descoberta adaptativa** | **Hook nativo opt-in** (`.claude/settings.local.json`: `SessionStart`, `UserPromptSubmit`, `Stop` via `adaptive_hook.py`) | **Hook nativo opt-in** (`.agents/hooks.json`: `SessionStart`, `PreInvocation`, `Stop` via `adaptive_hook.py`) + `ACTIVE.md` + `workflows.py verify` | **Hook nativo opt-in** (`.codex/hooks.json`: `SessionStart`, `UserPromptSubmit`, `Stop` via `adaptive_hook.py`, requer aprovação de confiança) + `ACTIVE.md` + `workflows.py verify` | **Comportamental + CLI** (`GEMINI.md`/`AGENTS.md` + `ACTIVE.md` + `workflows.py verify`) |
| **Delegação controlada de revisores** | **Allowlist técnica** (`tools`/`disallowedTools` bloqueia `Edit`/`Write`/`Agent`) | **Declarada + aprovação** (`commandExecutionPolicy: off`, sem `invoke_subagent`) | **Somente-leitura técnica só com `--sandbox read-only`**; caso contrário comportamental | Não instalado localmente |

---

## 4. Delegação Controlada de Agentes (`scripts/agents.py`)

Nenhum novo agente foi criado — os 21 agentes existentes já cobrem todas as funções. Em vez da restrição nominal indistinta em todos os agentes, `scripts/agents.py` agora suporta `delegation_policy`:

- **`workflow-authorized` (apenas 5 revisores independentes somente-leitura):** `visual-critic`, `independent-reviewer`, `security-auditor`, `forensic-evidence-reviewer`, `learning-assessor`.
  - **Invariante garantida no validador (`agents.py check`):** nenhum agente com `edit` ou `delegate` ou fora de `role in (approve, verify)` pode ser `workflow-authorized`. Isso impede estruturalmente alterações não autorizadas e ciclos infinitos de delegação.
  - **Contrato compartilhado (`agents/_shared/contract.md`):** exige inspeção independente (nunca aprovar pelo resumo do implementador) e limita a 1 passe por revisão.
- **`explicit-only` (demais 16 agentes):** permanecem acionáveis somente quando o usuário pede pelo nome.
- **Override estrito disponível:** `python scripts/agents.py install --policy explicit` restaura o modo nominal para todos os agentes caso o operador prefira.

---

## 5. Evolução de Referências, Frontend e Diagnósticos

- **Referências (`scripts/skills.py lint-references`):**
  - **0 referências sem link** (4 corrigidas: `tool-intelligence.md`, `navigation-continuity.md`, `logo-design/evaluation-cases.md`, `logo-animation/evaluation-cases.md`).
  - Referências críticas promovidas de consultivas passivas para **obrigatórias antes da decisão** (`mandatory-gated` subiu de 2 para 14 nas skills de maior impacto: `design-system-architect`, `premium-dashboard-builder`, `premium-landing-builder`, `product-art-direction`, `web-reference-researcher`, `frontend-visual-qa`, `web-motion-engineer`, `adaptive-learning-tutor`, `career-development-and-interviews`, `security-audit`, `backend-service-engineering`).
  - `docs/quality-gates.md` (sincronizado nas 87 skills) incorpora a regra de carregamento progressivo e persistência de estado em workflows multi-skill.
- **Frontend (9 skills prioritárias + `library.json`):**
  - `web-design-orchestrator` cobre explicitamente aplicativos educacionais (`Learn`), dashboards analíticos, apps operacionais, produtividade, SaaS, mobile-first (`Operate`), landing pages (`Persuade`), leitura (`Read`) e experiências (`Experience`).
  - `premium-dashboard-builder` amplia descrição e fluxo para aplicativos educacionais, ferramentas de produtividade e apps mobile-first.
  - Perfil `web` em `library.json` passa a incluir `product-art-direction`.
  - `lint-activation`: **0 flags por skill**, **0 pares confundíveis sem fronteira explícita** e listagem reduzida de 21.142 para **21.104 caracteres**.
- **Diagnóstico (`scripts/skills.py`):**
  - `doctor [--project DIR] [--probe]` distingue `healthy` / `degraded` / `unhealthy`, reporta `description_visibility` (`exact` vs `unverifiable`), conta skills externas/plugins, alerta sobre duplicatas de plugins e sobreposições funcionais (ex.: `web-perf ~ web-performance-engineer`, `a11y-debugging ~ web-accessibility-audit`), e verifica se o projeto tem `focus` configurado.
  - `recommend-profile --project DIR` analisa o projeto em modo somente leitura e sugere o comando exato de `focus` sem modificar nenhum arquivo.
  - Otimização em `library_skills(include_hash=False)` reduziu `route-check` de ~17s para <1s.

---

## 6. Guia Prático de Adoção nos Seus Projetos

Sem alterar nenhuma configuração global automaticamente — aplique por projeto quando desejar:

### 6.1 Passo 1 — Recomendar e aplicar foco no projeto (Claude Code)
```powershell
# 1. Inspecione sem alterar nada (ex.: Learning OS Web, Tilinto, Torvya, Prumo):
python D:\Dev\skills\scripts\skills.py recommend-profile --project "D:\Dev\<seu-projeto>"

# 2. Aplique o foco local no projeto (grava apenas .claude/settings.local.json):
# Exemplo para Learning OS Web (app educacional web):
python D:\Dev\skills\scripts\skills.py focus --profile web --profile education --project "D:\Dev\<seu-projeto>"

# Exemplo para Tilinto / Torvya / Prumo (produto web + backend):
python D:\Dev\skills\scripts\skills.py focus --profile web --profile engineering --project "D:\Dev\<seu-projeto>"

# 3. Confirme saúde e orçamento do projeto:
python D:\Dev\skills\scripts\skills.py doctor --project "D:\Dev\<seu-projeto>" --probe
```

### 6.2 Passo 2 — Habilitar persistência de workflow em tarefas grandes (`Product` / `Flagship` / `High-Risk`)
```powershell
# Inicializar estado persistente na pasta do projeto:
python D:\Dev\skills\scripts\workflows.py init --workflow web-product --tier product --surface learn --goal "Módulo de revisão espaçada" --workspace .

# Após compactação ou troca de sessão/IA:
python D:\Dev\skills\scripts\workflows.py resume --workspace .

# Antes de declarar pronto (portão determinístico de evidências):
python D:\Dev\skills\scripts\workflows.py verify --workspace .
```
Adicione `.skills-workflow/` ao `.gitignore` do projeto se quiser manter o estado transitório fora do histórico git.

### 6.3 Passo 3 — Hooks opt-in pós-compactação (Claude Code) e instruções em `AGENTS.md`
```powershell
# Ver snippet opt-in para .claude/settings.local.json (Claude Code):
python D:\Dev\skills\scripts\workflows.py hook-template --platform claude

# Ver diretriz equivalente para Antigravity / Codex / Gemini CLI:
python D:\Dev\skills\scripts\workflows.py hook-template --platform antigravity
python D:\Dev\skills\scripts\workflows.py hook-template --platform codex
```

### 6.4 Passo 4 — Atualizar agentes instalados (somente quando você autorizar)
```powershell
# Pré-visualizar sem gravar:
python D:\Dev\skills\scripts\agents.py install --dry-run

# Instalar com delegação controlada (5 revisores independentes workflow-authorized, demais 16 explicit-only):
python D:\Dev\skills\scripts\agents.py install
```

---

## 7. Limitações Honestas

1. **Visibilidade de descrições no Claude Code e Antigravity:** nenhum dos dois CLIs expõe hoje, via API de diagnóstico, o texto exato truncado que chega ao modelo após o corte de orçamento. O `doctor --probe` agora declara isso honestamente (`unverifiable`) em vez de fingir `healthy`.
2. **Hooks determinísticos pós-compactação e descoberta adaptativa:** a partir da V3.1, Claude Code (`.claude/settings.local.json`), Antigravity (`.agents/hooks.json`) e Codex (`.codex/hooks.json`, sujeito a aprovação de confiança) contam com templates oficiais apontando para `scripts/adaptive_hook.py`. No Gemini CLI (e quando hooks não estiverem habilitados no projeto), a retomada via `.skills-workflow/ACTIVE.md` permanece comportamental + portão CLI `workflows.py verify`.
3. **Gemini CLI ausente localmente:** todos os testes e sondas do Gemini CLI permanecem `BLOCKED` neste host (CLI não instalado).
4. **Conformidade de processo ≠ garantia automática de qualidade:** seguir a sequência correta e ler referências reduz erros grosseiros e omissões, mas **não substitui** avaliação cega de screenshots reais (`evals/quality_rubric.py`), testes ocultos nem revisão independente (confirmado ao vivo no relay 3-AI da V3.1).
5. **Tamanho de amostra nas execuções ao vivo:** rodadas reais com LLM de `n=1` são observações direcionais, não taxas estatísticas — qualquer decisão de produção deve respeitar esse limite.

---

## 8. Evolução V3.1 — Descoberta Adaptativa, Eficiência, Aprendizado Contínuo e Adoção

A V3.1 estende o núcleo V3 sem reduzir o catálogo de 91 skills nem alterar configurações globais:
- **Descoberta adaptativa e resolução de conflitos:** `scripts/skills.py discover`, `compact-index` (3.350 chars vs 21.104), `focus --suppress-plugin-overlaps`, detecção explícita de `omit_skill_descriptions = true` no Codex e `scripts/adaptive_hook.py` para Claude Code, Codex e Antigravity.
- **Eficiência operacional separada de conformidade e qualidade:** [`evals/efficiency.py`](../evals/efficiency.py) (`compare` e `inspect-log`, separando tempo, tokens, custo incremental, `tool_calls` e `rework_edits`, com guarda `n < 2 -> OBSERVATION_*`).
- **Aprendizado contínuo governado (5 estágios):** [`docs/continuous-learning-methodology.md`](continuous-learning-methodology.md) + `scripts/learnings.py propose` e `promotion-gate` (bloqueia qualquer edição automática não validada/revisada/aprovada nas skills canônicas).
- **Benchmarks multi-superfície:** 7 superfícies de frontend + backend/segurança/aprendizagem/pesquisa em [`evals/quality_rubric.py`](../evals/quality_rubric.py) e [`evals/workflows.json`](../evals/workflows.json).
- **Matriz de adoção nos projetos em `D:\Dev` e plano de rollout/rollback seguro:** [`docs/projects-adoption-matrix.md`](projects-adoption-matrix.md).
- **Evidências empíricas V3.1 (incluindo relay real 3-AI Antigravity → Claude Code → Codex):** [`docs/evidence/2026-12-20-skill-reliability-v3.1.md`](evidence/2026-12-20-skill-reliability-v3.1.md).
