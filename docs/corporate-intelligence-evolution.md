# Evolução de Inteligência Corporativa, Gestão e Produtividade (2026-12)

Registro objetivo do diagnóstico, pesquisa em fontes externas, decisões arquiteturais, skills aprimoradas, novas skills, agentes justificados, validações determinísticas e limitações conhecidas.

## 1. Diagnóstico do estado base (`main` em `7799293`)

- **Inventário base:** 67 skills em 11 grupos de competência (`library.json`), 7 agentes canônicos (`agents/`), 18 entradas no ledger (`docs/learnings/ledger.jsonl`), 88 upstreams monitorados (`upstreams.json`).
- **Forças preservadas:** engenharia de software, AppSec/InfoSec, IA, produto web, branding/identidade, motion/vídeo/3D, arquitetura de fonte única (`skills/` + `agents/`), adaptadores multiplataforma (Claude Code, Codex, Gemini CLI, Antigravity), progressive disclosure e políticas de evidência honesta.
- **Lacunas identificadas no domínio profissional e corporativo:**
  1. As 7 skills de `business` tinham apenas 26–33 linhas cada, sem `references/` especializados de domínio e sem fronteiras explícitas (`não para ...`) nas descrições.
  2. Inexistiam especializações dedicadas para: gestão estratégica e governança de TI, ITSM/service desk corporativo, liderança e desenvolvimento de equipes, comunicação executiva e escrita natural em pt-BR, negociação e decisão sob incerteza, gestão de fornecedores/contratos/TCO, inteligência de negócio/estatística/modelagem semântica, arquitetura de automação corporativa (low-code/RPA/APIs/IA), gestão de mudanças organizacionais (ADKAR/Kotter), produção documental (`.docx`/PDF), engenharia de planilhas (`.xlsx`/Sheets), apresentações executivas (`.pptx`/Slides) e produtividade/síntese de conhecimento.
  3. Entre os 7 agentes existentes, nenhum cobria aconselhamento estratégico multidisciplinar, coordenação executiva (Chief of Staff read-only), análise de negócio/processos/dados ou sparring ético de liderança.

## 2. Referências externas efetivamente inspecionadas (2026-12-08)

A análise examinou diretamente `SKILL.md`, definições de agentes, licenças e árvores de arquivos — não apenas READMEs ou contagem de estrelas. Todos os conceitos incorporados foram **reescritos de forma original e adaptados** ao português e a ambientes regulados; nenhum código, script ou texto proprietário foi copiado.

| Repositório | SHA revisado (`2026-12-08`) | Licença observada | Conhecimento aproveitado (como princípio original) | O que foi rejeitado / limitações |
| --- | --- | --- | --- | --- |
| `anthropics/knowledge-work-plugins` | `dd766e19e97d` | Apache-2.0 | TCO com custo de saída (`vendor-review`), impacto/rollback em mudanças (`change-request`), metas realistas de utilização (`capacity-plan`), média+mediana/percentis/armadilhas estatísticas (`statistical-analysis`), triagem P1–P4 (`ticket-triage`), deduplicação com preservação de conflitos (`knowledge-synthesis`). | Acoplamento a arquivos locais `TASKS.md`/`CLAUDE.md` de memória automática e conectores `~~*`. |
| `anthropics/skills` | `c82f95bc9d46` | Apache-2.0 por skill (`docx`, `xlsx`, `pptx`, `pdf`, `internal-comms`) | Coautoria em 3 etapas com teste de leitor frio (`doc-coauthoring`), engenharia OOXML/DXA/redlining (`docx`), fórmulas universais vs. `_xlfn.`/two-pass `openpyxl`/recalc (`xlsx`), decks estruturados e gotchas `pptxgenjs` (`pptx`), extração e inspeção de PDF (`pdf`). | `internal-comms` é roteador fino demais para ser skill isolada; scripts não foram copiados. |
| `openai/plugins` | `981b02c0c440` | Sem SPDX na raiz (revisar por plugin) | Source Discovery & Source Access Guardrail, seleção de KPIs separada de metas + guardrails (`design-kpis`), decomposição mix-shift vs. interno e numerador/denominador (`metric-diagnostics`), figuras duráveis com títulos de conclusão (`reports-pdfs-and-slide-automation`). | Referências acopladas a plugins internos (`$gather-business-context`, Google Workspace APIs). |
| `alirezarezvani/claude-skills` | `40b19f35dbeb` | MIT | Pensamento adversarial e board-prep (`executive-mentor`), tradução entre públicos com checagem de contradição (`internal-narrative`), scorecard KEEP/REVIEW/REPLACE e elegibilidade a crédito de SLA (`vendor-management`), Pareto/Teoria das Restrições em compras + proteção single-source Tier-1 (`procurement-optimizer`), ADKAR por estágio de barreira (`change-management`). | Fragmentação artificial em 15+ personas C-suite isoladas (`ceo-advisor`, `cfo-advisor`, etc.) e sintaxe rígida `[INVOKE:role\|question]`. |
| `blader/humanizer` | `a32f24407364` | MIT | Diagnóstico *estrutural* de escrita de IA (contrastes encenados "não é X, é Y", fechamentos dramáticos vazios, tríades automáticas, inflação, negritos decorativos), preservação de fatos/voz e fronteira de prompt injection no texto editado. | Listas léxicas exclusivamente em inglês — substituídas por sinais reais em português brasileiro corporativo. |
| `deanpeters/Product-Manager-Skills` | `837706eb4496` | NOASSERTION (revisar termos; só conceitos) | "Uma decisão com dois aprovadores não tem nenhum" (`decision-rights-matrix`: RACI para trabalho vs. DACI para decisão), escolha contextual de método de priorização sem dogmatismo (`prioritization-advisor`). | Licença não-padrão; cerimônia de facilitação extensa demais para uso geral. |
| `phuryn/pm-skills` | `9af7bfd0bc47` | MIT | Separação entre Pré-mortem (Tigres / Tigres de Papel / Elefantes) e Red Teaming com Steelman, modos de falha falsificáveis (`"Falha se ___"`) e seção explícita *"O que está bem fundamentado"*. | Foco restrito a PMs de produto digital; generalizado para decisões corporativas e de TI. |
| `msitarzewski/agency-agents` | `dca2ec4dfad6` | MIT | Filtro de escalonamento executivo e mapa de dependências documentais (`specialized-chief-of-staff`), "estratégia é escolher o que não fazer" (`business-strategist`), gestores diretos como canal principal de mudança e risco 60–90 dias (`change-management-consultant`). | Teatralidade de personas (emojis, `vibe`), arquivos de ~500 linhas inchados e afirmações fictícias de memória persistente ("You remember..."). |
| `wshobson/agents` | `e66c24f24d47` | MIT | Contrato spec-first de slides, objetos nativos editáveis, análise read-only de decks de referência e rastreabilidade `source_ref` (`pptx-deck-creation`); rigor operacional ("Exited 0 ≠ live", falhas distintas vs. retries em `operating-kit`). | `business-analyst.md` é exemplo de anti-pattern (lista de 100 capacidades em bullet sem método real). |
| `microsoft/power-cat-skills` | `aefc419f1cb9` | MIT | Arquitetura composta de soluções corporativas, explicação em linguagem simples antes do jargão e separação explícita entre região de deploy, usuários e residência de dados (`powercat-pp-architecture-advisor`). | Acoplamento ao ecossistema Copilot Studio / Microsoft Learn. |
| `microsoft/skills-for-fabric` | `648d30851e74` | MIT | Separação entre modelagem semântica (esquema estrela, calendário, DAX, RLS, validação) e autoria visual de relatórios (`semantic-model-authoring`). | Dependência de MCP/CLI específicos de Fabric e headers de telemetria Microsoft. |
| `microsoft/power-platform-skills` | `92d6b2c003b2` | MIT | Engenharia defensiva de fluxos: ramos explícitos de `Approve`/`Reject` (nunca mapear timeout/erro para rejeição), separação `UpdateOnly` vs. `Upsert`, verificação de conexões reais e confirmação antes de deleções (`power-automate/build-flow`). | Acoplamento ao servidor MCP `flowagent` e conectores específicos. |
| `microsoft/skills`, `MicrosoftDocs/Agent-Skills`, `mvanhorn/last30days-skill`, `ashutoshsrivastava17/skill-library` | `47eb3888eb42`, `9b16b5c7c771`, `7b4eb89f7497`, `f23b0e8a0dbd` | MIT / CC-BY-4.0 / MIT / MIT | Checagem de atualidade/frescor de sinais recentes (`last30days`) e inventário de domínios Azure/corporativos para radar. | Altamente acoplados a SDKs Azure, APIs pagas de social search ou catálogos extensos com profundidade desigual. |
| `cathrynlavery/diagram-design`, `tt-a1i/archify`, `heygen-com/hyperframes`, `openai/skills` | `6b8ce869315d`, `382aa1db137b`, `b9aca3361e18`, `49f948faa925` | MIT / Apache-2.0 / Apache-2.0 / deprecado | Já monitorados em `upstreams.json` e incorporados em `editorial-diagram-design` e `code-driven-motion-storytelling`. | Nenhuma duplicação necessária. |

## 3. Matriz de confronto e decisões

| Domínio / Oportunidade | Classificação | Destino na biblioteca |
| --- | --- | --- |
| Business case, ROI, CAPEX/OPEX, sensibilidade | Aprimoramento + referência sob demanda | `business-case-investment` + `references/financial-modeling-and-defense.md` |
| Mapeamento AS-IS/TO-BE, SIPOC, gargalos, SOPs | Aprimoramento + referência sob demanda | `business-process-design` + `references/process-analysis-and-redesign.md` |
| Capacidade realista, priorização contextual, pré-mortem | Aprimoramento + referência sob demanda | `project-delivery-planning` + `references/capacity-prioritization-and-risk.md` |
| Termo de abertura, RACI/DACI, stakeholders, pausas | Aprimoramento + referência sob demanda | `project-initiation` + `references/decision-rights-and-charter.md` |
| JTBD, Árvore de Oportunidades, mapa de premissas | Aprimoramento + referência sob demanda | `business-opportunity-discovery` + `references/opportunity-framing-and-testing.md` |
| Economia unitária por arquétipo e modelo operacional | Aprimoramento + referência sob demanda | `business-model-design` + `references/unit-economics-and-operating-models.md` |
| Porter, PESTEL, normalização comparativa e frescor | Aprimoramento + referência sob demanda | `market-competitive-research` + `references/competitive-intelligence-methods.md` |
| Fronteiras de ativação com novos domínios | Aprimoramento de descrição | `service-reliability-observability`, `launch-and-adoption-planning`, `ai-solution-design`, `third-party-security-assessment`, `premium-dashboard-builder` |
| Planejamento estratégico, governança e portfólio de TI | Nova skill justificada | `strategic-it-management` (`it-management`) |
| ITSM corporativo, service desk, CAB, KEDB, CMDB/ITAM | Nova skill justificada | `it-service-management` (`it-management`) |
| Compras RFI/RFP/RFQ, TCO, SLAs, renovações e saída | Nova skill justificada | `vendor-contract-management` (`it-management`) |
| Arquitetura de automação corporativa (low-code/RPA/API/IA) | Nova skill justificada | `enterprise-automation-design` (`it-management`) |
| Gestão de mudança organizacional interna (ADKAR/Kotter) | Nova skill justificada | `organizational-change-management` (`it-management`) |
| Liderança situacional, delegação, feedback, 1:1, PDI | Nova skill justificada | `team-leadership-management` (`leadership-comms`) |
| Comunicação executiva, BLUF/SCQA, más notícias e escrita natural | Nova skill justificada | `executive-communication` (`leadership-comms`) |
| Negociação ética (BATNA/ZOPA), decisão sob incerteza e red team | Nova skill justificada | `negotiation-decision-support` (`leadership-comms`) |
| BI, KPIs/OKRs, estatística aplicada e modelagem semântica | Nova skill justificada | `business-intelligence-analysis` (`office-analytics`) |
| Produção e engenharia de documentos Word (`.docx`) e PDF | Nova skill justificada | `corporate-document-production` (`office-analytics`) |
| Engenharia, modelagem e auditoria de planilhas (`.xlsx`/Sheets) | Nova skill justificada | `spreadsheet-analysis-engineering` (`office-analytics`) |
| Apresentações executivas (`.pptx`/Slides/HTML) | Nova skill justificada | `executive-presentation-design` (`office-analytics`) |
| Produtividade executiva, reuniões e síntese de conhecimento | Nova skill justificada (unificando `organizational-knowledge-management` via referência) | `professional-productivity-management` (`office-analytics`) |
| `organizational-knowledge-management` separada | Descartada (redundante com produtividade) | Integrada como referência dedicada em `professional-productivity-management/references/knowledge-synthesis-and-hygiene.md` |
| `internal-comms` separada | Descartada (coberta por comunicação executiva) | Integrada em `executive-communication` |
| Personas C-suite individuais (`ceo/cfo/cto/coo/chro`) | Descartadas (bloat de catálogo e sobreposição) | Substituídas por 1 agente `strategic-advisor` + skills de domínio |
| Agentes redundantes (`it-service-manager`, `executive-communication-advisor`, `corporate-document-specialist`, `data-intelligence-analyst`, `automation-architect`) | Descartados como agentes autônomos | Cobertos pelas skills correspondentes e pelos 4 novos agentes (`strategic-advisor`, `chief-of-staff`, `business-analyst`, `leadership-coach`) + `principal-architect` / `research-intelligence` |

## 4. Evolução antes vs. depois

| Dimensão | Antes (`main` @ `7799293`) | Depois desta evolução |
| --- | ---: | ---: |
| Total de skills | 67 | **80** (+13 novas, 12 aprimoradas) |
| Grupos de competência (`library.json`) | 11 | **14** (+`it-management`, `leadership-comms`, `office-analytics`) |
| Perfis de instalação (`library.json`) | 6 | **9** (+`executive`, `it-leadership`, `productivity`) |
| Pares confusos (`lint-activation` ≥ 0,30) | 7 | **5** (0 novos pares; 2 pares antigos eliminados) |
| Agentes canônicos (`agents/`) | 7 | **11** (+`strategic-advisor`, `chief-of-staff`, `business-analyst`, `leadership-coach`) |
| Casos em `evals/activation.json` | 20 | **36** (+13 positivos + 3 negativos near-miss) |

## 5. Limitações conhecidas, permissões por plataforma e validação realizada

### Distinção entre roteamento lexical, descoberta, ativação real e eficácia
- **Roteamento lexical (`scripts/skills.py route`):** ranking BM25 offline sobre nomes e descrições — útil apenas como teste estático de clareza léxica e pré-filtragem sem modelo; **não mede descoberta nem ativação real**.
- **Descoberta (`scripts/skills.py doctor --probe` / inspeção nativa):** confirma se a plataforma lista a skill ou o agente no contexto inicial da sessão (exato sem chamada paga no Codex via `codex debug prompt-input` e no evento `init` do Claude Code; no Antigravity exige sessão/chamada ao modelo).
- **Ativação real (`evals/activation.json` via `evals/run_agents.py`):** mede se um modelo real carrega a skill certa diante de um pedido natural que nunca cita o nome dela — **não executado** nesta consolidação (orçamento zero).
- **Eficácia entregue (níveis 5–7 / checagens ocultas):** mede se a skill melhora o resultado final verificável — **não executada** para as 13 novas skills nem para os 4 novos agentes, que permanecem classificados como **experimentais / não avaliados em campo**.

### Permissões declaradas vs. efetivamente aplicadas por plataforma
- **Claude Code:** aplica `tools` e `disallowedTools` por agente (`strategic-advisor`, `chief-of-staff`, `business-analyst` e `leadership-coach` não têm `Edit`/`Write`/`Bash`); quando um agente declara `shell`, o shell ainda pode escrever arquivos.
- **Codex:** **não existe lista de ferramentas por agente**. A restrição "somente leitura" nos 4 novos agentes é apenas comportamental, a menos que a sessão pai seja iniciada com `--sandbox read-only`.
- **Antigravity:** aplica lista explícita de ferramentas e `commandExecutionPolicy: off` para agentes sem `shell`; a descoberta de agentes sem abrir sessão não é verificável por CLI.

### Comportamento aditivo de perfis
- `python scripts/skills.py install --profile <perfil>` é **aditivo**: cria links/inclui entradas no manifesto do perfil escolhido e **não remove** skills já instaladas anteriormente. Para reduzir de uma instalação completa para um perfil menor, rode `python scripts/skills.py uninstall` antes de instalar o perfil desejado.

### Validações executadas vs. omitidas (orçamento zero de API)
- **Executadas (determinísticas e estáticas):**
  - Validação estrutural e de links de 80 pacotes (`scripts/validate_skills.py`): **PASS** (0 erros).
  - Linter de ativação (`scripts/skills.py lint-activation`): **PASS** (0 novos pares ≥ 0,30; total reduzido de 7 para 5; 0 flags nas 13 novas e 12 aprimoradas).
  - Roteamento lexical BM25 (`scripts/skills.py route`, 13 cenários pt-BR): **PASS** (13/13 top-1 — sinal léxico apenas).
  - Catálogo `README.md` (`scripts/skills.py catalog --check`), referências sincronizadas (`scripts/sync_skill_references.py`), contratos de eval (`scripts/check_skill_evals.py`: 48 casos) e agentes (`scripts/agents.py check`): **PASS**.
  - Suíte `unittest`: na PR #33 **59 coletados** (`53 aprovados`, `6 pulados` por ausência de Playwright Chromium); com a PR #34 **64 coletados** (`58 aprovados`, `6 pulados`).
- **Omitidas (SKIP intencional — orçamento zero para experimentos pagos):**
  - Rodadas pagas com modelos (`evals/run_agents.py`) e painéis comparativos.
  - Verificação de descoberta no Antigravity via `agy -p` (exige chamada ao modelo).
- **Restrições de ambiente em entregas futuras:** verificações visuais de `.docx`/`.pptx`/`.pdf` e recálculo automático de `.xlsx` dependem de LibreOffice (`soffice`), Poppler (`pdftoppm`) ou navegador headless na máquina de execução; quando ausentes, as skills instruem marcar a checagem visual/recálculo como **BLOCKED**.
