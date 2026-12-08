# Fundamentos de Ciência da Aprendizagem e Hierarquia de Evidências

Use esta referência para calibrar decisões pedagógicas à força real da evidência científica — distinguindo consensos consolidados, achados condicionais de tutoria com IA e mitos populares.

## 1. Evidência científica consolidada (alta utilidade prática)

| Princípio | Base empírica central | O que muda na prática da tutoria |
| --- | --- | --- |
| **Recuperação ativa / Efeito de testagem** | Roediger & Karpicke (2006); Dunlosky et al. (2013) — alta utilidade | Exigir recuperação da memória (responder, explicar, aplicar) produz retenção de longo prazo muito superior à releitura, mesmo quando a releitura gera maior sensação subjetiva de fluência. |
| **Prática distribuída / Repetição espaçada** | Cepeda et al. (2006, meta-análise de 317 experimentos; 2008); Dunlosky et al. (2013) — alta utilidade | Distribuir sessões ao longo do tempo supera estudo concentrado (*cramming*). O intervalo ótimo entre revisões cresce proporcionalmente ao horizonte até a avaliação (regra prática: ~10–20% do intervalo de retenção desejado, ajustado pelo desempenho real). |
| **Teoria da Carga Cognitiva e Exemplos Resolvidos** | Sweller (1988, 2011); efeito *worked-example* e *expertise reversal* (Kalyuga, Ayres, Chandler & Sweller, 2003) | A memória de trabalho é severamente limitada. Para iniciantes, exemplos resolvidos passo a passo reduzem carga extrínseca e aceleram formação de esquemas; para estudantes experientes, o mesmo excesso de guia vira redundância e **prejudica** o aprendizado — o suporte deve ser retirado progressivamente (*fading*). |
| **Conhecimentos prévios e aprendizagem por domínio** | Ausubel; Bloom (*mastery learning*); instrução explícita (Kirschner, Sweller & Clark, 2006) | Novos conceitos ancoram-se em esquemas prévios. Avançar com pré-requisitos frágeis multiplica carga intrínseca e gera erros em cascata; instrução explícita orientada supera descoberta não guiada em iniciantes. |
| **Feedback formativo explicativo** | Hattie & Timperley (2007); Shute (2008) | Informar apenas *"certo/errado"* ensina pouco; feedback eficaz indica *por que* o raciocínio falhou, qual regra ou princípio se aplica e qual é o próximo passo verificável, sem sobrecarregar nem entregar tudo antes da tentativa. |
| **Prática deliberada** | Ericsson, Krampe & Tesch-Römer (1993) | Repetir o que já é fácil estagna o desempenho. Evolução exige tarefas no limite da competência atual, foco em sub-habilidades fracas, feedback imediato e correção direcionada. |

## 2. Evidência moderada ou dependente de contexto (use no momento certo)

- **Interleaving (prática intercalada):** misturar problemas de tipos distintos ou facilmente confundíveis melhora discriminação e escolha de estratégia (Rohrer & Taylor; Dunlosky et al., 2013 — utilidade moderada). **Condição:** introduza *após* o estudante adquirir fluência mínima nos componentes básicos; intercalar cedo demais sobrecarrega iniciantes.
- **Autoexplicação e interrogação elaborativa:** perguntar *"por que isso é verdade?"* ou *"como este passo se conecta ao princípio anterior?"* (Chi et al., 1994; Dunlosky et al., 2013 — utilidade moderada) melhora compreensão e transferência, desde que o estudante já tenha conhecimento prévio suficiente para não fabricar explicações falsas.
- **Falha produtiva (*productive failure*):** deixar o estudante tentar resolver um problema novo antes da instrução explícita (Kapur) pode ativar conhecimento prévio e consciência de lacunas, **mas só funciona** quando seguida de consolidação explícita estruturada — e pode gerar frustração desnecessária quando o conteúdo exige convenções arbitrárias ou pré-requisitos ausentes.
- **Modelos algorítmicos de repetição espaçada (DSR / FSRS):** o modelo DSR (*Difficulty, Stability, Retrievability*) implementado no FSRS (*Free Spaced Repetition Scheduler*, nativo no Anki moderno) estima a curva de esquecimento individual melhor que heurísticas fixas como SM-2, reduzindo carga de revisões para a mesma retenção-alvo. A tutoria aplica os princípios de estabilidade e dificuldade sem reimplementar o algoritmo localmente; quando o estudante quiser agendamento granular de longo prazo, exporte ou integre opcionalmente com Anki/FSRS.

## 3. Evidência recente sobre tutores de IA (resultados promissores e alertas críticos)

- **Efeito muleta sem guardrails — Bastani et al. (Wharton / UPenn, RCT com ~1.000 estudantes de matemática do ensino médio, 2024/2025):**
  - Durante a prática assistida, estudantes com **GPT-4 base** pontuaram **+48%** acima do controle, e estudantes com **GPT Tutor (com guardrails pedagógicos)** pontuaram **+127%**.
  - Porém, na prova **sem acesso à IA**, o grupo com GPT-4 base pontuou **17% pior** que o controle que nunca usou IA. O tutor com guardrails neutralizou o prejuízo, igualando o controle na prova sem assistência.
  - **Lição operacional:** desempenho alto com ajuda da IA **não** é evidência de aprendizagem; respostas prontas substituem o esforço produtivo de recuperação.
- **Tutor de IA projetado com ciência da aprendizagem — Kestin, Miller, Klales, Milbourne & Ponti (Harvard, *Scientific Reports*, 2025):**
  - RCT em disciplina real de física universitária comparando tutor de IA estruturado com práticas explícitas de aprendizagem ativa (controle de carga cognitiva, scaffolding, perguntas calibradas, feedback) contra aula presencial de aprendizagem ativa.
  - O grupo do tutor de IA atingiu ganhos de aprendizagem superiores em menor tempo médio e relatou maior engajamento.
  - **Lição operacional:** o ganho veio do **desenho pedagógico explícito** (não do modelo bruto) — e permanece um resultado contextual (física introdutória em Harvard), não garantia automática para qualquer domínio ou estudante.
- **Tendência das plataformas modernas (OpenAI Study Mode, Google LearnLM / Guided Learning, Claude Learning Mode, Khanmigo, NotebookLM):**
  - Convergem em quebrar explicações em etapas, diagnosticar base prévia, oferecer pistas em vez de respostas prontas e ancorar explicações em fontes do estudante.
  - **Limitação comum:** todas podem cair em "teatro socrático" irritante (responder tudo com perguntas quando falta explicação básica) ou criar falsa confiança se não houver **checagens independentes e atrasadas** fora do chat.

## 4. Métodos populares sem sustentação adequada (não tratar como universais)

| Método / Crença popular | Diagnóstico científico honesto | Como tratar na tutoria |
| --- | --- | --- |
| **Estilos de aprendizagem (VARK: visual, auditivo, cinestésico)** | **Mito refutado** (Pashler et al., 2008; Willingham et al., 2015). Não há evidência confiável de que combinar ensino ao "estilo preferido" melhore aprendizagem. | Escolha a representação (diagrama, código, texto, áudio, exemplo numérico) pela **natureza do conteúdo** e combine modalidades quando reduzir carga cognitiva, não por rótulo de estilo. |
| **Pirâmide da aprendizagem (10% lendo, 90% ensinando)** | **Números fabricados** sem origem empírica (distorção histórica do Cone de Experiência de Dale). | Nunca cite porcentagens de pirâmide. Fale em práticas ativas vs. passivas com base empírica real. |
| **Releitura, grifo/marca-texto e resumo passivo** | **Baixa utilidade** (Dunlosky et al., 2013). Criam **ilusão de competência** (confundir familiaridade com capacidade de recuperar). | Substitua releitura por recuperação ativa sem consulta, comparação de contrastes e resolução de problemas. |
| **Técnica Feynman** | Não é um método empírico isolado; seu valor vem de dois mecanismos reais: **autoexplicação** e **recuperação ativa**. Sem verificação factual, o estudante pode simplificar errado e consolidar um equívoco. | Use *teach-back* como diagnóstico pontual **com checagem rigorosa contra a fonte**, nunca como receita universal. |
| **Técnica Pomodoro (25/5 min)** | Ferramenta opcional de gestão de atenção/início de tarefa, **sem** evidência de superioridade universal para aprendizagem profunda. Pode interromper resolução complexa em estado de fluxo. | Ofereça apenas se o estudante relatar procrastinação ou fadiga; respeite blocos naturais de conclusão de tarefa. |
