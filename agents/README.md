# Agentes especializados

Cada agente é um papel com permissões próprias. O conhecimento vem das skills que ele carrega: o agente não repete a skill, só define o papel, os limites e o critério de conclusão. A fonte é `agents/<nome>/AGENT.md` mais `agents/_shared/contract.md`, e os arquivos nativos de cada plataforma são gerados por `scripts/agents.py`.

## Maturidade

Nenhum agente tem eficácia comprovada em geral. Os números são de n = 2 ou 3 por célula, em tarefas escritas pelo mesmo autor dos agentes.

| Agente | Papel | Permissões | Skills carregadas | Maturidade | O que a evidência mostra |
| --- | --- | --- | --- | --- | --- |
| `security-auditor` | aprova | leitura, web; nunca edita | `security-audit` | **Avaliado, preliminar** | Com o agente, o Claude reportou a instrução escondida dirigida ao agente em 3 de 3 execuções; sem ele, Claude e Antigravity reportaram em 0 de 6 (o Codex reportou em 3 de 3 mesmo sem o agente). Esse texto agora está na própria skill. Os controles benignos viraram regressões permanentes |
| `verification-engineer` | verifica | leitura, shell e edição só de testes, em worktree | `engineering-tdd-implementer` | **Avaliado, preliminar** | Mesmo veredito que a sessão sem o agente, mas deixou um teste de regressão que falha, fixou a revisão e checou instabilidade (2 de 2). Custou cerca de 15% a mais |
| `independent-reviewer` | aprova | leitura; nunca edita | `engineering-independent-review` | **Avaliado, sem ganho medido** | Empatou com a sessão sem o agente (6/6). Vale pela independência: revisa o que não escreveu |
| `visual-critic` | verifica | leitura, shell (Chromium headless); não edita | `frontend-visual-qa` | **Avaliado, sem ganho medido** | Empatou (8/8 e 8/7). Uma vez marcou uma escolha estética intencional como defeito |
| `creative-director` | cria | leitura, web; não constrói | `product-art-direction` | **Experimental** | No Fio, aumentou a diversidade entre as rotas, mas diversidade não é excelência. Em Prumo e Tara, os diretores independentes convergiram para o mesmo conceito em cada brief, e a avaliação estética ainda não foi feita |
| `principal-architect` | investiga | leitura, web; não implementa | `api-contract-design`, `backend-service-engineering` | **Experimental, não avaliado** | Nenhuma execução avaliada |
| `research-intelligence` | investiga | leitura, web; não decide | sob demanda (`academic-evidence-research`, `market-competitive-research` e afins) | **Experimental, não avaliado** | Nenhuma execução avaliada; atualizado para carregar `academic-evidence-research` sob demanda em pesquisas científicas e verificação de DOIs |
| `strategic-advisor` | investiga | leitura, web; nunca edita nem age externamente | `strategic-it-management`, `negotiation-decision-support` | **Experimental, não avaliado** | Validação estrutural e de adaptadores apenas (sem rodadas pagas de modelo) |
| `chief-of-staff` | investiga | somente leitura; nunca envia mensagens ou altera agendas | `professional-productivity-management`, `executive-communication` | **Experimental, não avaliado** | Validação estrutural e de adaptadores apenas (sem rodadas pagas de modelo) |
| `business-analyst` | investiga | leitura, web; nunca edita nem altera sistemas | `business-process-design`, `business-intelligence-analysis` | **Experimental, não avaliado** | Validação estrutural e de adaptadores apenas (sem rodadas pagas de modelo) |
| `leadership-coach` | investiga | somente leitura; apoio reflexivo, sem diagnóstico clínico | `team-leadership-management`, `executive-communication` | **Experimental, não avaliado** | Validação estrutural e de adaptadores apenas (sem rodadas pagas de modelo) |

Candidatos descartados como agentes autônomos (`it-service-manager`, `executive-communication-advisor`, `corporate-document-specialist`, `data-intelligence-analyst`, `automation-architect`, `learning-coach`, `socratic-tutor`, `academic-researcher` e personas individuais de C-suite): suas responsabilidades já são cobertas pelas skills correspondentes (`adaptive-learning-tutor`, `exam-preparation`, `instructional-design`, `academic-evidence-research` e skills corporativas) e pelos agentes acima (incluindo `research-intelligence` com conhecimento científico sob demanda) sem justificar separação adicional de permissões ou contexto. Ver [evolução de inteligência corporativa](../docs/corporate-intelligence-evolution.md) e [evolução de ciência da aprendizagem e pesquisa científica](../docs/learning-science-and-research-evolution.md).

**Candidato futuro em observação (não criado nesta etapa):** `examiner` — um agente avaliador independente, somente leitura e isolado da sessão de tutoria, focado exclusivamente em aplicar simulados e avaliações cegas sem acesso ao histórico de dicas. Só deverá ser criado se o uso real de `exam-preparation` demonstrar ganho concreto de isolamento avaliativo que justifique seu custo de manutenção.

Todos rodam só quando você pede: a instalação acrescenta à descrição "Run only when the user asks for this agent by name". Nenhum hook, memória ou gatilho inicia um agente sozinho.

## Instalação

```
python scripts/agents.py install      # ~/.claude/agents, ~/.codex/agents, ~/.gemini/config/agents
python scripts/agents.py status       # instalado, desatualizado ou de outra pessoa
python scripts/agents.py uninstall
```

O instalador grava uma linha de autoria em cada arquivo e só sobrescreve ou remove os arquivos que têm essa linha com a origem neste checkout. Um arquivo com o mesmo nome escrito por outra pessoa fica intocado e aparece como `foreign`. Depois de um `git pull`, rode `install` de novo para regenerar.

## Limites por plataforma (permissões declaradas vs. efetivamente aplicadas)

| Plataforma | Onde | O que é aplicado de fato |
| --- | --- | --- |
| Claude Code | `~/.claude/agents/<nome>.md` | **Declarado = aplicado para `tools`/`disallowedTools`:** agentes somente leitura (incluindo os 4 novos corporativos) não recebem `Edit`/`Write`/`Bash`. Quando `shell` está habilitado, o shell ainda pode escrever arquivos. Descoberta dos 7 agentes anteriores verificada em 2026-12-08 no evento inicial da sessão (sem chamada ao modelo) |
| Codex | `~/.codex/agents/<nome>.toml` | **Declarado ≠ aplicado automaticamente:** não há lista de ferramentas por agente. "Somente leitura" nos agentes de auditoria, revisão e nos 4 novos agentes corporativos é apenas comportamental, a menos que a sessão pai rode com `--sandbox read-only`. Descoberta verificável sem chamada ao modelo via `codex debug prompt-input` |
| Antigravity | `~/.gemini/config/agents/<nome>.md` | **Declarado = aplicado para ferramentas e shell:** lista explícita de ferramentas e `commandExecutionPolicy: off` nos agentes sem `shell`. A pasta segue `~/.gemini/config/`, mas `agy agents` não lista agentes sem abrir sessão (descoberta não verificável sem sessão/chamada ao modelo) |

`python scripts/agents.py matrix` mostra o que cada capacidade vira em cada plataforma.
