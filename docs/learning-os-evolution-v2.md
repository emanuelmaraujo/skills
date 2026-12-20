# Evolução do Ecossistema de Aprendizagem, Carreira e Avaliação Independente (v2 — 2026-12)

Registro arquitetural das decisões que evoluem o grupo `learning-research` e seus agentes canônicos na biblioteca pública `emanuelmaraujo/skills`, mantendo separação estrita entre **conhecimento pedagógico generalista** (neste repositório) e **dados pessoais de estudo** (em workspaces privados como o Learning OS).

## 1. Fundamentos científicos incorporados na v2

Além da base consolidada em [learning-science-and-research-evolution.md](learning-science-and-research-evolution.md) (Roediger & Karpicke 2006; Cepeda et al. 2006/2008; Dunlosky et al. 2013; Sweller/Kalyuga 2003; Kirschner et al. 2006; Hattie & Timperley 2007; Shute 2008; Ericsson et al. 1993; Bastani et al. 2025; Kestin et al. 2025), esta evolução incorpora referências verificadas em 2026-12-20:

- **Efeito de hipercorreção:** Butterfield & Metcalfe (2001, DOI `10.1037/0278-7393.27.6.1491`) — erros cometidos com alta confiança sinalizam modelos mentais equivocados urgentes e mostraram maior taxa de correção após feedback no reteste curto (~5 min), exigindo retestes espaçados posteriores para consolidar retenção de longo prazo.
- **Dificuldades desejáveis e autorregulação cíclica:** Bjork (1994), Bjork & Bjork (2011) e Zimmerman & Schunk (2011, DOI `10.4324/9780203839010`) — calibrando esforço produtivo e ciclos de planejamento/execução/autorreflexão em rotinas variáveis.
- **Curva em lei de potência (FSRS / DSR):** modelo $R(t, S) = (1 + \text{fator} \cdot t/S)^{-w}$ com $\text{fator} = 0{,}9^{-1/w} - 1$ (no FSRS-4.5/5, $w = 0{,}5$ e $\text{fator} = 19/81$, garantindo $R(S,S) = 0{,}90$; no FSRS-6/2025, $w$ passou a ser treinável). Em dados individuais esparsos, evita-se sobreajuste (como DKT/redes neurais), distinguindo explicitamente heurísticas inspiradas no DSR de calibração FSRS individual real (via exportação TSV para o Anki).
- **Lições das plataformas de tutoria com IA (2025–2026):** análises recentes de modos pedagógicos (LearnLM/Guided Learning, OpenAI Study Mode, Claude Learning Mode, Khanmigo) convergem em que o principal gargalo prático após guardrails pedagógicos é **alta fricção comportamental / baixa adesão** e ausência de verificação independente atrasada fora do chat.
- **Avaliação comportamental em soft skills:** *Situational Judgment Tests* (McDaniel et al., 2001, DOI `10.1037/0021-9010.86.4.730`; McDaniel et al., 2007, DOI `10.1111/j.1744-6570.2007.00065.x`; Christian, Edwards & Bradley, 2010, DOI `10.1111/j.1744-6570.2009.01163.x`) combinados operacionalmente com rubricas observáveis `BARS 1–4`, em substituição a tipologias de personalidade sem validade preditiva.

## 2. Decisões arquiteturais (skills vs. agentes vs. ferramentas determinísticas)

| Componente | Decisão | Justificativa arquitetural e limites reais |
| --- | --- | --- |
| `career-development-and-interviews` | **Nova skill** (`learning-research`) | Preenche lacuna real de análise de vagas (`obrigatório` vs. `desejável`), separação entre experiência declarada, `N3` assistido e `N4` independente, pisos amostrais autônomos, portfólio ético sem fabricação, curadoria de cursos e simulação de entrevistas técnicas/STAR/SJT. Overlap verificado `< 0.30`. |
| `adaptive-learning-tutor` | **Aprimorada (referência sob demanda)** | Adiciona `references/adaptive-sessions-and-portability.md`: sessões adaptativas de 5–120 min + energia, retomada sem culpa, hipercorreção, incerteza em amostras pequenas, monitoramento de dependência de IA, SJT/`BARS 1–4` e protocolo portátil cross-AI. |
| `exam-preparation` | **Aprimorada (referência sob demanda)** | Adiciona `references/certification-and-multi-goal-reuse.md`: fluxo especializado para certificações profissionais (documentação oficial, laboratórios, zero dumps), reaproveitamento multialvo com delta contextual explícito e pisos amostrais de prontidão. |
| `instructional-design` | **Aprimorada (referência sob demanda)** | Adiciona `references/reusable-content-factory.md`: contrato pedagógico de materiais reutilizáveis, anti-duplicação antes de gerar, pacotes NotebookLM/Anki TSV e trilhas de leitura confirmada + verificação ativa. |
| `learning-assessor` | **Novo agente** (`role: approve`, `[read]`) | Separa avaliação cega e auditoria psicométrica da sessão de tutoria (sem pré-carregar `adaptive-learning-tutor` e sem `edit`/`shell`/`web`/`delegate`, validado por `scripts/agents.py`). **Limites honestos por camada:** no Claude Code a allowlist de ferramentas é imposta pela plataforma, mas `Read`/`Grep`/`Glob` não têm *path-jail* (o chamador deve fornecer entrada *clean-room* sem gabaritos/dicas); no Codex exige `--sandbox read-only` na sessão pai; no Antigravity é comportamental + portão de aprovação. |
| `learning-architect` | **Novo agente** (`role: investigate`, `[read, web]`) | Sintetiza editais, blueprints oficiais de certificações, vagas e métricas de retenção/ROI em roadmaps multialvo sem permissão declarada de edição (sujeito às mesmas 3 camadas de enforcement descritas em `agents/README.md`). |
| `leadership-coach` | **Aprimorado (sob demanda)** | Incorpora `adaptive-learning-tutor` sob demanda e suporte a prática deliberada de soft skills via SJT/BARS, evitando criar um agente redundante (`soft-skills-coach`). |
| Outros 10 papéis candidatos | **Rejeitados como agentes autônomos** | Agendamento, cálculo de lacunas, deduplicação e sincronização pertencem a CLIs determinísticos (custo zero de tokens e 100% reproduzíveis); tutoria, concursos, carreira e produção didática pertencem às skills acima; literatura científica já pertence a `research-intelligence`. |

## 3. Limitações e política de evidência

- Validações determinísticas (`validate_skills.py`, `lint-activation`, `route`, `catalog --check`, `sync_skill_references.py`, `check_skill_evals.py`, `agents.py check`, build multiplataforma e suíte `unittest` incluindo testes positivos e adversariais dos checkers ocultos) executam offline.
- Avaliações reais com modelos (Claude Code / Antigravity / Codex) usam exclusivamente assinaturas existentes em workspaces isolados, sem instalação global prévia; resultados de `n=1` são reportados como observações, nunca taxas.
- Nenhuma eficácia pedagógica humana é declarada como comprovada antes de coleta longitudinal em uso real.
