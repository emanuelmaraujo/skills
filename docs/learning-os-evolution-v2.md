# Evolução do Ecossistema de Aprendizagem, Carreira e Avaliação Independente (v2 — 2026-12)

Registro arquitetural das decisões que evoluem o grupo `learning-research` e seus agentes canônicos na biblioteca pública `emanuelmaraujo/skills`, mantendo separação estrita entre **conhecimento pedagógico generalista** (neste repositório) e **dados pessoais de estudo** (em workspaces privados como o Learning OS).

## 1. Fundamentos científicos incorporados na v2

Além da base consolidada em [learning-science-and-research-evolution.md](learning-science-and-research-evolution.md) (Roediger & Karpicke 2006; Cepeda et al. 2006/2008; Dunlosky et al. 2013; Sweller/Kalyuga 2003; Kirschner et al. 2006; Hattie & Timperley 2007; Shute 2008; Ericsson et al. 1993; Bastani et al. 2025; Kestin et al. 2025), esta evolução incorpora:

- **Efeito de hipercorreção:** Butterfield & Metcalfe (2001, DOI `10.1037/0278-7393.27.6.1491`) — erros cometidos com alta confiança sinalizam modelos mentais equivocados urgentes e respondem excepcionalmente bem a feedback explicativo imediato seguido de reteste curto.
- **Dificuldades desejáveis e autorregulação cíclica:** Bjork (1994), Bjork & Bjork (2011) e Zimmerman & Schunk (2011, DOI `10.4324/9780203839010`) — calibrando esforço produtivo e ciclos de planejamento/execução/autorreflexão em rotinas variáveis.
- **Curva de esquecimento em lei de potência (FSRS / DSR):** modelo $R(t, S) = (1 + \text{fator} \cdot t/S)^{-w}$ da comunidade *Open Spaced Repetition* (Jarrett Ye, 2022–2024), superior a heurísticas fixas e combinável com pisos amostrais bayesianos simples ($\text{Beta}(1,1)$) para evitar sobreajuste (como DKT/redes neurais) em dados individuais esparsos.
- **Evidência 2025–2026 de tutores de IA:** resultados de campo de LearnLM / Guided Learning, OpenAI Study Mode e do RCT longitudinal de 2 anos do Khanmigo (2026) mostrando que o principal gargalo prático após guardrails pedagógicos é **baixa fricção comportamental e verificação independente consistente**.
- **Avaliação comportamental em soft skills:** *Situational Judgment Tests* (SJTs) + *Behaviorally Anchored Rating Scales* (BARS) apoiados em meta-análises de psicologia organizacional (McDaniel et al., 2001; Christian et al., 2010; Lievens et al.) em substituição a tipologias de personalidade sem validade preditiva.

## 2. Decisões arquiteturais (skills vs. agentes vs. ferramentas determinísticas)

| Componente | Decisão | Justificativa arquitetural |
| --- | --- | --- |
| `career-development-and-interviews` | **Nova skill** (`learning-research`) | Preenche lacuna real de análise de vagas (`obrigatório` vs. `desejável`), separação entre experiência declarada e competência comprovada, portfólio ético sem fabricação, curadoria de cursos (conclusão ≠ aprendizagem) e simulação de entrevistas técnicas/STAR/SJT. Overlap verificado `< 0.30` contra todas as 90 skills anteriores. |
| `adaptive-learning-tutor` | **Aprimorada (referência sob demanda)** | Adiciona `references/adaptive-sessions-and-portability.md`: sessões adaptativas de 5–120 min + energia, retomada sem culpa, hipercorreção, incerteza em amostras pequenas, monitoramento de dependência de IA, SJT/BARS para soft skills e protocolo portátil cross-AI. |
| `exam-preparation` | **Aprimorada (referência sob demanda)** | Adiciona `references/certification-and-multi-goal-reuse.md`: fluxo especializado para certificações profissionais (documentação oficial, laboratórios, zero dumps), reaproveitamento multialvo com delta contextual explícito e pisos amostrais de prontidão. |
| `instructional-design` | **Aprimorada (referência sob demanda)** | Adiciona `references/reusable-content-factory.md`: contrato pedagógico de materiais reutilizáveis, anti-duplicação antes de gerar, pacotes NotebookLM/Anki TSV e trilhas de leitura confirmada + verificação ativa. |
| `learning-assessor` | **Novo agente** (`role: verify`, `[read]`) | **Isolamento estrutural real:** impede contaminação entre tutoria (dicas/explicações) e avaliação cega (gabarito travado, correção fria, auditoria psicométrica/factual de questões e materiais). Sem shell, web, edit ou delegate. |
| `learning-architect` | **Novo agente** (`role: investigate`, `[read, web]`) | Sintetiza editais, blueprints oficiais de certificações, vagas e métricas de retenção/ROI em roadmaps multialvo sem permissão de editar skills globais nem históricos privados. |
| `leadership-coach` | **Aprimorado (sob demanda)** | Incorpora `adaptive-learning-tutor` sob demanda e suporte a prática deliberada de soft skills via SJT/BARS, evitando criar um agente redundante (`soft-skills-coach`). |
| Outros 10 papéis candidatos | **Rejeitados como agentes autônomos** | Agendamento DSR, cálculo de lacunas, deduplicação e sincronização pertencem a CLIs determinísticos (custo zero de tokens e 100% reproduzíveis); tutoria, concursos, carreira e produção didática pertencem às skills acima; literatura científica já pertence a `research-intelligence`. |

## 3. Limitações e política de evidência

- Todas as validações executadas nesta entrega são **determinísticas e offline** (`validate_skills.py`, `lint-activation`, `route`, `catalog --check`, `sync_skill_references.py`, `check_skill_evals.py`, `agents.py check`, build multiplataforma e suíte `unittest`).
- Rodadas pagas de modelos (`evals/run_agents.py`) e instalação global (`skills.py install` / `agents.py install`) permanecem **SKIP** até autorização explícita.
- Nenhuma eficácia pedagógica humana é declarada como comprovada antes de coleta longitudinal em uso real.
