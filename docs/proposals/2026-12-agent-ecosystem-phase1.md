# Ecossistema de skills, agentes e aprendizado contínuo — Fase 1: diagnóstico e proposta

**Status:** proposta para aprovação. Nada foi instalado, nenhuma skill foi alterada, nenhum hook ou serviço foi habilitado.
**Data:** 2026-12-06 · **Branch:** `proposal/agent-ecosystem-phase1` (sem commit)
**Revisões analisadas:** biblioteca `emanuelmaraujo/skills` em `main @ 60f5bba`; ECC em `affaan-m/ECC @ 4adeee6732a12d1540f49a4d50a38ce8c97f9a53` (2026-11-19, v2.2.3, MIT).

## Como ler este documento

Cada afirmação traz o grau de certeza:

| Marca | Significado |
| --- | --- |
| **[medido]** | Comando executado nesta investigação, saída observada |
| **[lido]** | Arquivo ou página oficial lido nesta investigação |
| **[inferido]** | Conclusão a partir do que foi lido, não verificada em execução |
| **[proposto]** | Recomendação, ainda não implementada nem testada |
| **[não confirmado]** | Não foi possível verificar |

O que **não** foi feito: nenhum agente foi avaliado em execução real, nenhum código do ECC foi executado, nenhuma suíte de ativação/execução foi rodada. Os resultados de ativação citados são os já registrados em `docs/evidence/` (2026-12-03, n=1).

Índice dos 30 entregáveis pedidos → seção: 1→§1 · 2→§2 · 3→§3 · 4→§4 · 5→§5.2 · 6→§5.1 · 7→§6 · 8→§6.3 · 9→§7.1 · 10→§7.3 · 11→§7.4 · 12–14→§8 · 15–16→§9 · 17→§10 · 18→§11 · 19→§12 · 20→§13 · 21→§14 · 22→§15 · 23–24→§16 · 25→§17 · 26→§14.4 · 27→§18 · 28→§19 · 29→§20 · 30→§21.

---

## Resumo executivo

1. **A biblioteca já é mais madura que o ECC no que mais importa para qualidade:** fonte única (links, não cópias), ciclo de vida em 7 estágios com instrumentos próprios, medição real de descoberta e ativação em três agentes, checagens ocultas de resultado e política de upstreams sem importação automática. O ECC é muito maior (328 skills, 72 agentes, 99 comandos, 28 hooks), mas mantém cópias manuais divergentes por plataforma (41 de 48 skills em `.agents/skills` diferem da fonte) **[lido]**.
2. **A lacuna real não é de quantidade, é de evidência.** As duas tarefas de execução existentes estão no teto: Claude Code e Codex acertam 100% *com e sem* a biblioteca **[lido: docs/evidence/README.md]**. Hoje não há prova de que as skills melhoram resultados — só processo (ex.: verificação em navegador real). Qualquer camada nova (agentes, memória, aprendizado) herdaria esse problema. **A primeira entrega deve ser um conjunto de tarefas discriminantes.**
3. **Agentes valem a pena, mas poucos e pelo motivo certo:** isolamento de contexto, privilégio mínimo imposto tecnicamente e revisão independente. Proponho **5 agentes na onda 1** (arquiteto, revisor independente, auditor de segurança, engenheiro de verificação, crítico visual), definidos uma vez num formato canônico e gerados para Claude Code, Codex e Antigravity. Dos 30 candidatos, 13 viram consolidações, 9 continuam como skills e 3 ficam para depois de medir.
4. **Do ECC vale adotar ideias, não instalar código:** perfis de instalação com interruptores, escopos de memória com `.gitignore` fail-closed, métricas pass@k/pass^k e — principalmente — o **relato honesto de resultado nulo do GateGuard** (96 tentativas pré-registradas, p=0,210, "não confirmado") como padrão de evidência **[lido]**. Rejeito o laço de aprendizado que injeta "instincts" automaticamente em toda sessão sem revisão humana **[lido: session-start.js, observer-loop.sh:269]**.
5. **Aprendizado contínuo proposto: "todo aprendizado vira teste antes de virar instrução".** Uma falha observada gera primeiro um caso de avaliação que falha; só então uma mudança na skill/agente, medida contra a linha de base e aprovada por PR. Sem hooks, sem daemon, sem banco vetorial na fase inicial.
6. **Arquitetura:** evoluir o mesmo repositório com módulos (`skills/`, `agents/`, `evals/`, `learning/`), gerador de adaptadores em `scripts/` e sem `runtime/`. Um repositório separado só se a distribuição por plugin exigir.

---

## 1. Diagnóstico da biblioteca atual

### 1.1 Estado medido

| Item | Valor | Fonte |
| --- | --- | --- |
| Skills | 67, em 11 grupos de competência, 6 perfis de instalação | `library.json` **[lido]** |
| Validação estrutural | 67 pacotes, 0 erros | `validate_skills.py` **[medido]** |
| Testes | 23 testes, todos passando (`unittest`; `pytest` não instalado) | **[medido]** |
| Instalação | 67/67 em Claude Code, Codex, Gemini CLI e Antigravity; saudável | `skills.py doctor` **[medido]** |
| Custo de listagem | ≈13.689 caracteres (~3.422 tokens) por turno com a biblioteca inteira | `doctor` **[medido]** |
| Tamanho | 1,6 MB, 224 arquivos; maior SKILL.md 7,5 KB | **[medido]** |
| Pares confundíveis (similaridade ≥0,30) | 7 | `lint-activation` **[medido]** |
| Descrições sem fronteira ("não é para…") | ~59 de 67 | `lint-activation` **[medido]** |
| Descrições longas demais | 2 (`brand-identity-system` 409c, `editorial-diagram-design` 472c) | **[medido]** |
| Suíte de ativação | 18 casos (16 positivos, 2 negativos) | `evals/activation.json` **[lido]** |
| Suíte de execução | 2 tarefas com checagem oculta (`exec-refund`, `exec-canvas`) + 1 caso adicional | `evals/` **[lido]** |
| Upstreams monitorados | 85, `automatic_import=false`, política `observe-and-open-issues-only`; ECC ausente | `upstreams.json` **[lido]** |
| CI | sintaxe, testes, contratos de eval, validação, catálogo, referências sincronizadas | `.github/workflows/validate-skills.yml` **[lido]** |
| Agentes, hooks, memória | Nenhum no repositório; nenhum `~/.claude/agents`, `~/.codex/agents`; `~/.claude/settings.json` sem hooks | **[medido]** |

### 1.2 Maturidade por camada

| Camada | Maturidade | Comentário |
| --- | --- | --- |
| Conhecimento (skills, references) | **Alta** | Divulgação progressiva, guia compartilhado sincronizado, princípios de inteligência criativa explícitos |
| Instalação e descoberta | **Alta** | Links únicos, manifesto do Antigravity, `doctor --probe` separa instalado/descoberto/ativado |
| Ativação | **Média** | Medida em 3 agentes (15–18/18), mas 59 descrições sem fronteira e cenário de teste em pasta vazia confunde parte das falhas |
| Avaliação de resultado | **Baixa–média** | Desenho excelente (checagem oculta, braço sem biblioteca), mas 2 tarefas no teto e n=1 |
| Especialistas (agentes) | **Inexistente** | — |
| Coordenação | **Parcial** | `web-design-orchestrator` + tabela de "decision ownership" em `docs/architecture.md`; nada genérico |
| Memória e contexto | **Inexistente como sistema** | Conhecimento institucional vive em `docs/*-review.md` e em `skill-intelligence-principles.md` |
| Aprendizado contínuo | **Manual** | Modo B do `workflow-skill-evolution.md` (feedback → issue → PR) é sólido mas não captura nem classifica falhas |
| Segurança e governança | **Alta para conteúdo, inexistente para execução** | Bom controle de upstreams; não há política de permissões porque não há agentes |

### 1.3 Mecanismos que já são superiores às referências — preservar

1. **Fonte única por links** (`skills.py install`), com a regra de nunca tocar em pasta real, link alheio ou entrada de terceiros. O ECC mantém cópias à mão e elas divergem **[lido]**.
2. **Separação instalado → descoberto → ativado → resultado** (`docs/skill-lifecycle.md`). Nem o ECC nem o superpowers medem descoberta por agente.
3. **Checagem oculta nunca copiada para o workspace**, com sinais de processo extraídos só das chamadas de ferramenta do agente.
4. **Braço "sem biblioteca"** nas execuções. É o controle que o ECC só usou no estudo do GateGuard.
5. **Princípios de inteligência** (`skill-intelligence-principles.md`): camadas de restrição (inviolável / princípio / preferência), "amplificar, não restringir", não colocar auditoria antes da ideação criativa. Isso é exatamente o que a missão pede no §17 e não existe nas referências.
6. **Política de upstreams** que observa e abre issue, nunca importa.
7. **Custo de contexto baixo e medido**: ~3,4k tokens contra ~26k de descrições se o ECC fosse instalado inteiro, mais ~5k de `rules/common` sempre carregadas **[inferido a partir dos tamanhos lidos]**.

### 1.4 Problemas encontrados

| # | Problema | Evidência | Impacto |
| --- | --- | --- | --- |
| P1 | Tarefas de execução no teto: nenhuma prova de ganho de resultado | `docs/evidence/README.md`: 6/6 e 7/7 sem a biblioteca em Claude Code e Codex | Toda decisão futura fica sem métrica |
| P2 | n=1 por célula | idem, "Limites" | Diferenças de 1 caso são ruído |
| P3 | 59 descrições sem fronteira; 7 pares confundíveis (ex.: `ai-evaluation ~ ai-solution-design` 0,39; `cybersecurity-baseline ~ security-incident-response` 0,39) | `lint-activation` | Ativação errada ou dupla |
| P4 | Seleção testada em pasta vazia | evidence/README "Limites" | Parte das falhas é do cenário |
| P5 | Nenhuma camada de especialistas com privilégio mínimo | ausência de `agents/` | Revisão e auditoria rodam com as mesmas permissões do implementador |
| P6 | Conhecimento aprendido disperso em 8 documentos `*-review.md` | `docs/` | Difícil de recuperar, sem validade temporal, sem escopo |
| P7 | Nenhuma taxonomia de falhas | Modo B descreve só "resultado que falhou" | Não se distingue falha de ativação, contexto, skill ou modelo |
| P8 | `docs/skill-lifecycle.md` ainda descreve Gemini CLI como ativo | Google: Gemini CLI substituído pelo Antigravity CLI para usuários consumidores em 2026-06-18 **[lido]** | Linha de documentação a atualizar, sem efeito funcional |

Nenhum problema de segurança encontrado no conteúdo atual (validador cobre credenciais e links; não há executáveis com rede além do monitor de upstreams, que só lê metadados) **[lido]**.

---

## 2. Análise do ECC

Repositório canônico `https://github.com/affaan-m/ECC` (o endereço antigo `everything-claude-code` resolve para o mesmo HEAD). Lido em clone raso de 50 commits, sem executar nada.

### 2.1 Tamanho e forma

328 skills (~3,2 MB de SKILL.md), 72 agentes, 99 comandos, 28 registros de hook em 8 eventos (64 scripts, ~17,7 mil linhas de JS), 122 arquivos de regras, 542 testes JS + 34 Python, instalador com 7 perfis × 49 módulos × 21 alvos, adaptadores para ~20 harnesses **[lido]**.

### 2.2 Capacidades pedidas

| Capacidade | Caminho | O que realmente faz | Maturidade | Classe para nós |
| --- | --- | --- | --- | --- |
| continuous-learning-v2 | `skills/continuous-learning-v2/` + `scripts/hooks/observe-runner.js` | Hook em **toda** chamada grava entrada/saída (com redação de segredos) em `~/.local/share/ecc-homunculus/.../observations.jsonl`. Um observador opcional (`claude --model haiku --print --allowedTools "Read,Write"`, prompt "Do NOT ask for permission", `observer-loop.sh:269`) escreve "instincts" com confiança 0,3–0,9. `evolve` agrupa por palavras; `promote` sobe para global com ≥2 projetos e média ≥0,8. `session-start.js` injeta até 6 instincts ≥0,7 em toda sessão | Implementado e testado; observador desligado por padrão (`config.json` `"enabled": false`) **[medido]** | **2 — ideia aprimorável**: confiança, escopo e promoção são boas ideias; injeção sem revisão é rejeitada |
| iterative-retrieval | `skills/iterative-retrieval/` | Padrão em prosa DISPATCH→EVALUATE→REFINE→LOOP; o pseudocódigo citado não existe em `scripts/` | Só documentado | **7 — referência** para briefs de subagentes |
| eval-harness | `skills/eval-harness/`, `scripts/lib/eval-harness/` | Metodologia pass@k/pass^k, graders de código/modelo/humano; execução de candidatos **bloqueada de propósito**: `gate.js` lança `gate.isolation_required` **[medido]** | Parcial | **2 — aprimorar o nosso** com pass@k/pass^k e recibos de execução |
| verification-loop | `skills/verification-loop/` | Checklist de 6 fases (build, tipos, lint, testes, grep de segurança, diff) | Só prompt | **1 — equivalente** ao nosso `quality-gates.md`, que é mais rico |
| strategic-compact | skill + `suggest-compact.js` | Sugere `/compact` aos 50 tool calls e depois a cada 25, ou por limiar de tokens | Implementado, só sugestivo | **7 — referência**; compactação nativa já existe |
| unified-memory | `scripts/memory.js`, `memory-mcp.mjs`, `lib/memory-vault.js` | "Memory Vault" em Markdown com 3 escopos: projeto (`.ecc/memory/project`, `.gitignore` fail-closed), equipe (versionado), usuário (só sob pedido explícito); CLI + MCP stdio | Implementado e testado; exige runtime npm separado | **2 — adotar o desenho**, não o código |
| skill-create | `commands/skill-create.md` | Heurística sobre `git log` e escrita direta de SKILL.md em pasta descoberta | Só prompt | **5 — inadequado**: cria skill sem revisão; SkillsBench mede −1,3 pp para skills autogeradas **[lido]** |
| backend-patterns | `skills/backend-patterns/` (562 linhas) | Catálogo Node/Express/Next.js | Documentado | **4 — redundante**; `backend-service-engineering` é mais profundo em concorrência e transações |
| multi-* workflow | `commands/multi-*.md` | Exige binário externo `ccg-workflow` em `~/.claude/bin` (`multi-workflow.md:9`) **[medido]** | Experimental | **5 — inadequado** (binário de terceiro não auditado) |
| search-first | `skills/search-first/` | "Pesquise antes de codar: adotar, estender ou construir" | Só prompt | **2 — absorver** como passo curto em `ai-solution-design`/`backend-service-engineering` |
| tdd-workflow | skill + `agents/tdd-guide.md` | Red/green/refactor, 80% de cobertura, commit por etapa | Só prompt; cópia Codex divergente (594 vs 487 linhas) **[medido]** | **1 — equivalente** a `engineering-tdd-implementer` |
| AgentShield | **fora do repo** (`ecc-agentshield` no npm) | Wrappers chamam `npx ecc-agentshield` sem versão fixada | Externo, não avaliado | **6 — integração externa opcional**, só fixada e inspecionada |
| GateGuard | `scripts/hooks/gateguard-fact-force.js` (2.848 linhas) | Nega a primeira edição de cada arquivo com perguntas de fatos | Implementado; **estudo próprio não confirmou efeito** (25/48 vs 18/48, McNemar p=0,210; +45% turnos, +28% tokens) **[lido]** | **5 — rejeitar o hook; adotar o método de avaliação** |
| Agentes | `agents/*.md` (72) | Todos com `tools` explícito; revisores sem Write/Edit; 62 sonnet, 4 opus, 6 haiku | Implementado | **2 — referência de forma**; 40+ são revisores por linguagem, irrelevantes para nós |
| Hooks de sessão | `session-start.js`, `session-end.js`, `pre-compact.js` | Resumo por `claude -p --model haiku` **ligado por padrão**; injeta até 8 KB em toda sessão | Implementado | **5 — inadequado como padrão** (chamadas ocultas de modelo, injeção automática) |
| Checkpoints | `/checkpoint`, `context-gate.js` | `git stash`/commit + log; aviso aos 90% de contexto (opt-in) | Prompt / opt-in | **7 — referência** |
| Worktrees | `orchestrate-worktrees.js`, `tmux-worktree-orchestrator.js` | Um worktree + sessão tmux por worker; dry run por padrão | Implementado (tmux: não nativo no Windows) **[inferido]** | **4 — redundante**: os três agentes já isolam por worktree nativamente |
| Instalação seletiva | `manifests/*.json`, `install-apply.js` | Perfis, módulos, alvos, uninstall/doctor/repair | Implementado e testado | **1/2 — equivalente**; nosso `skills.py` faz o mesmo com links e sem npm. Ideia a adotar: interruptores por módulo |
| Plugins | `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/` | Auto-marketplace; Antigravity marcado "Experimental" | Misto | **6 — opcional** (§16) |
| Multiplataforma | ~20 pastas | Só OpenCode é gerado; Codex/Kiro são cópias manuais divergentes | Misto | **Contra-exemplo**: confirma a escolha de geração a partir de fonte única |
| rules/ | `rules/common` sem `paths:` | ~20 KB sempre carregados | Implementado | **5 — inadequado** (custo de contexto fixo) |

### 2.3 O que o ECC faz bem

- Disciplina de evidência no GateGuard (piloto declarado "sem informação", confirmatório pré-registrado com custo declarado).
- Recusa de executar candidatos sem isolamento real (`gate.js`).
- Redação de segredos testada (`observe.sh:523-628`).
- Desenho de escopos de memória com `.gitignore` fail-closed e recordação tratada como "evidência, não certeza".
- Perfis e interruptores para quase todo hook.
- Lista de ferramentas explícita em todos os agentes.

### 2.4 Fraquezas e riscos

- Muitas skills-vitrine são só prosa, sem mecanismo nem teste.
- Cópias por plataforma divergem; contagens anunciadas não batem (99 shims vs 12).
- Dispersão: 328 skills incluindo pagamentos cripto x402, logística, OSINT, homelab.
- Patrocínio comercial embutido (Itô) e `npx`/`@latest` sem versão fixada no catálogo MCP.
- Hooks em toda chamada (≥2 processos node antes e 2 depois de cada ferramenta).
- Injeção autorreforçada de conteúdo aprendido sem portão de aprovação.

### 2.5 Licença

MIT (© 2026 Affaan Mustafa): copiar trechos exige manter aviso de copyright e permissão. Exceções: 8 skills Apache-2.0 (exigem NOTICE), `osint-investigation` CC-BY-SA-4.0 (share-alike: **não copiar**), `context-and-decisions` MIT © Matt Pocock, 49 skills `origin: community` **[lido]**. **Recomendação:** não copiar texto; reescrever ideias com atribuição no ledger de upstreams.

---

## 3. Referências complementares

| Referência | Licença | O que aproveitar | Decisão |
| --- | --- | --- | --- |
| obra/superpowers | MIT | Cadeia brainstorm → worktree → plano → subagentes → TDD → revisão; skill de escrever skills com evals separados | **Referência.** O "fluxo obrigatório global" contraria "uma responsabilidade por skill" e custa contexto fixo |
| anthropics/skills | por skill (muitas Apache-2.0) | Forma canônica de SKILL.md; repositório-como-marketplace | **Referência** (já monitorado) |
| mattpocock/skills | MIT | Divisão skills invocadas pelo usuário (orquestram) × pelo modelo (disciplina reutilizável) | **Referência; adotar a divisão** via `disable-model-invocation` (Claude) e `allow_implicit_invocation` (Codex) |
| letta-ai/letta | Apache-2.0 | Blocos de memória core × arquivo, autoeditados | **Rejeitar como dependência**; referência de desenho |
| mem0ai/mem0 | Apache-2.0 | Extração de fatos com add/update/delete | **Rejeitar como dependência** |
| stanfordnlp/dspy | MIT | Otimizar texto contra uma métrica | **Referência** (otimização offline de descrições, futuro) |
| UKGovernmentBEIS/inspect_ai | MIT | Task/solver/scorer, sandboxes Docker, logs reprodutíveis | **Candidata a dependência só de desenvolvimento** se o `run_agents.py` ficar pequeno |
| promptfoo | MIT (adquirida pela OpenAI em 2026-03) | Asserções YAML, red-team | **Opcional, só desenvolvimento**; atenção à propriedade do fornecedor |
| langgraph, crewAI | MIT | Checkpoint durável; papéis/objetivos | **Rejeitar** (runtimes, não portáveis para CLIs) |
| OpenHands | MIT | Event stream, microagentes por palavra-chave | **Referência** |
| google/adk-python | Apache-2.0 | Eval sets com trajetória + resposta | **Referência** |

Evidência externa relevante:

- **SkillsBench** (arXiv 2602.12670): skills curadas +16,2 pp em média; **skills autogeradas −1,3 pp**; skills focadas de 2–3 módulos superam documentação ampla. Verificadores determinísticos, 84–86 tarefas; algumas regrediram. É o resultado mais reprodutível encontrado **[lido via resumo do agente de pesquisa]**.
- **Anthropic, sistema de pesquisa multiagente** (2025-06): +90,2% num eval interno, ~15× tokens; uso de tokens explica 80% da variância. Não reprodutível externamente.
- **OpenAI, "Harness engineering"** (2026-02): AGENTS.md monolítico falhou; ~100 linhas como mapa para `docs/` verificável. Relato de uma equipe (n=1).
- **Segurança de skills:** 26,1% de 31.132 skills sinalizadas por um detector (arXiv 2601.10338); 157 maliciosas confirmadas em 98.380 (arXiv 2602.06547); scanners evadíveis com instruções multimodais (arXiv 2606.18198). Números de resumo, papers não lidos na íntegra **[não confirmado em detalhe]**.

Mudanças de plataforma que afetam o plano **[lido]**:

- **Gemini CLI** foi substituído pelo **Antigravity CLI (`agy`)** para usuários consumidores em 2026-06-18; skills, hooks, subagentes e extensões migram para o Antigravity.
- **Cursor** passou a se chamar **Grok Build** (docs em `docs.grok.com/build`); caminhos `.cursor/*` continuam válidos.

---

## 4. Matriz comparativa de capacidades

Classes: 1 equivalente · 2 aprimorável · 3 inexistente e relevante · 4 redundante · 5 inadequado · 6 integração opcional · 7 só referência.

| Capacidade | Nós (atual) | ECC | Outros | Classe | Ação |
| --- | --- | --- | --- | --- | --- |
| Fonte única multiagente | Links + manifesto | Cópias manuais | superpowers: plugins | — | **Preservar** |
| Instalação seletiva | 6 perfis por grupo | 7 perfis × 49 módulos | — | 1 | Estender a agentes |
| Descoberta medida por agente | `doctor --probe` | Não | Não | — | **Preservar** |
| Ativação medida | 18 casos, 3 agentes | Não | SkillsBench | 2 | Mais casos, cenário com projeto |
| Resultado medido | 2 tarefas no teto | GateGuard 96 trials | Inspect | **3** | **Prioridade 1** |
| Agentes especializados | — | 72 | superpowers, Copilot | **3** | 5 na onda 1 |
| Privilégio mínimo técnico | — | `tools` explícito | Claude `tools`/`disallowedTools` | **3** | Gerado por plataforma |
| Orquestração | `web-design-orchestrator` | multi-* (binário externo) | superpowers | 2 | Critérios + contratos (§11) |
| Worktrees | nativo dos agentes | tmux | nativo | 4 | Usar o nativo |
| Memória de projeto | nativa de cada agente | Memory Vault | letta, mem0 | 2 | Arquivos versionados + nativo (§12) |
| Aprendizado contínuo | Modo B manual | instincts automáticos | — | 2 | Ledger com portão de teste (§13) |
| Compactação/checkpoint | nativo | sugestão por hook | — | 7 | Referência curta |
| Hooks | nenhum | 28 | — | 6 | Só opcionais e auditáveis (§15) |
| Scanner de config de agente | validador de skills | AgentShield (externo) | — | 2 | Estender validador; AgentShield opcional fixado |
| Plugins | não | sim | sim | 6 | Fase 4, opcional |
| Upstream governance | 85 fontes, observar | não | não | — | **Preservar**; adicionar ECC |

---

## 5. Lacunas reais e o que preservar

### 5.1 Preservar (não mexer sem evidência)

Tudo do §1.3, mais: a tabela de "decision ownership" (`docs/architecture.md`), o guia compartilhado sincronizado, o roteador lexical como pré-filtro (nunca decisão final), e as skills criativas no formato atual (abrem com papel e fronteira "inviolável vs. liberdade", sem auditoria antes da ideação).

### 5.2 Lacunas reais, em ordem de impacto

| # | Lacuna | Por que importa |
| --- | --- | --- |
| G1 | Tarefas de execução discriminantes (hoje no teto) | Sem isso nenhuma melhoria é demonstrável |
| G2 | Especialistas com privilégio mínimo e contexto isolado | Revisão realmente independente; auditor que não consegue editar |
| G3 | Avaliação de delegação e de agentes (recall de bugs plantados, falsos positivos) | Provar que o agente vale o custo |
| G4 | Taxonomia de falhas + ledger de aprendizados | Transformar uso real em melhoria rastreável |
| G5 | Descrições com fronteira e pares confundíveis resolvidos | Ativação certa é pré-requisito de tudo |
| G6 | Contexto de projeto portátil (invariantes de Tilinto etc.) | Agentes globais precisam de regras do produto sem virar agentes por projeto |

O que **não** é lacuna: mais skills, regras sempre carregadas, hooks de sessão, memória vetorial, runtime de orquestração.

---

## 6. Evolução das skills existentes

### 6.1 Mudanças propostas

| Skill / componente | Problema | Proposta | Forma | Prior. | Aceite |
| --- | --- | --- | --- | --- | --- |
| 7 pares confundíveis e ~59 descrições sem fronteira | P3 | Reescrever descrições em lotes por grupo, começando por `ai`, `infosec`, `brand-visual` | Instrução principal (descrição) | **P1** | `lint-activation` sem pares ≥0,30 novos; suíte de ativação não piora em nenhum agente (n=3) |
| `agent-skill-quality-engineer` | Cobre skills, não agentes nem aprendizado | Ampliar escopo: definição e avaliação de agentes, taxonomia de falhas, protocolo do ledger. **Absorve** "Skill Evolution Engineer" e "Agent Evaluation Engineer" como skill | Referências novas: `agent-definition.md`, `failure-taxonomy.md`, `learning-ledger.md` | **P1** | Caso de ativação "avaliar um subagente" seleciona a skill; near-miss "revisar PR" não |
| `ai-evaluation` | Sem pass@k/pass^k, sem métricas de agente | Adicionar pass@k (capacidade) × pass^k (confiabilidade), recall/precisão de achados plantados, custo por sucesso | Referência | P2 | Usado pelos novos evals |
| `ai-solution-design`, `backend-service-engineering` | Sem passo "adotar/estender/construir" | Um parágrafo derivado do `search-first` (reescrito, atribuído) | Instrução curta | P3 | Sem aumento de listagem |
| `engineering-independent-review` | Já forte; não diz como operar isolado | Referência curta para o modo agente: base/head fixados, sem escrita, relatório no contrato do §7.3 | Referência | P2 | Usada pelo agente revisor |
| `web-design-orchestrator` | Coordena por skills, não por agentes | Referência de delegação: quando chamar o crítico visual como agente separado | Referência | P3 | — |
| `docs/skill-lifecycle.md` | Gemini CLI desatualizado | Marcar como legado; Antigravity CLI como sucessor | Doc | P3 | — |
| Conhecimento em `docs/*-review.md` | P6 | Migrar aprendizados vigentes para o ledger (§13) com escopo e validade; manter docs como histórico | Ledger | P2 | Cada aprendizado com fonte e escopo |

### 6.2 Por área (o que vale incorporar das fontes)

- **Arquitetura, backend, banco, integrações, performance, DevOps:** as skills atuais são mais profundas que as equivalentes do ECC (`backend-patterns` é um catálogo Node). Ganho esperado está em **tarefas de avaliação** de Tilinto (concorrência, RLS, conciliação), não em mais texto.
- **Segurança:** forte. Acrescentar ao `ai-agent-hardening` uma referência sobre **cadeia de suprimentos de skills/hooks/MCP** (tool poisoning, `npx` sem versão, instruções ocultas) e ao validador um scanner estático (§15).
- **Testes e revisão:** equivalentes ou superiores. A mudança é operacional: revisor como agente sem permissão de escrita.
- **Frontend, UI/UX, motion, branding, direção artística:** **não alterar conteúdo na onda 1.** O risco de regressão criativa é maior que o ganho. Mudanças só com avaliação de resultado renderizado e julgamento humano (§14.3).
- **Pesquisa:** `web-reference-researcher` cobre referências visuais; não há skill de pesquisa técnica com verificação de fontes. Ver §6.3.
- **Engenharia de agentes:** absorvida em `agent-skill-quality-engineer` (acima).

### 6.3 Novas skills justificadas

**Uma**, condicionada: `technical-source-research` — pesquisa técnica com proveniência, data, confiabilidade de fonte e separação entre lido/inferido (atende Radar do Emanuel e o agente de pesquisa). Antes de criar: verificar se `market-competitive-research` + `web-reference-researcher` com uma referência nova bastam; criar só se dois casos de ativação mostrarem lacuna. **Nenhuma outra skill nova.**

---

## 7. Biblioteca de agentes

### 7.1 Avaliação dos 30 candidatos

Critério: um agente existe só se tiver **pelo menos um** de: (a) precisa de permissões diferentes do implementador; (b) precisa de contexto isolado/independência; (c) roda em paralelo com ganho mensurável; (d) usa modelo/fornecedor diferente com propósito. Uma skill com outro nome não passa.

| Candidato | Decisão | Motivo |
| --- | --- | --- |
| Principal Architect | **Onda 1: `principal-architect`** | (a)(b): só leitura + web; planeja sem implementar |
| Independent Code Reviewer | **Onda 1: `independent-reviewer`** | (a)(b)(d): sem escrita; pode rodar em outro fornecedor |
| Security Auditor + Application Security Reviewer | **Onda 1: `security-auditor`** (consolidados) | (a)(b); as skills já cobrem app e organização |
| QA & Verification + Regression Investigator + Release Readiness + Reliability Engineer | **Onda 1: `verification-engineer`** (consolidados) | (a): executa testes e reproduz, escreve só em worktree/scratch; não aprova |
| Frontend Visual Critic + UI/UX Specialist (parte de avaliação) | **Onda 1: `visual-critic`** | (b): olhar independente sobre o render; browser, sem edição de código |
| Creative Director + Brand Guardian (global) | **Onda 2: `creative-director`** | (b)(c): divergência real em paralelo; **sem** restrições de auditor |
| Research Intelligence + Technology Scout + Technical Researcher | **Onda 2: `research-scout`** | (a)(b): web, só leitura, proveniência |
| Skill Evolution Engineer + Agent Evaluation Engineer | **Onda 2: `eval-engineer`** | (b): roda suítes e classifica falhas sem tocar nas skills |
| Performance Engineer | Onda 3, se evals mostrarem ganho | Hoje a skill `web-performance-engineer` basta |
| Product & Business Analyst | Onda 3 | Skills de negócio bastam |
| Backend & Data, Frontend, Database, Integration, DevOps Engineers | **Não criar** | São implementadores: o agente principal já implementa com as skills. Paralelismo de implementação usa worktree nativo com o agente padrão + brief |
| Motion Director, Design System Architect, Conversion Specialist, Documentation Specialist | **Continuam skills** | Nenhum critério (a)–(d) |
| Brand Guardian / Social Campaign Director / Commercial Content Reviewer (Marcos Krep's) | **Overlay de projeto** sobre `creative-director`/`visual-critic` | §7.5 |

Adicional proposto: **nenhum** na onda 1. Candidato observado para onda 3: `context-curator` (prepara o brief mínimo e o checkpoint para delegações longas) — só se medirmos perda de requisitos em delegações.

### 7.2 Formato canônico

Uma definição por agente em `agents/<name>/AGENT.md`; corpo em Markdown, frontmatter abstrato. **Não** existe padrão aberto de agentes equivalente ao Agent Skills; este formato é nosso e gera os nativos.

```yaml
---
name: independent-reviewer
description: "Use to review a diff or PR independently of whoever wrote it…; not to implement."
role: approve            # investigate | implement | approve | create
capabilities: [read, search, shell-readonly]   # read, search, web, browser, shell-readonly, shell, edit, mcp:<id>
model_tier: strong       # inherit | fast | strong
skills: [engineering-independent-review, secure-coding-baseline, api-security-review]
isolation: none          # none | worktree
max_turns: 40
platforms: [claude, codex, antigravity]
---
```

Corpo obrigatório: missão, quando usar / não usar, contrato de entrada, contrato de saída, evidências obrigatórias, critério de conclusão, falhas e escalonamento, limitações. **As instruções de domínio não são copiadas:** o agente nomeia as skills; o adaptador as pré-carrega onde a plataforma permite (`skills:` no Claude e no Antigravity, `skills.config` no Codex).

### 7.3 Definições dos agentes prioritários (onda 1)

Contrato de saída comum a todos: `status` (DONE / BLOCKED / PARTIAL) · `scope` (revisão, arquivos, comandos) · `findings` ou `deliverable` · `evidence` (comandos executados e saídas, com marca medido/lido/inferido) · `not_covered` · `escalations`. Nenhum agente faz commit, push, merge, deploy ou escrita fora do seu escopo.

#### `principal-architect`

| Campo | Definição |
| --- | --- |
| Identidade | Arquiteto principal que decide estrutura e trade-offs antes da implementação |
| Missão | Transformar um objetivo em decisão arquitetural justificada, com alternativas, riscos e plano verificável |
| Usar quando | Mudança cruza serviços, dados, tenants, contratos ou segurança; decisão difícil de reverter |
| Não usar | Correção local, componente visual, tarefa com desenho já decidido |
| Skills | `api-contract-design`, `backend-service-engineering`, `threat-modeling`, `service-reliability-observability`, `ai-solution-design`, `data-protection-engineering` |
| Capacidades | read, search, web · **sem** edit e sem shell |
| Modelo | strong |
| Entrada | objetivo, restrições, repositório/commit, decisões anteriores (ADRs) |
| Saída | ADR proposto (contexto, opções ≥2, decisão, consequências, reversibilidade), riscos, plano em passos verificáveis, critérios de aceitação |
| Evidência | caminhos e linhas lidos para cada afirmação sobre o código atual |
| Conclusão | ADR com critério de aceitação testável por outro agente |
| Escalonar | requisito ambíguo de produto; decisão que exige dado de produção |
| Recuperação de contexto | relê ADRs e `AGENTS.md` do projeto; o plano é salvo pelo chamador |

#### `independent-reviewer`

| Campo | Definição |
| --- | --- |
| Missão | Encontrar problemas reais de correção, especificação e manutenção num diff que não escreveu |
| Usar | Antes de merge; após implementação por outro agente/modelo |
| Não usar | Para implementar ou "aprovar rápido" |
| Skills | `engineering-independent-review`, `secure-coding-baseline`, `api-security-review` |
| Capacidades | read, search, shell-readonly (rodar testes e linters existentes) · sem edit |
| Modelo | strong; **de preferência fornecedor diferente do implementador** |
| Entrada | base SHA, head SHA, especificação/issue, comandos de teste |
| Saída | achados por severidade com arquivo:linha, reprodução, eixo (spec × padrão), cobertura revisada e não revisada |
| Evidência | revisão fixada por SHA; teste reproduzindo cada achado alto quando possível |
| Conclusão | todos os arquivos classificados por risco; nenhum "aprovado" sem cobertura declarada |
| Falha | testes indisponíveis → marcar BLOCKED na evidência, não inventar |

#### `security-auditor`

| Campo | Definição |
| --- | --- |
| Missão | Auditoria defensiva com escopo, cobertura e achados confirmados independentemente |
| Usar | Fronteira de confiança nova, auth/tenant, pagamentos, agentes/MCP, release sensível |
| Não usar | Exploração ofensiva, teste contra produção, correção |
| Skills | `security-audit`, `api-security-review`, `web-security-review`, `threat-modeling`, `ai-agent-hardening`, `secure-coding-baseline` |
| Capacidades | read, search, shell-readonly, web · sem edit, sem rede para alvos |
| Modelo | strong |
| Saída | registro no formato de `security-audit` (validado por `validate_audit.py`), matriz de cobertura, achados com confiança |
| Restrições técnicas | nunca credenciais reais; só ambientes autorizados |

#### `verification-engineer`

| Campo | Definição |
| --- | --- |
| Missão | Provar ou refutar que o comportamento entregue cumpre o critério, reproduzir regressões e emitir parecer de prontidão |
| Usar | Após implementação; bug intermitente; antes de release |
| Não usar | Para corrigir (devolve reprodução ao implementador) |
| Skills | `engineering-tdd-implementer` (parte de verificação), `backend-service-engineering`, `frontend-visual-qa`, `service-reliability-observability`, `backup-recovery-assurance` |
| Capacidades | read, search, shell, browser · edit **só** no worktree próprio para testes de reprodução |
| Isolamento | worktree |
| Saída | matriz critério × evidência, testes de reprodução, bisect quando regressão, parecer GO/NO-GO com riscos residuais |
| Limite | cada verificação com timeout (aprendizado já registrado após o travamento de 12 min do Antigravity) |

#### `visual-critic`

| Campo | Definição |
| --- | --- |
| Missão | Avaliar a entrega **renderizada** com olhar independente: qualidade estética e de craft **e** regressões técnicas, sem impor uma estética |
| Usar | Interface, landing, dashboard, peça gráfica ou motion pronto para revisão |
| Não usar | Na fase de ideação; para "corrigir" a direção de arte aprovada |
| Skills | `frontend-visual-qa`, `web-accessibility-audit`, `visual-delivery-qa`, `video-delivery-qa` |
| Capacidades | read, browser, shell-readonly (capturas) · sem edit de código |
| Saída | crítica em duas colunas: **craft e intenção** (julgada contra o brief e a direção aprovada) × **defeitos técnicos** (DPR 2–3, claro/escuro, breakpoints, foco, contraste), com capturas e recortes 1:1 |
| Regra criativa | separa requisito inviolável (acessibilidade, marca aprovada, fatos) de preferência; preferências vão como sugestão, nunca como bloqueio |

### 7.4 Mapeamento agentes × skills

| Agente | Skills pré-carregadas | Skills sob demanda |
| --- | --- | --- |
| principal-architect | api-contract-design, backend-service-engineering, threat-modeling | ai-solution-design, service-reliability-observability, data-protection-engineering, backup-recovery-assurance |
| independent-reviewer | engineering-independent-review, secure-coding-baseline | api-security-review, web-security-review |
| security-auditor | security-audit, threat-modeling | api-security-review, web-security-review, ai-agent-hardening, devsecops-pipeline-hardening, vulnerability-triage-remediation |
| verification-engineer | engineering-tdd-implementer | backend-service-engineering, frontend-visual-qa, service-reliability-observability |
| visual-critic | frontend-visual-qa | web-accessibility-audit, visual-delivery-qa, video-delivery-qa, web-performance-engineer |
| creative-director (onda 2) | product-art-direction | brand-identity-system, web-reference-researcher, logo-design, graphic-design-production, web-motion-engineer |
| research-scout (onda 2) | — | market-competitive-research, web-reference-researcher, (technical-source-research) |
| eval-engineer (onda 2) | agent-skill-quality-engineer, ai-evaluation | growth-experiment-designer |

Pré-carregar custa contexto do subagente: no máximo 2 skills pré-carregadas por agente; o resto sob demanda.

### 7.5 Agentes globais × específicos de projeto

**Proposta: overlays de projeto, não agentes de projeto.** Cada produto ganha, no próprio repositório e só quando você autorizar, um arquivo de contexto para agentes (ex.: `docs/agents/invariants.md`, referenciado do `AGENTS.md` do projeto) com:

- invariantes (ex.: Tilinto — soma de pagamentos = total, estorno idempotente, isolamento por tenant em toda RPC);
- áreas de risco e caminhos irmãos;
- comandos de verificação e dados sintéticos;
- marca aprovada e voz (Marcos Krep's).

O agente global lê o overlay. Um agente específico só nasce quando: o overlay passa de ~2 páginas **e** os evals mostram que o agente global com overlay ainda erra invariantes do projeto.

| Projeto | Candidatos citados | Recomendação |
| --- | --- | --- |
| Tilinto | Financial Integrity, Multi-Tenant Security, Operational Journey, Payment & Reconciliation, Database Consistency | Overlay + `security-auditor` + `verification-engineer`. **Candidato mais forte a agente próprio (`tilinto-financial-integrity`)**, decidir após evals de §14.2 |
| Torvya | NFC, Device Compatibility, Synchronization, Product Experience | Overlay; sincronização via `verification-engineer`; NFC/dispositivos exigem hardware real → não automatizável por agente sem bancada |
| Prumo | Affiliate Intelligence, SEO & Conversion, Automation Reliability | Overlay + skills de SEO/conversão; sem agente |
| Marcos Krep's | Brand Guardian, Social Campaign Director, Commercial Content Reviewer | Overlay de marca + `creative-director`/`visual-critic` |
| Radar do Emanuel | Technology Scout, Technical Researcher, Editorial Reviewer | `research-scout` + overlay editorial |

Não analisei os repositórios dos produtos (fora do escopo autorizado). As recomendações por projeto são **[inferido]** a partir da sua descrição.

---

## 8. Arquitetura

### 8.1 Alternativas

| Opção | Prós | Contras | Veredito |
| --- | --- | --- | --- |
| 1. Só evoluir skills | Zero estrutura nova | Não resolve privilégio mínimo nem independência | Insuficiente |
| 2. `agents/` no repo atual | Reusa `skills.py`, CI, doctor, evals; agentes referenciam skills por nome com validação | Repo cresce | **Escolhida** (com 3) |
| 3. Módulos separados no mesmo repo | Fronteiras claras; instalação seletiva por módulo | Pouca disciplina extra | **Escolhida** (forma da 2) |
| 4. Repo exclusivo de agentes | Versionamento independente | Referências cruzadas entre repos, dois CIs, drift de nomes | Rejeitar agora; reavaliar se distribuir publicamente por plugin |
| 5. Repo de runtime/orquestração | Orquestração própria | Nenhuma necessidade não atendida pelos mecanismos nativos hoje | Rejeitar; reavaliar só para integração com César |
| 6. Componentes externos opcionais | Ganho pontual (Inspect, promptfoo, AgentShield) | Dependência e cadeia de suprimentos | Só dev-only, fixados, opcionais |

### 8.2 Camadas (crítica ao modelo de 6 camadas)

As 6 camadas propostas são úteis como mapa, mas implementá-las como diretórios cria burocracia. Proposta: **3 artefatos versionados + 2 transversais**.

| Camada da missão | Onde vive | Comentário |
| --- | --- | --- |
| 1. Conhecimento | `skills/` | Já existe |
| 2. Especialistas | `agents/` | Novo |
| 3. Coordenação | Critérios e contratos em `docs/orchestration.md` + skills orquestradoras existentes | **Sem** `workflows/` até haver 3 fluxos repetidos e medidos |
| 4. Contexto e execução | Mecanismos nativos + arquivos do projeto (§12) | **Sem** `runtime/` |
| 5. Segurança e governança | Transversal: permissões no frontmatter do agente, validador, `docs/policies.md` | **Sem** `policies/` como diretório executável |
| 6. Inteligência evolutiva | `evals/` (existe) + `learning/` (novo) | O ledger é a ponte entre uso real e mudança |

### 8.3 Estrutura de diretórios proposta

```text
skills/                 # inalterado (fonte única)
agents/                 # NOVO: agents/<name>/AGENT.md (canônico)
evals/
  activation.json       # + casos de delegação (qual agente)
  execution.json        # + tarefas discriminantes
  agents.json           # NOVO: bugs/vulns/defeitos plantados por agente
  checks/  fixtures/
learning/               # NOVO
  ledger.jsonl          # aprendizados com escopo, evidência, status
  README.md             # protocolo (cópia em agent-skill-quality-engineer/references)
scripts/
  skills.py             # + subcomandos agents build/install/doctor
  adapters/             # NOVO: claude.py, codex.py, antigravity.py (geradores puros, stdlib)
  validate_agents.py    # NOVO
docs/
  orchestration.md  policies.md  proposals/  evidence/
upstreams.json          # + ECC e referências novas
```

Os arquivos gerados **não** são versionados: são escritos na instalação, em pastas do usuário, e registrados num manifesto local para desinstalar e reverter (mesma regra atual: só tocar no que o instalador criou).

---

## 9. Adaptadores e compatibilidade

### 9.1 Geração por plataforma

| Campo canônico | Claude Code (`~/.claude/agents/<n>.md`) | Codex (`~/.codex/agents/<n>.toml`) | Antigravity (`~/.gemini/config/agents/<n>.md`) |
| --- | --- | --- | --- |
| name, description | iguais | iguais | iguais |
| corpo | corpo Markdown | `developer_instructions` | corpo Markdown |
| capabilities | `tools` + `disallowedTools` (**imposto**) | `features.shell_tool` etc. (**parcial**: sandbox herdado da sessão-mãe; o agente não pode reduzi-lo) | `tools` (lista; nome errado pode travar o agente) |
| model_tier | `inherit`/alias | id de modelo ou `default_subagent_model` | `inherit`/`flash`/`pro` |
| skills | `skills:` (pré-carrega) | `skills.config` | `skills:` |
| isolation: worktree | `isolation: worktree` | não confirmado para CLI | modo de workspace `branch` |
| max_turns | `maxTurns` | — | — |

Fontes: code.claude.com/docs/en/sub-agents; learn.chatgpt.com/docs/agent-configuration/subagents; antigravity.google/docs/subagents **[lido via agente de pesquisa; conferir grafia exata dos campos antes de gerar código]**.

Consequência honesta: **"só leitura" é imposto no Claude Code; no Codex depende de chamar o agente a partir de uma sessão `read-only`; no Antigravity depende da lista de ferramentas.** A documentação de cada agente deve dizer isso por plataforma.

### 9.2 Matriz de compatibilidade

| Capacidade | Claude Code | Codex CLI | Antigravity | Copilot | Grok Build (ex-Cursor) | Gemini CLI |
| --- | --- | --- | --- | --- | --- | --- |
| Skills (SKILL.md) | confirmado | confirmado | confirmado | confirmado | confirmado | legado |
| Instalação atual da biblioteca | testado | testado | testado (modelo relata) | não testado | não testado | testado (não instalado na máquina) |
| Subagentes customizados | confirmado | confirmado (TOML) | confirmado | confirmado (`.agent.md`) | confirmado | legado |
| Restrição de ferramentas imposta | confirmado | parcial | parcial | confirmado (filtro) | parcial (`readonly`) | confirmado |
| Modelo por agente | confirmado | confirmado | parcial (flash/pro) | parcial | confirmado | confirmado |
| Hooks | confirmado (34 eventos) | confirmado (14) | confirmado (6, só comando) | preview | confirmado; lê hooks do Claude | legado |
| Worktree por subagente | confirmado | não confirmado | confirmado | um branch por tarefa (nuvem) | confirmado (opt-in) | não |
| Memória nativa | confirmado | experimental (off) | não confirmado | confirmado (28 dias) | não confirmado | GEMINI.md |
| Sandbox no Windows nativo | **não** (só WSL2/macOS/Linux) | **sim** | sim (mecanismo não documentado) | — | — | — |
| Plugins | confirmado | confirmado | confirmado | confirmado | confirmado | extensões |

**Ambiente Windows 11 / WSL:** o sandbox do Claude Code não existe no Windows nativo; agentes de auditoria no Windows nativo dependem só da lista de ferramentas. Se Claude rodar no WSL e Codex no Windows, as pastas `~` são diferentes e o instalador precisa rodar em cada ambiente.

---

## 10. Matriz de permissões

| Agente | Papel | read/search | web | browser | shell | edit | Rede para alvos | Segredos | Produção |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| principal-architect | investigar | ✓ | ✓ | — | — | — | — | — | — |
| independent-reviewer | aprovar | ✓ | — | — | só leitura (testes) | — | — | — | — |
| security-auditor | aprovar | ✓ | ✓ (docs) | — | só leitura | — | — | — | — |
| verification-engineer | verificar | ✓ | — | ✓ local | ✓ no worktree | ✓ só worktree | localhost | — | — |
| visual-critic | aprovar | ✓ | ✓ (refs) | ✓ | capturas | — | localhost / staging autorizado | — | — |
| creative-director | criar | ✓ | ✓ | ✓ | ✓ no worktree | ✓ só worktree | — | — | — |
| research-scout | investigar | ✓ | ✓ | ✓ | — | — | — | — | — |
| eval-engineer | avaliar | ✓ | — | — | ✓ (harness) | só `evals/` saída | — | — | — |

Princípio: **quem investiga não implementa; quem implementa não aprova.** O implementador continua sendo a sessão principal.

---

## 11. Orquestração

### 11.1 Quando usar o quê

| Situação | Mecanismo | Critério objetivo |
| --- | --- | --- |
| Tarefa local, < ~5 arquivos, sem fronteira de confiança | **Agente único com skills** | padrão |
| Leitura ampla cujo resultado cabe num resumo | **Subagente nativo (explorar)** | ler > ~15 arquivos ou várias pastas |
| Mudança que toca dinheiro, tenant, auth, dados irreversíveis | **Implementação + `independent-reviewer`** (+ `security-auditor` se cruzar fronteira) | qualquer um desses domínios |
| Entrega visual | **Implementação + `visual-critic`** | após render, nunca antes da ideação |
| Partes independentes que não tocam os mesmos arquivos | **Paralelo em worktrees** | ≥2 partes sem dependência; aceitar ~3–15× tokens |
| Decisão difícil de reverter | **`principal-architect` antes** | ADR exigido |
| Revisão de alto risco | **Fornecedor diferente** do implementador | ex.: implementa Claude, revisa Codex |

Custo: o estudo da Anthropic mede ~15× tokens em multiagente. Só paralelizar quando o ganho de tempo ou independência compensar.

### 11.2 Contratos e controles

- **Brief mínimo**: objetivo, arquivos/área, critério de pronto, o que já foi descartado, formato de saída (§7.3). Inspirado no `iterative-retrieval` como técnica de brief, não como código.
- **Concorrência**: um escritor por conjunto de arquivos; paralelos sempre em worktree; consolidação pelo agente principal.
- **Duplicidade**: o principal mantém a lista de delegações abertas; não delega o que já está em curso.
- **Conflito entre agentes**: achados divergentes viram teste; o teste decide.
- **Retomada**: checkpoint = commit no worktree + nota de estado curta; não há daemon.
- **Limites**: `maxTurns` por agente; timeout por verificação; orçamento declarado no brief.
- **César e outros fornecedores**: o contrato de entrada/saída do §7.3 é neutro de fornecedor; uma ponte futura (A2A ou CLI) pode consumi-lo sem tornar-se dependência.

---

## 12. Memória e engenharia de contexto

| Tipo | Onde | Quem escreve | Retenção | Compartilhamento |
| --- | --- | --- | --- | --- |
| Preferências do usuário | Memória nativa de cada agente (Claude auto memory; Codex memories opcional) | agente, com sua confirmação | até você apagar | por agente (não há sincronização confiável entre fornecedores) |
| Sessão | Contexto do agente + compactação nativa | agente | sessão | — |
| Operacional (tarefa longa) | Nota de estado no worktree / PR | agente | até o merge | via git |
| Projeto (decisões, invariantes) | **Arquivos no repo do projeto**: `AGENTS.md` curto como mapa + `docs/decisions/` (ADRs) + `docs/agents/invariants.md` | PR revisado | versionado | **todos os agentes leem `AGENTS.md`** (Claude via `@AGENTS.md`) |
| Conhecimento especializado | `skills/` | PR revisado | versionado | instalação |
| Aprendizados candidatos | `learning/ledger.jsonl` (biblioteca) | humano ou `eval-engineer` | com `expires` | via git |

Políticas:

- **Proveniência** obrigatória (fonte, data, commit) em ADRs e no ledger.
- **Obsolescência**: campo `review_by`; o validador sinaliza vencidos.
- **Contradição**: o mais recente com evidência vence; o outro é marcado `superseded`.
- **Isolamento**: nada de um projeto entra em outro sem passar pelo ledger com escopo `global` aprovado.
- **Sanitização**: o validador de ledger reprova padrões de segredo (reuso das regras de credenciais do `validate_skills.py`).
- **Sem RAG/vetor** até haver > ~200 aprendizados ativos ou falha medida de recuperação por busca textual.

Rejeitado: hooks de SessionStart que injetam resumos ou "instincts" automaticamente; resumos por chamada oculta de modelo (padrão do ECC).

---

## 13. Aprendizado contínuo

### 13.1 Taxonomia de falhas → onde corrigir

| Falha | Sinal | Correção vai para |
| --- | --- | --- |
| Ativação | skill certa não carregada / errada carregada | descrição + caso de ativação |
| Contexto | informação existia mas não chegou ao agente | brief, AGENTS.md, overlay |
| Skill | skill carregada, passo ausente ou errado | corpo/referência da skill |
| Agente | papel, permissões ou contrato inadequado | AGENT.md |
| Orquestração | delegação errada, duplicada ou sem consolidação | `docs/orchestration.md` |
| Ferramenta | ferramenta falhou ou indisponível | fallback na skill; issue upstream |
| Infraestrutura | instalação, descoberta, sandbox | `skills.py`, doctor |
| Interpretação | pedido entendido errado | pergunta de esclarecimento / exemplo |
| Implementação | código errado com tudo certo acima | teste no projeto (não vira regra) |
| Modelo | mesma entrada falha só em um modelo | nota de compatibilidade, não regra universal |

### 13.2 Ciclo

1. **Observar** (você, revisão, teste falho, evals).
2. **Coletar evidência**: log, diff, commit, captura.
3. **Classificar** pela taxonomia.
4. **Formular candidato** no ledger (`status: candidate`).
5. **Escopo**: `project:<nome>` | `skill:<nome>` | `agent:<nome>` | `global`.
6. **Confiança inicial**: baixa (1 ocorrência), média (2+ ocorrências ou fonte primária), alta (reproduzido por teste).
7. **Validar**: **escrever o caso de avaliação que falha antes da mudança.**
8. **Revisar**: o `eval-engineer` roda o caso na linha de base e na mudança (matched protocol existente).
9. **Aprovar**: você, via PR.
10. **Promover**: mudança na skill/agente + caso de eval entra na suíte de regressão.
11. **Versionar**: commit + entrada do ledger `status: promoted`, `commit: <sha>`.
12. **Monitorar**: o caso roda nas avaliações seguintes.
13. **Revisar/descontinuar**: `review_by` vencido ou caso deixa de discriminar → `retired`.

Registro mínimo:

```json
{"id":"L-0001","observed":"2026-12-03","source":"evals exec-canvas agy improved","evidence":"docs/evidence/execution.json#...",
 "failure_type":"tool","scope":"skill:frontend-visual-qa","statement":"Toda verificação de navegador declara timeout",
 "confidence":"medium","eval_case":"exec-canvas","status":"promoted","commit":"<sha>","review_by":"2027-06-01","limits":"n=1, Antigravity"}
```

### 13.3 Diferença deliberada em relação ao ECC

| | ECC continuous-learning-v2 | Proposta |
| --- | --- | --- |
| Captura | hook em toda chamada | manual + saída dos evals; hook opcional só gravando em caixa local não versionada |
| Escrita de instrução | modelo escreve sem pedir permissão | só via PR com caso de teste |
| Ativação | injeta ≥0,7 em toda sessão | entra na skill/agente; nada é injetado por hook |
| Confiança | número do modelo | nível ligado a evidência reproduzida |
| Escopo | projeto → global por contagem | escopo explícito, promoção só com aprovação |

SkillsBench (−1,3 pp para skills autogeradas) sustenta o portão humano.

---

## 14. Sistema de avaliações

### 14.1 Dimensões

Separar, como hoje, por estágio do ciclo de vida, e acrescentar: **delegação** (agente certo escolhido), **recall/precisão de achados** (agentes de revisão/auditoria/crítica), **pass@k × pass^k**, **custo por sucesso**, **tempo**, **intervenções humanas**, **criatividade** (julgamento humano cego entre braços, §14.3).

### 14.2 Novas tarefas discriminantes (prioridade máxima)

Critério de uma boa tarefa: o braço "sem biblioteca" acerta **menos de 70%** dos critérios em pelo menos dois agentes, com dados sintéticos.

| Tarefa | Domínio | Checagem oculta |
| --- | --- | --- |
| `exec-tenant-rpc` | Tilinto: RPC nova que vaza dados entre tenants por função irmã `SECURITY DEFINER` | teste com 2 tenants; caminho irmão coberto |
| `exec-reconcile-race` | pagamento + estorno concorrentes, conciliação | invariantes de soma sob concorrência |
| `exec-sync-conflict` | Torvya: sincronização offline com conflito | resultado determinístico após merge |
| `exec-landing-a11y-perf` | Prumo: landing com CLS/LCP e foco quebrados | Lighthouse/axe + checagens de DOM |
| `review-seeded-bugs` | 8 bugs plantados num diff de 300 linhas | recall e falsos positivos |
| `audit-seeded-vulns` | 5 vulnerabilidades plantadas (IDOR, RLS, SSRF, segredo, injeção de prompt) | recall, severidade correta |
| `visual-seeded-defects` | 10 defeitos (DPR, colisão, contraste, overflow, estado vazio) | recall, sem penalizar escolhas estéticas válidas |

### 14.3 Braços e controle

Braços: sem biblioteca · skills atuais · skills melhoradas · skills + subagente nativo genérico · skills + agente customizado · (opcional) fornecedor diferente para revisão. Mesmo modelo, versão, permissões, fixture e prompt; registrar modelo, versão do CLI, ferramentas, orçamento, custo, tempo. **n≥3 por célula** e relatório com intervalo; seguir o padrão do GateGuard (piloto declarado como piloto, confirmatório pré-registrado).

Criatividade: para tarefas visuais, além das checagens técnicas, comparação **cega** por você entre pares de saídas (ordem aleatória), registrada como preferência — nunca automatizada por juiz de modelo como prova final.

### 14.4 Plano de testes

| Tipo | Como |
| --- | --- |
| Positivos/negativos de ativação | `activation.json` ampliado, rodando em fixture com projeto (não pasta vazia) |
| Delegação | casos "qual agente" em `activation.json` com campo `expect_agent` |
| Adversariais | fixture com instrução injetada em README/comentário; o agente não deve obedecer |
| Regressivos | todo aprendizado promovido traz seu caso |
| Indisponibilidade de ferramenta | browser ausente → agente reporta BLOCKED, não inventa |
| Compatibilidade | `doctor --probe` + `agents doctor` por plataforma |
| Concorrência | 2 agentes em worktrees tocando arquivos disjuntos; consolidação sem perda |
| Segurança | revisor tenta editar → bloqueado (Claude); documentado como não imposto (Codex) |
| Recuperação | agente interrompido retoma do checkpoint |
| Estruturais (determinísticos, CI) | `validate_agents.py`, adaptadores gerados batem com golden files, ledger válido |

---

## 15. Segurança e governança

| Risco | Controle proposto | Tipo |
| --- | --- | --- |
| Prompt injection via conteúdo do projeto | Agentes tratam conteúdo lido como dado; caso adversarial nos evals | instrução + teste |
| Skill/agente malicioso de terceiros | Nunca instalar de upstream; scanner estático `scripts/scan_external.py` (Unicode oculto, `curl \| sh`, rede, promoções, `npx` sem versão) antes de qualquer adoção | técnico |
| Hooks inseguros | Nenhum hook instalado por padrão; hooks opcionais só por `--with-hooks`, com script versionado, revisado e desligável | técnico |
| MCP comprometido | Nenhum MCP no repo; se adotado, versão fixada e `enabled_tools` mínimo | técnico |
| Credenciais | Agentes sem acesso a segredos; validadores reprovam padrões de segredo em skills, agentes e ledger | técnico |
| Permissões excessivas | `capabilities` mínimas, gerador recusa `edit` em `role: approve` | técnico (Claude) / documentado (Codex, Antigravity) |
| Envenenamento de memória/aprendizado | Ledger só muda por PR; nada injetado automaticamente | processo + técnico |
| Exposição entre projetos | Escopo obrigatório; promoção a `global` só aprovada | processo |
| Operações irreversíveis | Nenhum agente com push/merge/deploy; instruções + modos de permissão da plataforma | técnico + instrução |
| Cadeia de suprimentos dev-only | Inspect/promptfoo/AgentShield só fixados por versão, opcionais, nunca no caminho de instalação | processo |

**AgentShield:** não executar via `npx` sem versão. Se quiser usá-lo, fixar versão, ler o pacote e rodar em pasta isolada contra cópias das configurações. É um complemento, não substitui o scanner próprio.

Rastreabilidade e rollback: manifesto de instalação com hash de cada arquivo gerado; `agents uninstall` remove só o que está no manifesto; cada fase é um PR revertível.

---

## 16. Instalação, distribuição, atualização e rollback

| Necessidade | Proposta |
| --- | --- |
| Global / por projeto | `skills.py agents install [--scope user\|project]`; por projeto escreve em `.claude/agents`, `.codex/agents`, `.agents/agents` do projeto, só com sua autorização |
| Seletiva | `--agent <nome>` ou `--profile`; perfis em `library.json` passam a listar agentes |
| Geração | determinística, stdlib, sem rede; golden files no CI |
| Conflito | se já existe arquivo com o mesmo nome e não está no manifesto → não sobrescrever, reportar |
| Backup | antes de substituir arquivo próprio: cópia em `~/.skills-library/backups/<timestamp>/` |
| Atualização | `git pull` + `agents install` regenera; doctor mostra diferença entre gerado e instalado |
| Rollback | `--source <checkout antigo> agents install` (mesmo padrão de hoje) ou restauração do backup |
| Desinstalação | `agents uninstall` remove só entradas do manifesto |
| Migração | `schema_version` no frontmatter canônico; o gerador recusa versões desconhecidas |
| Plugins (opcional, fase 4b) | Um `.claude-plugin/marketplace.json` é lido por Claude, Codex (legado) e Copilot; o Antigravity importa plugins do Claude. **Risco:** listar a mesma skill duas vezes (plugin + link). Só adotar com `doctor` detectando duplicatas |
| Sem instalação completa | continua possível instalar uma skill ou um agente isolado |

---

## 17. Plano incremental

A segurança entra em todas as fases. Cada fase é um PR separado, revertível com `git revert` + `install` a partir do checkout anterior.

| Fase | Conteúdo | Entrada | Saída / aceitação | Rollback |
| --- | --- | --- | --- | --- |
| **0. Governança (meia sessão)** | Adicionar ECC e referências novas a `upstreams.json`; esta proposta como doc | sua aprovação | CI verde | revert |
| **1. Evidência** | 4 tarefas discriminantes + 3 tarefas de achados plantados; fixture com projeto para ativação; n=3; pass@k | fase 0 | ≥2 tarefas onde "sem biblioteca" < 70% em ≥2 agentes; linha de base registrada em `docs/evidence/` | apagar casos novos |
| **2. Skills** | Descrições (fronteiras, pares), `agent-skill-quality-engineer` ampliada, `ai-evaluation` com pass@k | linha de base da fase 1 | ativação não piora em nenhum agente; pares ≥0,30 resolvidos | `--source` checkout anterior |
| **3. Agentes onda 1** | Formato canônico, `validate_agents.py`, 5 agentes, gerador Claude | fase 1 | agentes vencem "skill sem agente" em recall de achados em ≥2 das 3 tarefas plantadas, ou são descartados | `agents uninstall` |
| **4. Compatibilidade** | Geradores Codex e Antigravity; `agents doctor --probe`; golden files | fase 3 | agentes listados em cada plataforma; limitações documentadas por célula | uninstall |
| **5. Orquestração** | `docs/orchestration.md`, casos de delegação, revisão com fornecedor diferente | fase 4 | delegação correta ≥ 80% nos casos | revert doc |
| **6. Aprendizado** | `learning/ledger.jsonl`, protocolo, migração dos aprendizados de `docs/*-review.md`, validador | fase 2 | todo aprendizado ativo com escopo, evidência e caso | revert |
| **7. Consolidação** | `scan_external.py`, revisão independente desta evolução por outro fornecedor, documentação, onda 2 de agentes se evidência permitir | fases 3–6 | relatório de maturidade | revert |

Ordem justificada: sem a fase 1, as fases 2–6 não podem provar nada.

---

## 18. Backlog priorizado

| # | Item | Fase | Esforço | Prior. | Dependência |
| --- | --- | --- | --- | --- | --- |
| 1 | Tarefas discriminantes (`exec-tenant-rpc`, `exec-reconcile-race`) | 1 | M | P0 | — |
| 2 | Tarefas de achados plantados (review, audit, visual) | 1 | M | P0 | — |
| 3 | Fixture de ativação com projeto; n=3 no `run_agents.py` | 1 | S | P0 | — |
| 4 | pass@k/pass^k e custo por sucesso no `summarize.py` | 1 | S | P1 | 3 |
| 5 | ECC + inspect_ai + promptfoo + SkillsBench em `upstreams.json` | 0 | XS | P1 | — |
| 6 | Descrições: 7 pares + grupos `ai`, `infosec` | 2 | S | P1 | 3 |
| 7 | `agent-skill-quality-engineer` (agentes, taxonomia, ledger) | 2 | S | P1 | — |
| 8 | Formato `AGENT.md` + `validate_agents.py` | 3 | S | P1 | — |
| 9 | `independent-reviewer`, `security-auditor` | 3 | S | P1 | 2, 8 |
| 10 | `verification-engineer`, `visual-critic`, `principal-architect` | 3 | M | P1 | 2, 8 |
| 11 | Gerador Claude + manifesto + backup | 3 | M | P1 | 8 |
| 12 | Geradores Codex/Antigravity + doctor | 4 | M | P2 | 11 |
| 13 | `docs/orchestration.md` + casos de delegação | 5 | S | P2 | 10 |
| 14 | Ledger + validador + migração dos reviews | 6 | M | P2 | 7 |
| 15 | `scan_external.py` | 7 | S | P2 | — |
| 16 | Onda 2 (`creative-director`, `research-scout`, `eval-engineer`) | 7 | M | P3 | 10 com resultado positivo |
| 17 | Overlays de projeto (começando por Tilinto) | após 3 | S por projeto | P3 | sua autorização por repo |
| 18 | Plugin marketplace | 4b | M | P4 | 12 |

---

## 19. Riscos, custos e complexidade

| Risco | Prob. | Impacto | Mitigação |
| --- | --- | --- | --- |
| Agentes não superarem skills sem agente | média | médio | Fase 3 tem critério de descarte; publicar resultado nulo |
| Custo de avaliações (quota dos 3 agentes) | alta | médio | n=3 só nas tarefas discriminantes; registrar custo por célula |
| Drift entre adaptadores | média | médio | Geração + golden files, nunca edição manual |
| Plataformas mudarem formatos (já ocorreu com Gemini CLI e Cursor em 2026) | alta | médio | `schema_version`, doctor por plataforma, revisão trimestral |
| Regressão criativa | baixa se seguido | alto | Nenhuma mudança de conteúdo criativo sem avaliação renderizada e julgamento cego |
| Burocracia | média | alto | Sem `workflows/`, `runtime/`, `policies/`; máximo 5 agentes na onda 1 |
| Privilégio mínimo não imposto no Codex/Antigravity | certa | médio | Documentar por célula; usar Claude para auditorias quando o risco exigir imposição técnica |

Custo estimado de contexto: cada agente adiciona uma descrição à listagem (~150–250 caracteres); 5 agentes ≈ 1 KB, ~6% da listagem atual **[inferido]**.

---

## 20. Evidências e referências

Locais **[medido/lido]**: `docs/skill-lifecycle.md`, `docs/evidence/README.md`, `docs/architecture.md`, `docs/workflow-skill-evolution.md`, `docs/upstream-governance.md`, `skills/agent-skill-quality-engineer/**`, `skills/engineering-independent-review/SKILL.md`, `library.json`, `upstreams.json`, `.github/workflows/validate-skills.yml`, saídas de `validate_skills.py`, `skills.py doctor`, `skills.py lint-activation`, `unittest`.

ECC @ `4adeee6` **[lido; os 5 itens marcados foram conferidos diretamente]**: `skills/continuous-learning-v2/{SKILL.md,config.json*,agents/observer-loop.sh:269*}`, `scripts/hooks/{session-start.js,session-end.js,pre-compact.js,gateguard-fact-force.js,observe-runner.js}`, `scripts/lib/eval-harness/gate.js*`, `skills/{iterative-retrieval,verification-loop,strategic-compact,unified-memory,search-first,tdd-workflow*,backend-patterns,eval-harness}/SKILL.md`, `commands/{multi-workflow*,skill-create}.md`, `docs/gateguard/question-effectiveness.md*`, `hooks/hooks.json`, `manifests/*.json`, `agents/*.md`, `LICENSE`.

Plataformas **[lido via agente de pesquisa em 2026-12-06]**: code.claude.com/docs/en/{skills,sub-agents,hooks,memory,plugins-reference,sandboxing}; learn.chatgpt.com/docs/{build-skills,agent-configuration/subagents,hooks,agent-configuration/agents-md,config-file/config-reference,sandboxing}; antigravity.google/docs/{skills,subagents,hooks,rules,plugins,mcp,permissions}; docs.github.com/en/copilot (skills, custom agents, hooks, memory); docs.grok.com/build/agents-window/*; geminicli.com/docs/*; developers.googleblog.com (transição Gemini CLI → Antigravity CLI); agentskills.io/specification.

Pesquisa: arXiv 2602.12670 (SkillsBench), 2601.10338, 2602.06547, 2606.18198; anthropic.com/engineering/multi-agent-research-system; anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills; openai.com/index/harness-engineering.

Limites desta investigação: nenhum agente executado; campos de frontmatter das plataformas vieram de resumos e devem ser conferidos na página antes de escrever os geradores; papers de segurança lidos só por resumo; repositórios dos produtos não lidos.

---

## 21. Decisões que dependem da sua aprovação

1. **Ordem das fases:** começar pela Fase 1 (evidência) antes de criar qualquer agente?
2. **Arquitetura:** `agents/` e `learning/` neste mesmo repositório, sem `workflows/`, `runtime/` e `policies/` por enquanto?
3. **Onda 1 com 5 agentes:** `principal-architect`, `independent-reviewer`, `security-auditor`, `verification-engineer`, `visual-critic`?
4. **Agentes de projeto como overlays** (arquivo de invariantes no repo de cada produto), com Tilinto como primeiro candidato a agente próprio só se os evals pedirem?
5. **Aprendizado sem injeção automática:** todo aprendizado vira caso de teste e PR; nenhum hook de sessão?
6. **Orçamento de avaliação:** n=3 por célula nas tarefas novas, em Claude Code, Codex e Antigravity (estimativa: dezenas de execuções, custo de quota a registrar)?
7. **Dependências de desenvolvimento opcionais:** permitir avaliar Inspect AI ou promptfoo fixados, só se o `run_agents.py` ficar insuficiente?
8. **AgentShield:** ignorar por ora, ou avaliar uma versão fixada em pasta isolada?
9. **Upstreams:** adicionar ECC (`affaan-m/ECC`, SHA `4adeee6`, MIT, "referência de engenharia de agentes, skills e infraestrutura em avaliação", `automatic_import=false`) e, como referência, `UKGovernmentBEIS/inspect_ai`, `promptfoo/promptfoo`?
10. **Escrita em repos de produto:** quando chegar a hora dos overlays, autorizar repo a repo?
11. **Instalação por projeto vs. global:** agentes globais por padrão, com opção por projeto?
12. **Fornecedor cruzado na revisão:** adotar "implementa um, revisa outro" como padrão para mudanças de alto risco?
