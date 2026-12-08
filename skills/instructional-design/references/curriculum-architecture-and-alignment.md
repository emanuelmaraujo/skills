# Arquitetura Curricular, Alinhamento Construtivo e Andragogia

Use esta referência ao desenhar cursos, trilhas de competência, aulas ou programas de treinamento corporativo e técnico.

## 1. Backward Design + ADDIE Iterativo

### Os 3 estágios do Backward Design (Wiggins & McTighe)
1. **Resultados desejados:** o que o participante precisará **fazer de forma independente** no trabalho ou na avaliação após concluir o programa? Separe:
   - *Essencial (núcleo de transferência):* competências que precisam ser dominadas e retidas;
   - *Importante conhecer:* conceitos de suporte e contexto;
   - *Consulta rápida (não memorizar):* tabelas, parâmetros, listas de comandos que devem virar *job aids* ou guias de consulta.
2. **Evidência aceitável de domínio:** antes de escrever o primeiro slide, especifique:
   - *Avaliações formativas* (baixo risco, durante o módulo): checagens conceituais, mini exercícios, diagnóstico de erros comuns, feedback imediato.
   - *Avaliação somativa* (verificação de domínio): tarefa autêntica, estudo de caso, laboratório avaliado por rubrica ou prova objetiva alinhada aos objetivos.
3. **Experiências de aprendizagem e sequência:** somente após fixar 1 e 2, projete explicações, exemplos resolvidos, discussões, práticas guiadas e revisões espaçadas que levem o participante até a evidência definida.

### ADDIE sem burocracia em cascata
- **Analyze:** diagnóstico de público, pré-requisitos, lacuna real (conhecimento vs. processo/incentivo) e restrições de tempo/ambiente.
- **Design:** mapa de competências, objetivos mensuráveis, estratégia avaliativa e arquitetura modular.
- **Develop (iterativo):** produza um módulo piloto primeiro, valide clareza, tempo real de execução e nível de dificuldade com 2–5 pessoas representativas antes de escalar o restante.
- **Implement:** guia do facilitador (ou guia de autoestudo), ambiente técnico testado e suporte no posto de trabalho.
- **Evaluate:** medição formativa (ajustar o curso) e somativa/tardia (medir transferência).

## 2. Objetivos mensuráveis e Taxonomia de Bloom Revisada

Todo objetivo de aprendizagem deve especificar **Verbo observável + Objeto/Tarefa + Condição + Critério mínimo**:
- *Fraco (inmensurável):* "Compreender normalização de bancos de dados."
- *Forte (mensurável):* "Dado um esquema relacional com redundâncias e anomalias de atualização, decompor as tabelas até a 3FN preservando dependência funcional e explicando cada anomalia eliminada."

| Nível (Bloom Revisada) | Verbos observáveis úteis | Tipo de atividade / avaliação coerente |
| --- | --- | --- |
| **Lembrar** | Identificar, listar, reconhecer, citar | Recuperação ativa curta, classificação rápida (usar apenas para base indispensável). |
| **Entender** | Explicar, comparar, classificar, exemplificar, parafrasear | Autoexplicação, contraste entre pares confundíveis, resumo diagnóstico. |
| **Aplicar** | Executar, calcular, configurar, implementar, resolver | Exemplos parcialmente resolvidos → exercícios independentes em cenários novos. |
| **Analisar** | Diagnosticar, decompor, depurar, diferenciar causa de sintoma | Autópsia de falhas, análise de logs/casos, identificação de vulnerabilidades ou vieses. |
| **Avaliar** | Criticar, justificar escolha, auditar contra critério, priorizar | Revisão por rubrica, trade-off arquitetural com critérios explícitos, parecer fundamentado. |
| **Criar** | Projetar, formular, sintetizar, construir solução completa | Projeto integrador, especificação original, solução de caso complexo sob restrições. |

## 3. Diferenciação por nível de conhecimento prévio

Ao projetar um curso ou material que atenderá públicos distintos (ou uma trilha progressiva do básico ao avançado):

| Nível | Necessidade cognitiva principal | Desenho recomendado |
| --- | --- | --- |
| **Iniciante** | Evitar sobrecarga da memória de trabalho e construir esquemas corretos | Sequência estrita de pré-requisitos, glossário contextual, explicação direta concisa, **exemplos resolvidos completos**, prática guiada com feedback imediato e poucos parâmetros simultâneos. |
| **Intermediário** | Consolidar fluência e discriminar quando aplicar cada regra | Retirada gradual de suporte (*fading*), problemas intercalados (*interleaving*), diagnóstico de erros comuns e casos realistas com variação moderada. |
| **Avançado** | Transferência complexa, trade-offs e autonomia em cenários ambíguos | Remover explicações básicas redundantes (*expertise reversal*), usar estudos de caso abertos, restrições conflitantes, revisão por pares/rubricas e problemas de fronteira. |

## 4. Andragogia, PBL e aprendizagem no ambiente de trabalho

- **Andragogia pragmática (Knowles — usada com critério, sem dogma):** adultos engajam mais quando entendem *por que* o tema importa para um problema real, conectam o conteúdo à experiência prévia e veem aplicação próxima. **Atenção:** adultos iniciantes em um domínio novo continuam precisando de instrução explícita e exemplos resolvidos — autonomia não significa abandono.
- **Aprendizagem Baseada em Problemas (PBL) com andaime:** apresente problemas autênticos do domínio para motivar e contextualizar, mas garanta **andaimes estruturados** (recursos-base, exemplos resolvidos de sub-habilidades, checkpoints de validação e consolidação explícita ao final), pois PBL sem guia prejudica iniciantes.
- **Transferência no ambiente de trabalho (70-20-10 reinterpretado sem mito numérico):** o curso isolado raramente muda rotina sozinho. Incorpore *job aids* (checklists de 1 página), desafios aplicados a problemas reais do participante na semana seguinte ao treinamento e acompanhamento por pares ou liderança (conectando-se a `team-leadership-management`).
