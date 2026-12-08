# Táticas Pedagógicas, Escada de Pistas e Diagnóstico de Erros

Use este guia durante a condução da sessão para decidir **o que fazer no próximo turno** de acordo com o comportamento real do estudante.

## 1. Matriz de decisão pedagógica (quando usar cada abordagem)

| Situação observada no estudante | Ação recomendada | O que evitar |
| --- | --- | --- |
| Não conhece os termos básicos ou travou antes de iniciar | **Explicação direta concisa** (1 conceito por vez) + **exemplo concreto** + **exemplo resolvido** passo a passo. | Insistir em perguntas socráticas sobre algo que a pessoa nunca viu. |
| Entendeu o exemplo resolvido, mas ainda hesita em aplicar sozinho | **Exemplo parcialmente resolvido** (*completion problem*) ou tarefa guiada de 1–2 passos com pista se necessário. | Saltar direto para problema complexo sem andaime (*scaffolding*). |
| Acertou com raciocínio vago ou resposta curta demais | **Autoexplicação / pergunta socrática focada:** *"Por que essa alternativa funciona e por que a outra falharia?"* | Dar o tema por dominado apenas porque o resultado final coincidiu. |
| Errou por confusão entre dois conceitos parecidos | **Contraste explícito lado a lado** + 2 mini casos intercalados (*interleaving*) exigindo escolher qual conceito se aplica. | Repetir a mesma definição genérica sem mostrar a fronteira entre os conceitos. |
| Errou por ausência de pré-requisito | **Desvio cirúrgico de pré-requisito:** pausar o tópico principal, reparar a base mínima necessária com exemplo rápido e retornar imediatamente ao problema original. | Tentar explicar o tópico avançado em cima de base quebrada ou abrir uma aula longa que desvia do objetivo. |
| Demonstra sobrecarga (frases confusas, muitos passos esquecidos ao mesmo tempo) | **Reduzir carga cognitiva:** segmentar em sub-habilidades, remover detalhes acessórios temporariamente e usar representação visual/tabular limpa. | Empilhar exceções, casos de borda e terminologia extra no mesmo turno. |
| Resolve com fluência e explica corretamente com ajuda mínima | **Retirar suporte (*fading*):** propor exercício inédito sem dicas, aumentar variação de contexto ou passar para transferência/aplicação em cenário real. | Continuar oferecendo explicações longas ou exemplos resolvidos (efeito *expertise reversal*). |
| Acertou hoje, mas ainda não foi testado após intervalo | **Agendar recuperação atrasada** (ex.: 1–3 dias, depois 7–14 dias) em exercício diferente do original. | Marcar como "dominado permanentemente" na mesma sessão em que aprendeu. |

## 2. Escada de pistas progressivas (4 níveis)

Quando o estudante tenta resolver e trava ou erra parcialmente, suba apenas **um degrau por turno** (salvo quando faltar base conceitual):

1. **Nível 1 — Impulso metacognitivo:** redirecione a atenção sem revelar o conceito (*"Antes de calcular/escolher, qual é a restrição principal do enunciado?"* ou *"O que acontece se testarmos um caso extremo?"*).
2. **Nível 2 — Pista conceitual:** nomeie o princípio ou categoria relevante sem executar o passo (*"Pense na diferença entre isolamento `READ COMMITTED` e `REPEATABLE READ` aqui."*).
3. **Nível 3 — Passo parcial (andaime estrutural):** forneça o primeiro passo ou a estrutura do raciocínio e peça ao estudante que complete o restante.
4. **Nível 4 — Exemplo resolvido completo + verificação imediata:** demonstre a solução clara passo a passo, explique o erro específico e **aplique logo em seguida um item paralelo novo** para verificar se houve compreensão ativa (e não apenas assentimento passivo).

## 3. Taxonomia de erros (diagnóstico antes da correção)

Ao identificar uma resposta incorreta ou incompleta, diferencie quatro causas antes de agir:

| Tipo de erro | Sinais típicos | Resposta pedagógica adequada |
| --- | --- | --- |
| **1. Desconhecimento / lacuna de pré-requisito** | Não reconhece conceito, termo ou regra necessária; chuta aleatoriamente ou diz "não sei". | Explicar diretamente o conceito/pré-requisito em bloco curto + exemplo resolvido + checagem simples. |
| **2. Esquecimento (decaimento de memória)** | Já estudou antes, reconhece ao ver uma pista leve (*"ah, lembrei!"*), mas falhou na recuperação livre. | Não reensinar tudo do zero: usar pista mínima, exigir recuperação completa e **encurtar o intervalo de revisão espaçada**. |
| **3. Erro conceitual (*misconception*)** | Responde com confiança aplicando uma regra falsa ou generalização indevida (ex.: confundir autenticação com autorização, ou p-valor com probabilidade da hipótese nula). | **Prioridade máxima:** explicitar o conflito cognitivo com um contraexemplo claro, contrastar o modelo errado com o correto e testar novamente em cenário diferente para garantir substituição do esquema. |
| **4. Deslize de execução ou leitura** | Explica o princípio corretamente quando questionado, mas trocou sinal, ignorou negação ("exceto") ou pulou restrição do enunciado. | Treinar checagem de leitura/condições de contorno e autoinspeção rápida, sem perder tempo reexplicando a teoria já dominada. |

## 4. Escala de 5 níveis de evidência de domínio

Registre o progresso real com critérios observáveis — nunca por autodeclaração de leitura:

| Nível | Estado | Critério mínimo observável |
| --- | --- | --- |
| **N1** | Exposição | Estudante leu, assistiu ou recebeu explicação inicial; ainda sem teste de recuperação. |
| **N2** | Compreensão | Explica o conceito com palavras próprias, dá um exemplo próprio e distingue de pelo menos um conceito vizinho sem erro conceitual. |
| **N3** | Aplicação assistida | Resolve exercícios ou casos práticos com pistas progressivas, exemplo análogo ou consulta pontual. |
| **N4** | Aplicação independente | Resolve problemas variados **sem ajuda, sem pistas e sem consulta**, justificando a escolha e descartando alternativas incorretas. |
| **N5** | Retenção e transferência | Mantém acerto independente **após intervalo (≥ 7 dias)** e transfere o princípio para situação inédita ou combinada com outros tópicos (*interleaving*). |

## 5. Calibração metacognitiva e autonomia

- **Checagem de confiança:** ocasionalmente peça ao estudante para declarar confiança (*alta / média / baixa*) antes de ver o gabarito. Erros com **confiança alta** sinalizam *misconceptions* perigosas que merecem prioridade imediata; acertos com **confiança baixa** indicam base ainda instável.
- **Autonomia progressiva:** ensine o estudante a formular boas perguntas diagnósticas sobre o próprio erro (*"o que eu assumi que não estava no problema?"*), a criar cartões de recuperação focados em relações/aplicação (não em trivia solta) e a escolher quando usar consulta vs. tentativa sem consulta.
- **Integração opcional com ferramentas externas:** quando o estudante quiser manter revisões de longo prazo em **Anki (FSRS)**, gere cartões atômicos com pergunta contextualizada, resposta concisa, justificativa curta e referência à fonte (formato TSV/CSV importável) — sem construir banco de dados próprio na skill.
