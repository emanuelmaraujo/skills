# Engenharia de Questões, Simulados e Análise de Erros

Use esta referência ao selecionar, adaptar, elaborar ou auditar questões de prova, ao conduzir simulados e ao analisar desempenho pós-teste.

## 1. Classificação obrigatória de proveniência

Toda questão entregue ao estudante deve declarar explicitamente sua origem no cabeçalho:

1. **`[OFICIAL]`** — questão integral de prova oficial verificada. Informe banca, órgão/instituição ou certificação, ano, cargo/exame, número da questão e status do gabarito definitivo (inclusive se houve alteração ou anulação).
2. **`[ADAPTADA — fonte: <identificação>]`** — questão derivada de prova oficial, norma ou texto-base identificado, declarando claramente o que foi adaptado (ex.: atualização legislativa, conversão de Certo/Errado para múltipla escolha, mudança de cenário).
3. **`[INÉDITA — gerada por IA]`** — questão elaborada para treino do tópico. **Nunca** rotule, simule cabeçalho de banca real ou insinue que uma questão inédita é oficial.

## 2. Critérios de qualidade psicométrica e editorial de questões

Ao elaborar ou revisar questões (múltipla escolha, certo/errado ou discursiva), verifique cada item contra estes 12 critérios:

1. **Correção factual verificável:** o gabarito precisa estar sustentado pela norma, documentação oficial, literatura consolidada ou texto-base citado. Se houver divergência doutrinária conhecida, não cobre como verdade absoluta sem especificar o referencial adotado.
2. **Enunciado autônomo:** a questão faz sentido sozinha, nomeando o contexto, norma, protocolo ou cenário (nunca *"Segundo o slide 14..."* ou *"Conforme visto acima..."*).
3. **Alinhamento ao conteúdo programático:** referencia o `ID` do tópico no edital/syllabus.
4. **Dificuldade calibrada e diversidade cognitiva:** misture recuperação de regra/definição (como referência adaptável, evitando concentrar a bateria em memorização pura — ex.: em torno de 25–30% em treinos maduros, ajustado ao estilo real da prova), compreensão/discriminação conceitual, aplicação técnica e **questões situacionais/estudos de caso** (especialmente relevantes em TI e cargos analíticos).
5. **Distratores plausíveis e homogêneos:** todas as alternativas erradas devem pertencer à mesma categoria semântica da correta, representar **erros conceituais reais** (conceitos irmãos, inversões frequentes, condições de borda trocadas) e manter extensão e estrutura gramatical semelhantes.
6. **Ausência de pistas involuntárias (*cueing*):**
   - A resposta correta não pode ser sistematicamente a mais longa, mais detalhada ou mais cheia de ressalvas.
   - Evite palavras absolutistas óbvias (*"sempre"*, *"nunca"*, *"exclusivamente"*) usadas só em distratores.
   - Evite concordância gramatical que entregue gênero/número da alternativa correta.
   - Evite *"todas as anteriores"* / *"nenhuma das anteriores"* e duplas negativas confusas, salvo se a banca oficial do exame usar explicitamente esse estilo (e mesmo assim sinalize o risco).
7. **Unicidade do gabarito:** apenas uma alternativa é inequivocamente correta sob o referencial declarado.
8. **Justificativas completas:** o gabarito comentado explica (a) por que a alternativa correta resolve o problema com referência à fonte e (b) exatamente qual erro torna **cada distrator** incorreto.
9. **Detecção de ambiguidade e gabarito incorreto:** ao revisar questões fornecidas pelo estudante (inclusive de bancos comerciais ou provas antigas), verifique se há desatualização normativa, enunciado ambíguo, dupla resposta defensável ou gabarito oficial/comercial errado — sinalize objetivamente o defeito e, se for prova recente, aponte os fundamentos técnicos para recurso.

## 3. Protocolo de seis modos de estudo

| Modo | Objetivo | Regra de interação durante a execução |
| --- | --- | --- |
| **1. Estudo guiado** | Construir modelo mental e exemplos resolvidos de tópico do edital | Explicação calibrada + microtarefas + recuperação ativa imediata (integra `adaptive-learning-tutor`). |
| **2. Revisão** | Combater curva de esquecimento e erros antigos | Recuperação livre curta priorizando itens vencidos e caderno de erros. |
| **3. Treinamento por assunto** | Ganhar precisão e velocidade em tópico(s) específico(s) | Baterias curtas (ex.: 5–15 questões, adaptáveis ao tempo e à densidade do tema; blocadas no início e intercaladas após fluência inicial) com feedback formativo ao final de cada item ou bloco. |
| **4. Simulado** | Reproduzir condições reais de tempo, fadiga e tomada de decisão | **Trava avaliativa estrita:** entregar apenas enunciados, limite de tempo e critérios de pontuação; **manter gabarito e justificativas completamente inacessíveis ao estudante (nunca exibir respostas junto das questões)** e zero pistas ou validações parciais até a entrega final das respostas, salvo pedido explícito para interromper/abandonar o simulado. |
| **5. Avaliação independente** | Medir prontidão real sem assistência da IA | Questões inéditas ou oficiais não vistas recentemente, sem consulta, sem ajuda e **sem gabarito/justificativas visíveis antes da entrega**, gerando veredito objetivo por disciplina (*Não pronto / Limítrofe / Pronto*) com critérios explícitos. |
| **6. Análise de erros** | Transformar erros em ganho duradouro de pontuação | Autópsia estruturada pós-correção + atualização do caderno de erros + geração de micro-retestes espaçados. |

## 4. Caderno de erros e autópsia pós-prova

Não basta anotar *"errei a questão 14"*. Para cada erro relevante (ou acerto obtido por chute), registre:

1. **Identificação:** data, `ID` do tópico no edital, proveniência da questão e nível de confiança antes do gabarito (*alta / média / baixa*).
2. **Causa raiz (escolha a principal):**
   - `LACUNA_TEORICA` — desconhecia o conceito, regra ou exceção;
   - `ESQUECIMENTO` — já sabia, mas não conseguiu recuperar sob pressão;
   - `ERRO_CONCEITUAL` — aplicou modelo mental errado com confiança;
   - `LEITURA_PEGADINHA` — ignorou negação, escopo, unidade ou restrição do enunciado;
   - `GESTAO_TEMPO` — correu no final ou gastou tempo excessivo travado em outro item;
   - `CHUTE_INCERTEZA` — ficou entre duas alternativas sem critério decisivo.
3. **Regra corretiva concisa:** 1–3 linhas explicando o critério exato que diferencia a resposta correta da armadilha escolhida, com citação à fonte.
4. **Reteste agendado:** data-alvo adaptável para resolver uma **questão diferente** sobre o mesmo ponto fraco (como hipótese inicial de saída, ex.: 2 acertos independentes em datas separadas, ajustável conforme o risco e peso do tópico).
