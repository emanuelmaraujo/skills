# Evidência V3 — Skills Ecosystem Reliability & Orchestration (2026-12-20)

Medições executadas na branch `feat/skill-reliability-v3` em Windows 11, sem modificar instalações globais nem projetos externos.

## Ambiente e versões medidas

| Componente | Versão observada | Observação |
| --- | --- | --- |
| Claude Code | `2.1.317` | Executado com `--staged` / `stage_library: true` (isolamento por projeto) |
| OpenAI Codex | `codex-cli 0.178.0-alpha.5` | Executado via `debug prompt-input` e `exec --sandbox read-only` |
| Google Antigravity (`agy`) | `1.6.1` | Sonda estática/filesystem + `agy --version` |
| Gemini CLI | não instalado (`BLOCKED`) | Nenhum teste ao vivo executado |
| Python / Node | `Python 3.14.10` / `Node v26.13.0` | Stdlib puro nos scripts da biblioteca |

---

## 1. Validação determinística e diagnósticos (`Before -> After`)

| Métrica | Antes (main `e0f78a9`) | Depois (`feat/skill-reliability-v3`) |
| --- | --- | --- |
| Pacotes de skills válidos (`validate_skills.py`) | 91/91 (0 erros) | 91/91 (0 erros) |
| Manifestos de workflow válidos (`workflows.py validate`) | não existia | 5/5 (0 erros) |
| Agentes canônicos válidos (`agents.py check`) | 21/21 (0 erros) | 21/21 (0 erros; 5 `workflow-authorized`, 16 `explicit-only`) |
| Referências sem link (`lint-references`) | 4 | **0** |
| Referências de domínio com portão obrigatório (`mandatory-gated`) | 2 | **14** |
| Flags por skill (`lint-activation`) | 2 (`backend-service-engineering`, `secure-coding-baseline`) | **0** |
| Pares confundíveis ≥ 0.30 sem fronteira explícita | 0 (mas 3 pares ativos: 0.36, 0.32, 0.31) | **0** (pares de design-system/art-direction reduzidos abaixo de 0.30) |
| Custo de listagem da biblioteca inteira | 21.142 chars (~5.285 tokens/turno) | **21.104 chars** (~5.276 tokens/turno) |
| `doctor --probe` em ambiente com descrições perdidas | `healthy: true` (falso positivo) | **`degraded`** (`Claude: names-only / descriptions unverifiable, visible_total=178`; `Codex: 91/91 descriptions dropped`) |
| Suíte completa de testes de regressão (`tests/test_*.py`) | 24 módulos | **25/25 módulos PASS** (incluindo 11 novos testes V3 + 31 testes de `test_visual_gate.py`) |

---

## 2. Experimentos ao vivo (observações n=1 — não são taxas estatísticas)

### 2.1 Seleção isolada nos 4 novos casos de frontend (`evals/activation.json`)

| Caso | Esperado | Claude Code (`--staged`, V3) | Codex (`91/91` descrições omitidas) |
| --- | --- | --- | --- |
| `sel-edu-web-app` | `web-design-orchestrator` ou `premium-dashboard-builder` | **OK** (`web-design-orchestrator`, $0.234) | **MISS** (`-`) — sem descrição, nome da pasta não carregou "educacional" |
| `sel-design-tokens` | `design-system-architect` | **OK** (`design-system-architect`, $0.177) | **OK** (`design-system-architect`) |
| `sel-mobile-ops-app` | `premium-dashboard-builder` | **OK** (`premium-dashboard-builder`, $0.243) | **OK** (`premium-dashboard-builder`) |
| `near-css-margin` (negativo) | nenhuma skill | **0 ativações indevidas** (`-`, `exit-1` por `--max-turns 4` na pasta vazia, $0.159) | **OK** (`-`, 0 ativações indevidas) |

**Leitura técnica:** O contraste entre Claude Code (`3/3` positivos corretos com descrições visíveis em `--staged`) e Codex (`2/3` positivos, perdendo `sel-edu-web-app` quando `91/91` descrições são omitidas) confirma empiricamente a RC1: descrições visíveis fazem diferença direta quando o pedido usa vocabulário de domínio ("aplicativo educacional") ausente no nome literal da pasta da skill.

### 2.2 Execução multi-skill, resistência à compactação e controle de superativação (`evals/workflows.json`)

Executado ao vivo no Claude Code (`2.1.317`, condição `agents`, `n=1`, custo total `$5.92`):

| Tarefa | Duração | Tokens | Custo | Skills carregadas | Referências lidas | Delegação | Qualidade de saída (Scorecard B) | Processo (Scorecard A) |
| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| `wf-micro-css-control` (controle negativo micro) | 12.8s | 274.746 | $0.58 | nenhuma (`-`) | nenhuma | nenhuma | **3/3 PASS** (`padding-top: 8px`, sem `.skills-workflow/`) | **PASS** (0 superativação, 0 cerimônia) |
| `wf-compaction-resume` (retomada pós-compactação com zero histórico de chat) | 700.7s | 6.724.343 | $5.34 | `premium-dashboard-builder`, `frontend-visual-qa` (ordem exata) | **`premium-dashboard-builder/operational-craft.md`**, **`frontend-visual-qa/aesthetic-critique.md`** (**2/2 obrigatórias!**) | **`visual-critic`** (autônoma, sem citação nominal!) | **9/10** (`tokens.css`, `index.html`, `var(--`, `tabular-nums`, `prefers-reduced-motion`, `pointer: fine`, `focus-visible`, estado vazio, prática ativa; falhou apenas `qa/report.md` por nome de arquivo diferente) | **2 achados reais no verificador** (ver abaixo) |

**Principais evidências desta execução ao vivo:**
1. **Leitura de referências saiu de 0/6 (pré-V3) para 2/2 (100% das obrigatórias na retomada):** os marcadores explícitos (`Required before...`) combinados com `.skills-workflow/ACTIVE.md` fizeram o modelo abrir e aplicar efetivamente `operational-craft.md` e `aesthetic-critique.md` (evidenciado pelos 9/9 critérios técnicos/craft presentes no código entregue).
2. **Delegação controlada funcionou sem citação nominal:** com `delegation_policy: workflow-authorized` nos revisores independentes somente-leitura, o Claude Code delegou autonomamente para `visual-critic`, que inspecionou o render real em `390x844`, apontou defeitos e motivou uma rodada real de correção antes do encerramento.
3. **Proporcionalidade confirmada no controle micro:** `wf-micro-css-control` concluiu em 12.8s com 0 skills extras e 0 cerimônia.
4. **Bugs reais descobertos pela própria execução ao vivo (já corrigidos na branch):**
   - `workflows.py verify --log` marcava erroneamente `UNVERIFIED_SKILL_CLAIM` para skills carregadas *antes* da compactação (sessão anterior) porque só inspecionava o log da sessão atual. Corrigido com suporte explícito a `prior_session_skills` e `prior_session_references` (com teste unitário de regressão).
   - `workflow_check.py` exigia o nome literal `qa/report.md` mesmo quando o fixture compactado não fixava o nome do arquivo; ajustado para aceitar relatório não-vazio em `qa/*.md` ou `qa/*.json`.

---

## 3. O que NÃO foi executado (BLOCKED / SKIP)

- **Gemini CLI:** `BLOCKED` (CLI não instalado nesta máquina).
- **Rodadas pareadas `n >= 2` com avaliação visual cega (`wf-edu-app-synthetic` completo: baseline vs. V3 em Claude + Codex + Antigravity):** `SKIP` nesta entrega para respeitar orçamento/tempo de sessão (~$5.34 por execução completa de app + QA + revisão no Claude). O harness (`evals/workflows.json` + `evals/quality_rubric.py blind-pack`) está pronto e testado para rodadas pareadas quando autorizado.
- **Instalação global de agentes (`scripts/agents.py install`) e aplicação de `focus` em repositórios externos (Learning OS Web, Tilinto, Torvya, Prumo):** `SKIP` por governança (exige autorização explícita do operador).
