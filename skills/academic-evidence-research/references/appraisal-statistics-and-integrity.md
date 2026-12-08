# Avaliação Metodológica, Estatística Inferencial e Integridade Acadêmica

Use esta referência para julgar a força real de estudos individuais e revisões, evitar armadilhas estatísticas comuns e manter integridade científica.

## 1. Hierarquia contextual de evidências (e quando usar GRADE)

A qualidade da evidência não é uma escada mecânica única para todas as ciências — depende da **adequação do desenho à pergunta**:

- **Perguntas de efeito causal de intervenção** (medicina, educação experimental, políticas): revisões sistemáticas de ensaios controlados randomizados (RCTs) bem conduzidos ocupam o topo, seguidas por RCTs individuais, quase-experimentos (diferenças-em-diferenças, regressão descontínua, variáveis instrumentais), coortes prospectivas, caso-controle e relatos observacionais. **Atenção:** uma meta-análise de estudos enviesados (*garbage in, garbage out*) vale menos que um único estudo rigoroso pré-registrado.
- **Perguntas de prognóstico, prevalência ou exposição de longo prazo:** coortes longitudinais representativas e estudos populacionais podem ser mais adequados que RCTs (muitas vezes antiéticos ou inviáveis).
- **Engenharia, ciência da computação e sistemas de IA:** experimentos controlados reprodutíveis com baselines fortes, estudos de ablação, avaliação fora da distribuição (*out-of-distribution*), análise de variância entre sementes/execuções e validação em ambiente real.
- **Quando usar GRADE:** utilize GRADE (*Grading of Recommendations Assessment, Development and Evaluation*) principalmente em sínteses de intervenções/desfechos quantitativos — avaliando fatores que **rebaixam** certeza (risco de viés, inconsistência/heterogeneidade, evidência indireta, imprecisão/IC amplo, viés de publicação) e fatores que podem **elevar** certeza em observacionais (efeito muito grande, gradiente dose-resposta). Não force GRADE em artigos puramente teóricos, matemáticos ou qualitativos.

## 2. Catálogo de vieses, confundidores e ameaças à validade

| Categoria | Ameaça específica | Pergunta diagnóstica ao ler o estudo |
| --- | --- | --- |
| **Validade interna** | **Viés de seleção** | Os grupos eram comparáveis no início ou quem entrou no tratamento já era diferente (ex.: mais motivado)? |
| **Validade interna** | **Confundimento (*confounding*)** | Existe uma terceira variável ligada tanto à exposição quanto ao desfecho que explica a associação? |
| **Validade interna** | **Viés de atrito (*attrition*)** | Quantos participantes abandonaram cada grupo? A perda foi diferencial (ex.: quem piorou desistiu)? |
| **Validade interna** | **Viés de medição / Hawthorne / vazamento** | O avaliador ou participante sabia a alocação? Em ML/IA, houve *data leakage* entre treino e teste? |
| **Validade interna** | **Viés de colisor (*collider*)** | Condicionar/filtrar a amostra por um efeito comum criou correlação espúria (ex.: analisar só pacientes hospitalizados)? |
| **Validade externa** | **Generalização restrita** | A amostra (ex.: universitários de elite, hardware específico, tarefa artificial) representa o contexto onde queremos aplicar o resultado? |
| **Literatura** | **Viés de publicação (*file-drawer*)** | Estudos nulos ficaram engavetados? Há pré-registro ou funil assimétrico na meta-análise? |
| **Análise** | ***p*-hacking e HARKing** | Houve múltiplos testes sem correção, troca de desfecho primário após ver os dados ou formulação de hipótese *post hoc* apresentada como prévia? |

## 3. Estatística inferencial: significância estatística ≠ relevância prática

Nunca reduza um estudo a *"deu p < 0,05, logo funciona"*. Verifique sempre seis elementos:

1. **Tamanho de efeito (*effect size*):** qual a magnitude real? Exemplos: diferença padronizada de médias (**Cohen's *d*** ou **Hedges' *g***), risco relativo (**RR**), razão de chances (**OR**), diferença absoluta de risco (**ARR**) e número necessário para tratar (**NNT**), variância explicada ($R^2$). Um efeito minúsculo pode ter $p < 0,001$ apenas porque a amostra é gigante.
2. **Intervalo de confiança (IC 95%):** mostra a faixa de valores compatíveis com os dados. Um IC muito amplo indica imprecisão severa, mesmo quando estatisticamente significativo.
3. **O que o *p*-valor NÃO significa:** *p*-valor **não** é a probabilidade de a hipótese nula ser verdadeira nem a probabilidade de o resultado ser obra do acaso. Além disso, *"ausência de evidência (p > 0,05) não é evidência de ausência"* — verifique o **poder estatístico** e o tamanho amostral ($n$).
4. **Risco absoluto vs. risco relativo:** sempre traduza reduções relativas (*"reduziu risco em 50%"*) para escala absoluta (*"caiu de 2% para 1%"*) quando a taxa base estiver disponível.
5. **Comparações múltiplas:** testar 20 subgrupos ou 20 métricas sem correção ou pré-registro produz falsos positivos esperados por acaso.
6. **Heterogeneidade em meta-análises ($I^2$, intervalo de predição):** efeito médio positivo com alta heterogeneidade pode esconder contextos onde a intervenção é nula ou nociva.

## 4. Correlação, causalidade e reprodutibilidade

- **Correlação não prova causalidade:** associação observada pode refletir causa direta ($X \to Y$), causalidade reversa ($Y \to X$), confundidor comum ($Z \to X, Z \to Y$) ou viés de seleção.
- **Critérios de apoio causal:** priorize randomização bem executada, identificação quase-experimental crível, explicitação de pressupostos (ex.: DAG causal) e testes de falsificação. Critérios de Bradford Hill (força, consistência, temporalidade, gradiente dose-resposta, plausibilidade) são **heurísticas de análise**, não prova matemática automática.
- **Reprodutibilidade e transparência:** verifique disponibilidade de pré-registro, protocolo, dados abertos, código/scripts, versões de dependências e se houve **replicação independente** por outro grupo de pesquisa. Registre conflitos de interesse financeiros ou institucionais declarados pelos autores.
