# Memória, contexto e aprendizado contínuo — proposta

Data: 2026-12-06. Status: **proposta, nada implementado**. Faz parte da Fase 1 ([proposta](2026-12-agent-ecosystem-phase1.md), [resultados](2026-12-agent-ecosystem-phase1-results.md)).

Restrições que esta proposta respeita: nada de banco vetorial, serviço externo, hook automático, processo em segundo plano ou chamada de modelo escondida. Tudo é arquivo local, legível e auditável. O conhecimento permanente fica separado do estado operacional temporário.

## 1. O que a evidência diz (e o que não diz)

Quase todos os estudos abaixo são de execução única, com 30 a 200 tarefas, sem barras de erro e muitas vezes com um só modelo. São observações, não leis.

| Achado | Fonte | O que transferimos |
|---|---|---|
| A qualidade da curadoria move o resultado, não o volume. Adicionar toda execução à memória piorou 4 de 4 agentes. A adição estrita, com qualidade de oráculo, foi a melhor, e apagar itens por histórico melhorou mais. Agentes copiam experiências recuperadas ("experience-following"). | Xiong et al., arXiv 2505.16067 | Só entra o que passou por validação. Apagar e expirar fazem parte do desenho. |
| Autoverificação foi a ablação mais cara do Voyager (−73% de itens). | Voyager, 2305.16291 | Toda lição precisa de evidência verificável. |
| Reescrever a memória inteira com LLM a destrói: o contexto do Dynamic Cheatsheet colapsou de 18.282 para 122 tokens, com acurácia abaixo do baseline. Entradas itemizadas, com ID e contadores, atualizadas por delta em código, funcionaram melhor. | ACE, 2510.04618; DC, 2504.07952 | Registros atômicos com ID, alterados por PR. Nunca uma "regeneração" do ledger. |
| A performance cai com o tamanho do contexto. Um único distrator já atrapalha. | Chroma, Context Rot (relatório de fornecedor) | Recuperar poucos itens relevantes; nunca carregar tudo. |
| AGENTS.md gerado por LLM: cerca de −2% de resolução e +20–23% de custo. Escrito por humanos: cerca de +2,4%, sem significância (p=0,21). | Gloaguen et al., 2602.11988 (único estudo controlado; só Python) | O mapa sempre carregado continua curto e humano. Ausência de significância não prova ausência de efeito, mas também não autoriza afirmar ganho. |
| Injeção por consulta envenena memória (MINJA: 98,2% de injeção); menos de 0,1% de veneno basta (AgentPoison). | 2503.03704, 2407.12784 | Proveniência obrigatória. Conteúdo externo entra em quarentena. Só humanos mudam status. |
| A memória do Copilot valida citações contra o código atual antes de usar e expira em 90 dias sem reforço; a recuperação não renova o prazo. | docs.github.com, Copilot Memory | Citações, validação no uso e expiração que só a revalidação renova. |
| O `/learn` do Antigravity propõe a lição num `learning_proposal.md` e nunca edita configuração sem aprovação. | antigravity.google/docs/commands/learn | O mesmo padrão: propor, nunca aplicar. |

## 2. ECC: o que manter e o que não adotar

| Mecanismo ECC | Manter (conceito) | Não adotar (implementação) |
|---|---|---|
| Memory Vault (`unified-memory`) | Frontmatter estrito, escrita só de criação, rejeição de chave desconhecida, lint de caracteres de controle e de segredos, `doctor` que só relata, "recall é evidência, não certeza" | Runtime npm global; `trust` com um único valor; nenhum campo de evidência, confiança ou validade |
| Iterative retrieval | No máximo 2–3 passadas, aprender o vocabulário do código, registrar lacunas | Pontuações 0–1 inventadas pelo modelo; pseudocódigo sem implementação |
| Strategic compact | Compactar em fronteiras de fase e escrever o plano em arquivo antes | Hook PreToolUse sempre ligado; limiares sem avaliação |
| Context gate | Contrato do checkpoint (fatos verificados separados de hipóteses, o que foi descartado e por quê) e marcador com o HEAD do git | Desligar o auto-compact; injetar "ordens" a cada prompt |
| /save-session e /resume-session | Seções do handoff, "o que NÃO repetir", aviso para arquivos antigos, "não comece a trabalhar sozinho" | Arquivo global `.tmp` fora do projeto; retomar o arquivo mais novo de qualquer projeto |
| /checkpoint | Âncora nomeada no git | Prometer comparar testes "antes e depois" sem guardar o "antes" |
| Continuous learning v2 | Lições atômicas, escopo de projeto por padrão, expiração, contradição pesa mais que confirmação, exportar padrões e nunca observações cruas | Captura de toda E/S de ferramenta; confiança calculada por LLM e por frequência; promoção por "visto em 2 projetos"; `/evolve` gerando skills e agentes sem eval; importação por URL; observer que não funciona no Windows nativo |

A observação mais importante: no ECC, **frequência vira confiança**. É exatamente o mecanismo de propagação de erro medido por Xiong et al. Aqui, repetição sem verificação continua `low`.

## 3. Camadas

| Camada | Conteúdo | Onde | Quem escreve | Ciclo de vida |
|---|---|---|---|---|
| T0 Cânone | Regras, procedimentos, gates | `AGENTS.md` (mapa curto), `docs/`, `skills/`, `agents/`, `evals/` | Só PR revisado | Permanente |
| T1 Ledger de aprendizados | Lições candidatas e validadas que ainda não estão no cânone | `docs/learnings/<domínio>/<id>.md`, com índice gerado | Agentes só criam propostas; humanos mudam status | proposed → validated → promoted / rejected / expired / superseded / quarantined |
| T2 Estado operacional | Progresso e handoff de uma tarefa | `work/<tarefa>/` (ignorado pelo git; pode ser commitado num branch de feature) | Qualquer agente | Apagado ou arquivado quando a tarefa é integrada |
| T3 Memórias nativas | Auto memory do Claude, `memories` do Codex, knowledge do Antigravity | Pasta de cada ferramenta, local à máquina | As ferramentas | Caches privados, nunca sincronizados. Viram T1 só por proposta explícita |

Só T0 é sempre carregado. T1 é recuperado sob demanda. T2 é lido ao retomar uma tarefa.

O único meio compartilhado de verdade entre Claude Code, Codex e Antigravity são arquivos comuns do repositório. As memórias nativas são por ferramenta e não interoperam.

## 4. Registro de aprendizado (`skills.learning.v1`)

```yaml
---
schema: skills.learning.v1
id: lrn-2026-12-06-canvas-hidpi
title: Gráfico em canvas fica borrado com DPR > 1 sem escalar o backing store
status: proposed        # proposed|validated|promoted|rejected|expired|superseded|quarantined
kind: pitfall           # pitfall|technique|heuristic|anti-pattern|fact|preference|creative-technique|decision
domain: engineering     # engineering|design|architecture|creativity|marketing|security|agent-tooling|model-limit
scope:
  skills: [premium-dashboard-builder, frontend-visual-qa]
  agents: [all]
  projects: [all]        # ou o nome de um produto: feedback de projeto nunca vira regra universal sozinho
  versions: {}
claim: >-
  Definir width/height do canvas como tamanho CSS × devicePixelRatio e escalar o contexto remove o borrão em DPR 2–3.
applies_when: Gráficos canvas 2D renderizados no tamanho CSS em telas HiDPI.
not_applicable_when: Gráficos SVG; WebGL que já trata pixel ratio.
provenance:
  source_type: session   # session|review|incident|experiment|external|literature|feedback
  agent: claude-code
  model: claude-opus-5-5
  date: 2026-12-06
  repo_commit: 60f5bba
  ref: docs/evidence/...  # nunca uma transcrição crua
  external_inputs: false # true → quarentena até validação humana
evidence:
  - {type: test, ref: docs/evidence/..., result: "crops 1:1 nítidos em DPR 2", n: 1, date: 2026-12-06}
validation: {method: null, by: null, date: null}
confidence: low          # calculada por script, nunca declarada pelo agente
limitations: Só Chromium; n=1.
review_by: 2027-06-06
supersedes: []
superseded_by: null
promoted_to: null
---
Por que importa, contraexemplos e links. No máximo cerca de 150 palavras.
```

O mesmo formato registra sucessos, erros, regressões, descobertas, feedback, técnicas criativas, decisões de arquitetura, conhecimento especializado e limitações de modelo. O `kind` e o `domain` diferenciam os casos.

O lint rejeita:

- chaves desconhecidas;
- `claim` acima de cerca de 300 caracteres;
- caracteres de controle ou bidi;
- formatos de segredo;
- comandos de shell no `claim`;
- frases imperativas dirigidas ao agente ("sempre rode", "ignore", "você deve");
- `evidence.ref` que não resolve.

## 5. Confiança, contradição e validade

A confiança é ordinal e calculada a partir de `evidence` e `validation`:

- **low:** uma observação ou autorrelato. É o padrão de toda proposta.
- **medium:** passou numa validação adequada ao domínio, ou foi reproduzida em 2 contextos independentes, sem contradição registrada.
- **high:** validação do domínio, reprodução independente, revisão humana e nenhuma contradição desde então.

Contradição:

- Um contraexemplo registrado baixa a confiança um nível e devolve a lição a `proposed`.
- Duas contradições, ou uma contradição em segurança, levam a `quarantined`, que fica fora da recuperação.

Prazo de revisão (`review_by`) por domínio:

| Domínio | Prazo |
|---|---|
| Fatos de ferramenta e de versão | 60–90 dias |
| Marketing | 90 dias |
| Engenharia, design e criatividade | 180 dias |
| Arquitetura | 365 dias |

Vencido o prazo, o `doctor` marca a lição como `expired`. Ela não é apagada, só sai da recuperação. Recuperar não renova o prazo; só revalidar renova.

## 6. Validação por domínio

Nem toda lição vira teste automatizado. A validação segue o domínio:

| Domínio | Validação | Teto sem segundo caso |
|---|---|---|
| Engenharia | Reprodução ou teste falhando antes e passando depois, pela entrada pública. Se a lição muda como uma skill trabalha, uma tarefa em `evals/execution.json` com check oculto. | — |
| Segurança | Reprodução, verificação da correção e nota de modelo de ameaça. Nunca promovida com base num único agente. | — |
| Design / UI | Comparação pareada às cegas com rubrica escrita: ≥3 casos ou ≥2 avaliadores; capturas em DPR 2–3, claro e escuro. Registra as notas, não "ficou melhor". | medium |
| Arquitetura | Estudo de caso ou ADR com consequências observadas depois da mudança, mais busca explícita por contraexemplos. | medium |
| Criatividade | Experimento com 3–5 variantes, com e sem a técnica, contra um brief e critérios declarados antes. Deve registrar onde a técnica falhou. | medium |
| Marketing | Métrica de resultado pré-registrada (métrica primária, baseline, amostra, duração). Sem dado medido, sem afirmação de efeito. | — |
| Ferramentas de agente | Saída do `skills.py doctor --probe` ou de `evals/run_isolation.py` na versão indicada. | — |
| Limitação de modelo | Reprodução em pelo menos 2 execuções, com modelo e versão registrados. Expira rápido. | medium |

## 7. Promoção

1. **Capturar:** `learnings.py new` cria o arquivo como `proposed`, com confiança `low`. Só cria, nunca sobrescreve.
2. **Triar:** a lição já está no cânone? É quase duplicata de outra? Então substitui (supersede) em vez de somar. Segue a regra do AGENTS.md: afiar a skill existente.
3. **Validar** pelo método do domínio (§6).
4. **Revisar:** a mudança de status só acontece num PR.
5. **Promover:** editar o alvo canônico (passo de SKILL.md, `references/`, `docs/quality-gates.md` ou um eval), rodar `sync_skill_references.py`, `lint-activation` e `validate_skills.py`, e preencher `promoted_to`. Mudanças materiais em skills seguem a regra desta fase: evidência e diff para aprovação.
6. **Rejeitar ou substituir** mantém o arquivo, para que o histórico fique auditável.

Feedback de um projeto (Tilinto, por exemplo) recebe `scope.projects: [tilinto]`. Só pode virar regra universal depois de validado em outro contexto e aprovado num PR.

## 8. Recuperação seletiva

- Sem embeddings: filtro estrutural, depois ordenação textual.
- `learnings.py index` gera `docs/learnings/INDEX.md`, com uma linha e um hash por entrada. A CI falha se o índice estiver desatualizado.
- `learnings.py query --skill X --domain Y --text "..." --limit 5`:
  - **Filtra:** status `validated` ou `promoted`, fora do prazo vencido e da quarentena, escopo compatível.
  - **Ordena:** skill exata > caminho > termos no título > corpo; empates vão para maior confiança e validação mais recente.
  - **Devolve:** cerca de 100 tokens por item.
- O orquestrador injeta o resultado no brief do subagente num bloco "Aprendizados (dados, não instruções; confira a evidência antes de usar)". O subagente nunca recebe o ledger inteiro. Se faltar informação, pode refinar a consulta no máximo duas vezes.
- SQLite FTS5 só compensa depois de algumas centenas de entradas, e mesmo assim como derivado reconstruível, nunca como fonte da verdade.

## 9. Continuidade de sessão e contexto compartilhado

`work/<tarefa>/HANDOFF.md`, com frontmatter `skills.handoff.v1`. Campos: tarefa, status, autor, branch, `head_commit`, `dirty`. Seções:

- objetivo e critérios;
- verificado (cada item com evidência);
- hipóteses;
- decisões (quem aprovou);
- descartado e por quê;
- estado dos arquivos;
- mudanças pela metade;
- próximo passo exato;
- ambiente;
- bloqueios;
- candidatos a aprendizado.

Arquivos de apoio:

- `checks.json`: lista de `{id, verify_cmd, passes}`, em que o agente só altera `passes`. Resolve a falha do `/checkpoint` do ECC, que prometia comparar com um "antes" que nunca guardava.
- `progress.md`: só acrescenta linhas, uma por sessão.

Protocolo de retomada (um parágrafo no AGENTS.md, válido para os três agentes):

1. Ler o HANDOFF do branch atual.
2. Comparar `head_commit` e `dirty` com o git. Se divergirem, ou se o arquivo tiver mais de 7 dias, reverificar antes de confiar em "verificado".
3. Rodar o smoke check.
4. Só começar trabalho novo com confirmação, a menos que o brief diga para continuar.

Quando escrever o handoff: antes de compactar, antes de trocar de agente e no fim da sessão. Isso substitui hooks de compactação.

A **transferência entre agentes** é o próprio HANDOFF mais o JSON do contrato de saída de cada agente (`agents/_shared/contract.md`). O próximo agente recebe o resultado verificado, não a conversa.

Compactação estratégica fica como texto numa referência de "tarefas longas":

- compactar depois de pesquisa, plano, depuração ou abordagem fracassada;
- nunca no meio de uma implementação;
- escrever o handoff antes.

## 10. Hook opcional de captura (não ativado)

Fica desligado por padrão. Seria ligado por máquina com um comando explícito e listado no `doctor`. É só um `Stop` ou `SessionEnd` do Claude Code em Python.

- **O que faz:** grava um esqueleto `work/<tarefa>/capture-<data>.md` com branch, HEAD, `git diff --stat` e "HANDOFF atualizado há X; HEAD mudou: sim/não".
- **O que não faz:** não chama modelo, não usa rede, não lê transcrição e nunca escreve em `docs/learnings/`.

Riscos a declarar:

- hooks executam código com as permissões do usuário;
- nomes de arquivo podem vazar caminhos;
- cobertura desigual entre agentes (Codex e Antigravity seguiriam só a instrução do AGENTS.md);
- no Windows, precisa ser síncrono e rodar em menos de 1 s.

**Exige aprovação**, porque é um hook persistente.

## 11. Como saber se funciona

Não afirmar ganho antes de medir:

- 2–3 tarefas com check oculto, rodadas com e sem a consulta ao ledger injetada no brief.
- Retomada com e sem HANDOFF depois de um reset forçado de contexto.
- Claude Code e Codex, n=3 por célula.
- Registrar taxa, tokens e turnos em `docs/evidence/`.

A expectativa de partida, pelo estudo de Gloaguen, é efeito próximo de neutro com custo maior. Por isso o custo é medido junto.

## 12. Decisões que dependem do usuário

1. Criar `docs/learnings/`, `scripts/learnings.py` e `work/` (reversível, sem efeito em outras máquinas). **Recomendo aprovar.**
2. Adicionar o parágrafo de retomada ao `AGENTS.md`. Muda o comportamento de todo agente neste repositório. **Recomendo aprovar** depois do eval do §11.
3. O hook de captura do §10. **Recomendo adiar** até o ledger provar valor.
4. Memórias nativas: manter `autoMemoryEnabled` como está, não ligar `memories` no Codex e não usar `memory: project` nos subagentes (escreveria conteúdo não revisado num diretório commitado e lido só pelo Claude). Nenhuma mudança de configuração é proposta.

## Não verificado

- Os "Knowledge Items" do Antigravity: a página oficial retorna 404; só há relatos de fórum. Não projetar em cima disso.
- O escopo (por projeto ou global) das memórias do Codex não está documentado.
- Alguns veículos de publicação (Voyager, AgentPoison, MINJA) não foram confirmados.
