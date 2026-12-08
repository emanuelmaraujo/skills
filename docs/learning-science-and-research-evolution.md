# Evolução de Ciência da Aprendizagem, Tutoria Adaptativa e Inteligência Científica (2026-12)

Registro objetivo da pesquisa em fontes externas, fundamentação científica, confronto com as 80 skills e 11 agentes existentes, decisões arquiteturais, novas skills, aprimoramentos proporcionais, critérios de avaliação em estudos reais e limitações conhecidas.

## 1. Diagnóstico do estado base (`main` em `325da11`)

- **Inventário base:** 80 skills em 14 grupos (`library.json`), 11 agentes canônicos (`agents/`), 9 perfis de instalação e **102** upstreams monitorados (`upstreams.json`, todos com `automatic_import: false`).
- **Lacunas identificadas no domínio de aprendizagem, avaliações e pesquisa científica:**
  1. Inexistia uma especialização em **ciência da aprendizagem e tutoria adaptativa** capaz de calibrar explicação direta, exemplos resolvidos, recuperação ativa, espaçamento, diagnóstico de erros conceituais e retirada gradual de suporte (*fading*) sem cair em "teatro socrático" nem gerar efeito muleta.
  2. Inexistia especialização para **preparação para concursos, certificações e provas** com rastreabilidade estrita a editais/retificações/syllabuses, engenharia de questões com proveniência obrigatória (`OFICIAL` / `ADAPTADA` / `INÉDITA`), simulados sem pistas e caderno de erros.
  3. Inexistia especialização em **design instrucional** (Backward Design, ADDIE iterativo, Bloom, alinhamento construtivo, andragogia, acessibilidade educacional e avaliação de efetividade) que orquestrasse as skills existentes de documentos, apresentações, diagramas e vídeo sem duplicar engenharia de arquivos.
  4. Inexistia especialização em **pesquisa acadêmica e avaliação crítica de evidências** (formulação de perguntas por domínio, busca reproduzível, revisões narrativas/escopo/sistemáticas, PRISMA/PICO/GRADE quando pertinentes, vieses, validade, tamanho de efeito, causalidade e verificação rigorosa de DOIs), e o agente `research-intelligence` não dispunha dessa base sob demanda.

## 2. Referências externas efetivamente inspecionadas (2026-12-08)

Todos os 8 repositórios indicados foram verificados diretamente via API do GitHub (existência, branch padrão, SHA fixado, licença real e arquivos `SKILL.md` / `references/` / `docs/`). Nenhum instalador externo foi executado e nenhum código ou texto proprietário/incompatível foi copiado; todos os princípios aproveitados foram reescritos originalmente em português com base na literatura científica primária.

| Repositório | SHA revisado (`2026-12-08`) | Licença verificada | Conhecimento/padrões observados | O que foi rejeitado / restrições |
| --- | --- | --- | --- | --- |
| `GarethManning/education-agent-skills` | `17b648edd3ae` | **CC BY-SA 4.0** (ShareAlike — *NOASSERTION* na API, confirmada no arquivo `LICENSE`) | Taxonomia clara de táticas pedagógicas (worked-example fading, progressive hint ladder, retrieve-first gate, confidence calibration, unassisted evidence checkpoint, error diagnosis). | **Restrição legal ShareAlike:** nenhum texto ou arquivo copiado/remixado. Também rejeitada a fragmentação em 165 micro-skills com 8 roteadores (alto custo de catálogo). |
| `mattpocock/skills` (`skills/productivity/teach`) | `9169c92c5e53` | **MIT** | Workspace de ensino persistente (`MISSION.md`, `RESOURCES.md`, `learning-records/0001-*.md` estilo ADR para ZPD) e regra *"Never trust your parametric knowledge"*. | `disable-model-invocation: true`, foco exclusivo em lições HTML sem editais, sem repetição espaçada e sem separação formal de domínio assistido vs. independente. |
| `mordor-forge/study-skill` | `4a2ae45945a4` | **Sem licença** (*All rights reserved* por padrão) | Conceito de "One Study Home" (`docs/adr/0006-one-study-home.md`), escrita explícita por tópico, revisão com teto e retomada sem culpa após pausas. | **Sem licença:** apenas observação conceitual, zero cópia. Rejeitado acoplamento a CLI em Go, estado `.fsrs/` próprio e hooks automáticos de sessão. |
| `toddward/the-learning-skill` | `764f77764e9a` | **MIT** | Contraste explícito contra "ilusão de competência", exportação opcional de TSV para Anki e harness de avaliação no workspace. | Trata técnica Feynman no mesmo patamar de evidência que recuperação ativa/espaçamento; gatilho monolítico que mistura tutoria, prova e geração de flashcards; scripts automáticos de pasta `stuff_to_learn/`. |
| `K-Dense-AI/scientific-agent-skills` | `06ce43d05936` | **MIT** | Rigor de `literature-review`, `peer-review` e `hypothesis-generation`: distinção observação/pergunta/hipótese/mecanismo, reconciliação PRISMA 2020 (registros vs. relatórios vs. estudos), fronteiras de confidencialidade e não-fabricação, e alerta de que busca web ranqueada não é revisão sistemática. | 177 skills majoritariamente de bioinformática/química/medicina e dependências opcionais pagas (`OPENROUTER_API_KEY`, `parallel-cli`). |
| `michalstrnadel/source-to-skill` | `9b6c741f3675` | **MIT** | Destilação com proveniência (`source.json`), links com timestamp exato (`&t=`), segmentação sob demanda e regras de quiz ancorado na fonte (*at most 1 in 4 bare recall*; ceder se a fonte apoiar o estudante). | Converter todo vídeo, livro ou podcast em skill global instalada polui o orçamento de listagem e a ativação — aproveitado em `agent-skill-quality-engineer` como **destilação para `references/`**, não para skills automáticas. |
| `dymchenkko/claude-study-agent` | `0ba05fdecb6e` | **MIT** | Citações `(arquivo loc)`, microtarefas variadas após blocos curtos, modo simulado com **zero pistas durante a prova**, relatório de prontidão (*Not ready / Borderline / Ready*) e `mistakes.md`. | Acoplamento ao Claude Code (`CLAUDE.md`, `.tools/study`, embeddings locais, `whisper.cpp`, escrita automática de memória a cada turno). |
| `phanthanhdieulinh/study-atlas` | `5e7de8f0ffe6` | **MIT** | Excelente disciplina de escrita de itens (`references/writing-guide.md`): enunciados autônomos, distratores plausíveis de mesma categoria e extensão equilibrada, proibição de "todas/nenhuma das anteriores" e pegadinhas artificiais, sinalização honesta de erros nos slides-fonte. | Acoplado a gerador monolítico de app HTML (`pymupdf` + build) sem alinhamento a editais oficiais ou tutoria adaptativa. |

### Plataformas e sistemas educacionais investigados

- **OpenAI Study Mode (2025–2026):** instruções de sistema orientadas a perguntas diagnósticas, explicações em camadas (controle de carga cognitiva), checagens formativas e feedback metacognitivo. Limitação: depende de aderência conversacional e ainda exige verificação independente fora do chat.
- **Google LearnLM e Guided Learning (Gemini):** família ajustada com princípios de ciência da aprendizagem (aprendizagem ativa, controle de carga cognitiva, scaffolding e pistas adaptativas) com pilotos/RCTs promissores.
- **Google NotebookLM:** ancoragem estrita em documentos fornecidos pelo usuário com citações, *Learning Guide*, quizzes/flashcards sob demanda e *Audio Overviews* úteis para revisão auditiva de fontes próprias (integrado como opção complementar no fluxo de estudos, nunca recriado).
- **Claude Learning Mode / Claude for Education:** postura de parceiro cognitivo com scaffolding passo a passo e separação entre ferramentas de educador e modo de aprendizagem; reforça o risco de responder sempre com perguntas se não houver equilíbrio com explicação direta.
- **Khan Academy e Khanmigo:** currículo estruturado orientado a domínio (*mastery*) combinado com tutoria guiada por IA; evidencia a necessidade de unir explicação explícita, prática verificada e revisão espaçada.
- **Anki e FSRS (*Free Spaced Repetition Scheduler*):** substitui a heurística fixa SM-2 pelo modelo de memória **DSR** (*Difficulty, Stability, Retrievability*) calibrado ao histórico do usuário, reduzindo carga de revisões (~20–30% em benchmarks abertos) para a mesma retenção-alvo. Integrado via exportação portátil TSV/CSV sem reimplementar banco SRS na biblioteca.

## 3. Fundamentação científica incorporada (e fronteiras de evidência)

- **Evidência consolidada (alta utilidade — proveniência verificada):** recuperação ativa / efeito de testagem (Roediger & Karpicke, 2006, DOI `10.1111/j.1467-9280.2006.01693.x`; Dunlosky et al., 2013, DOI `10.1177/1529100612453266`), prática distribuída e espaçamento escalado pelo intervalo de retenção (Cepeda et al., 2006, DOI `10.1037/0033-2909.132.3.354`; Cepeda et al., 2008, DOI `10.1111/j.1467-9280.2008.02209.x`), Teoria da Carga Cognitiva, efeito *worked-example* e *expertise reversal* (Kalyuga, Ayres, Chandler & Sweller, 2003, DOI `10.1207/S15326985EP3801_4`), instrução explícita orientada para iniciantes (Kirschner, Sweller & Clark, 2006, DOI `10.1207/s15326985ep4102_1`), feedback formativo explicativo (Hattie & Timperley, 2007, DOI `10.3102/003465430298487`; Shute, 2008, DOI `10.3102/0034654307313795`) e prática deliberada (Ericsson, Krampe & Tesch-Römer, 1993, DOI `10.1037/0033-295X.100.3.363`).
- **Evidência moderada / condicional:** *interleaving* (após fluência básica nos componentes), autoexplicação e interrogação elaborativa (com pré-requisitos presentes), falha produtiva (apenas com consolidação explícita posterior).
- **Evidência recente sobre tutores de IA:**
  - **Bastani et al. (*PNAS*, 2025, DOI `10.1073/pnas.2422633122`; RCT com ~1.000 estudantes de matemática):** acesso sem guardrails ao GPT-4 elevou o desempenho assistido (+48%), mas **reduziu em 17% o desempenho na prova independente sem IA** (efeito muleta). O tutor com guardrails pedagógicos neutralizou o prejuízo.
  - **Kestin, Miller, Klales, Milbourne & Ponti (Harvard, *Scientific Reports*, 2025, DOI `10.1038/s41598-025-97652-6`):** RCT em física universitária mostrou que um tutor de IA explicitamente projetado com ciência da aprendizagem superou aula presencial de aprendizagem ativa em menos tempo — demonstrando que o ganho vem do **desenho pedagógico explícito**, não do modelo bruto.
- **Mitos e métodos populares tratados com ceticismo honesto:** estilos de aprendizagem VARK (refutados: Pashler et al., 2008/2009, DOI `10.1111/j.1539-6053.2009.01038.x`), pirâmide de retenção (percentuais fabricados), releitura/grifo/resumo passivo (baixa utilidade e ilusão de fluência), técnica Feynman (útil apenas como *teach-back* verificado contra a fonte, não método universal) e Pomodoro (auxiliar opcional de foco, não lei de aprendizagem).

## 4. Confronto com as 80 skills e 11 agentes existentes

| Item analisado | Decisão | Justificativa e escopo |
| --- | --- | --- |
| `adaptive-learning-tutor` | **Nova skill** (`learning-research`) | Cobre pedagogia adaptativa, ciência da aprendizagem, reutilização de evidências recentes, explicação direta sob demanda, diagnóstico de erros, escada de pistas e distinção entre estágios N1–N4, retenção posterior e transferência. |
| `exam-preparation` | **Nova skill** (`learning-research`) | Cobre análise rastreável de editais/retificações/syllabuses, planejamento adaptativo pós-atraso, engenharia de questões com proveniência (`OFICIAL`/`ADAPTADA`/`INÉDITA`), 6 modos (incluindo simulado com trava) e caderno de erros. |
| `instructional-design` | **Nova skill** (`learning-research`) | Cobre Backward Design, ADDIE iterativo, Bloom, andragogia, acessibilidade educacional, roteiros multimodais/áudio e avaliação de efetividade (Kirkpatrick/LTEM), orquestrando as skills existentes de arquivos. |
| `academic-evidence-research` | **Nova skill** (`learning-research`) | Cobre perguntas de pesquisa (PICO/PCC/SPIDER/CIMO), busca reproduzível, revisões narrativas/escopo/sistemáticas (PRISMA 2020), vieses, validade, tamanho de efeito, IC, causalidade e verificação de DOIs sem fabricação. |
| `professional-productivity-management` | **Aprimorada (proporcional)** | Adicionada rotina sustentável de blocos de estudo, organização de materiais e replanejamento sem culpa após dias perdidos (`references/execution-cadence-and-meetings.md`). |
| `agent-skill-quality-engineer` | **Aprimorada (proporcional)** | Adicionada referência `references/source-to-reference-distillation.md` para destilar artigos, cursos, livros e podcasts em `references/` com proveniência, licença e barreira contra conversão automática em skills isoladas. |
| `negotiation-decision-support` | **Aprimorada (proporcional)** | Aprofundado raciocínio probabilístico (faixas explícitas, atualização bayesiana, taxa-base) e auditoria de argumentos/falácias (`references/negotiation-and-decision-methods.md`). |
| `business-intelligence-analysis` | **Aprimorada (proporcional)** | Aprofundada interpretação de evidências estatísticas e resultados científicos (tamanho de efeito, IC 95%, poder, risco absoluto vs. relativo) com encaminhamento para `academic-evidence-research`. |
| `team-leadership-management` | **Aprimorada (proporcional)** | Incorporada progressão de competências por prática acompanhada, retirada gradual de supervisão (*fading*) e checkpoints observáveis de autonomia (`references/leadership-models-and-conversations.md`). |
| `corporate-document-production` | **Aprimorada (proporcional)** | Adicionados gêneros *material didático/apostila* e *documento acadêmico/artigo* com integridade de referências e integração a `instructional-design` / `academic-evidence-research`. |
| `executive-presentation-design`, `editorial-diagram-design`, `ai-evaluation` | **Preservadas intactas** | Já bem delimitadas; referenciadas sob demanda por `instructional-design` e pelos protocolos de avaliação sem expansão indevida de escopo. |
| `research-intelligence` (agente) | **Aprimorado (sob demanda)** | Passa a incluir `academic-evidence-research` em `skills_on_demand` com orientação explícita para revisão científica, vieses/validade/efeito e verificação de DOIs. |
| `leadership-coach` (agente) | **Preservado intacto** | Escopo de liderança de pessoas preservado; rejeitada criação de agentes redundantes (`learning-coach`, `socratic-tutor`, `academic-researcher`). |
| `examiner` (candidato futuro) | **Não criado nesta etapa** | Documentado em `agents/README.md` como opção futura caso o uso real de `exam-preparation` mostre necessidade de isolamento estrito de contexto em simulados. |

## 5. Evolução antes vs. depois

| Dimensão | Antes (`main` @ `325da11`) | Depois desta evolução |
| --- | ---: | ---: |
| Total de skills | 80 | **84** (+4 novas, 6 aprimoradas) |
| Grupos de competência (`library.json`) | 14 | **15** (+`learning-research`) |
| Perfis de instalação (`library.json`) | 9 | **10** (+`education`: `learning-research` + `office-analytics`, 9 skills) |
| Agentes canônicos (`agents/`) | 11 | **11** (0 novos; `research-intelligence` aprimorado) |
| Upstreams monitorados (`upstreams.json`) | 102 | **109** (+7 novos + `mattpocock/skills` atualizado; todos `automatic_import: false`) |

## 6. Critérios de avaliação durante os estudos reais (não confundir resposta bonita com aprendizagem)

Nenhuma das 4 novas skills passou por benchmark pago nesta entrega (orçamento zero). A validação real de eficácia ocorrerá durante o uso prático (começando pela preparação para o concurso de TI da Rede Sarah), medindo **aprendizagem do estudante**, nunca apenas fluência aparente do modelo:

1. **Retenção após intervalos:** percentual de acerto independente em tópicos já estudados e retestados após intervalos adaptáveis (ex.: dias ou semanas) sem consulta prévia imediata — registrado separadamente de transferência.
2. **Compreensão conceitual:** capacidade de explicar o mecanismo e distinguir conceitos confundíveis sem erro conceitual (nível N2).
3. **Resolução independente (sem IA):** taxa de acerto em baterias e simulados resolvidos integralmente sem pistas, sem consulta, sem gabarito acessível durante a prova e sob limite de tempo (nível N4).
4. **Transferência para problemas inéditos:** desempenho em casos situacionais novos ou combinações intercaladas (*interleaving*) não vistos durante a explicação — registrado separadamente de retenção.
5. **Desempenho em questões oficiais:** evolução de acertos em provas oficiais reais da banca/área (separado de questões inéditas geradas por IA).
6. **Eficiência (tempo até domínio):** horas líquidas necessárias para sair de N1/N2 até N4 por disciplina/bloco do edital.
7. **Redução de erros recorrentes:** queda na reincidência dos mesmos padrões no `05-caderno-de-erros.md` ao longo de ciclos quinzenais.

## 7. Limitações conhecidas e validações executadas vs. omitidas

- **Executadas (determinísticas e gratuitas):** `scripts/validate_skills.py`, `scripts/skills.py lint-activation`, `scripts/skills.py route`, `scripts/skills.py catalog --check`, `scripts/sync_skill_references.py`, `scripts/check_skill_evals.py`, `scripts/agents.py check`, build/inspeção de adaptadores multiplataforma em diretório isolado e suíte `unittest` (incluindo novos testes determinísticos em `tests/test_learning_and_research.py`).
- **Omitidas (SKIP intencional — orçamento zero e proibição de instalação global antecipada):** rodadas pagas de modelo (`evals/run_agents.py`), `skills.py install` / `agents.py install` global no ambiente do usuário antes da revisão da PR.
- **Limitações operacionais:** as 4 novas skills permanecem classificadas como **experimentais / não avaliadas em campo** até acumularem evidência real de retenção e desempenho independente; o agente `research-intelligence` continua sem ferramenta de execução de software e sujeito aos limites de permissão por plataforma descritos em [agents/README.md](../agents/README.md).
