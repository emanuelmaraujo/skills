# Análise de Fontes Oficiais, Planejamento Adaptativo e Workspace Portátil

Use esta referência ao iniciar a preparação para um concurso, certificação ou exame, ao replanejar após imprevistos ou ao estruturar o acompanhamento portátil do estudante.

## 1. Checklist de análise de fontes oficiais

Antes de planejar qualquer hora de estudo, extraia e valide diretamente nos documentos oficiais (edital, retificações, syllabus oficial, guia do candidato, provas anteriores e gabaritos definitivos):

| Dimensão | O que verificar e registrar | Erro comum a evitar |
| --- | --- | --- |
| **Vigência e retificações** | Número/data do edital e de **todas** as retificações publicadas; verificar o que foi alterado ou revogado. | Planejar pelo edital inicial ignorando retificação de conteúdo programático ou datas. |
| **Estrutura e pesos** | Disciplinas, número de questões por bloco, peso de cada prova (objetiva, discursiva, prática, títulos), nota mínima por bloco e nota mínima global. | Estudar por gosto pessoal ignorando matéria eliminatória ou com peso dobrado. |
| **Penalidade e formato** | Múltipla escolha (4 ou 5 alternativas), Certo/Errado (com ou sem fator de correção), estudo de caso/discursiva, tempo total e tempo médio por questão. | Treinar sem estratégia de corte/chute ou sem simular redação/discursiva quando ela elimina ou decide classificação. |
| **Conteúdo programático granular** | Decompor cada linha do conteúdo programático em subtópicos testáveis, mantendo o **ID/item exato do edital** como referência. | Criar lista genérica de temas que não mapeia de volta ao texto oficial. |
| **Provas anteriores e gabaritos definitivos** | Confirmar se há provas reais da mesma banca/cargo/certificação e usar sempre o **gabarito definitivo** (pós-recursos), registrando questões anuladas ou alteradas. | Extrair "padrão da banca" de memória sem inspecionar provas reais, ou estudar por gabarito preliminar. |
| **Fontes confiáveis por disciplina** | Mapear documentação oficial, normas técnicas (RFCs, ISO, NIST, LGPD, legislação seca atualizada), livros-referência e materiais do candidato por tópico. | Usar resumos secundários desatualizados quando a banca cobra texto normativo ou documentação oficial. |

**Regra de rastreabilidade:** todo tópico no plano deve apontar para o item oficial que justifica estudá-lo. Se um conteúdo não constar no edital/syllabus, só entra se for **pré-requisito explícito** de um tópico oficial — e deve estar marcado como `[PRÉ-REQUISITO]`.

## 2. Planejamento adaptativo e proteção contra acúmulo

### Priorização composta
Ordene os tópicos combinando quatro variáveis observáveis:
1. **Relevância oficial:** peso, caráter eliminatório e amplitude no conteúdo programático.
2. **Lacuna diagnosticada:** desempenho real em diagnóstico inicial ou baterias anteriores (não percepção subjetiva).
3. **Dependência de pré-requisitos:** tópicos que destravam vários outros entram primeiro.
4. **Custo-benefício no prazo restante:** quanto mais perto da prova, maior o peso de consolidar tópicos centrais, revisar erros recorrentes e simular — em vez de abrir dezenas de temas periféricos novos.

### Distribuição equilibrada da semana (hipóteses iniciais adaptáveis)
Todos os percentuais abaixo são **hipóteses iniciais adaptáveis** ao prazo, nível prévio e desempenho observado — nunca regras fixas universais. **O tempo reservado à revisão integra a carga horária de estudos planejada** (nunca é adicionado por fora como hora extra não orçada):
- **Capacidade real:** como ponto de partida adaptável, planeje cerca de **80–85%** das horas declaradas como disponíveis, deixando margem explícita para imprevistos e recuperação.
- **Mix inicial sugerido (soma = 100% da carga planejada, ajustável por fase e desempenho):**
  - *Fase inicial (construção de base):* hipótese ~45% estudo ativo/teoria + exemplos resolvidos, ~35% exercícios direcionados, ~20% revisão espaçada.
  - *Fase intermediária (consolidação):* hipótese ~25% teoria focada em lacunas, ~45% exercícios mistos (*interleaving*) + simulados parciais, ~30% revisão espaçada e caderno de erros.
  - *Fase final (reta de prova):* hipótese ~10% ajustes pontuais de lacunas, ~50% simulados completos/provas anteriores cronometradas + autópsia de erros, ~40% revisão ativa de alta frequência.

### Replanejamento após dias perdidos (sem bola de neve)
Quando o estudante perder 1 a 7+ dias por trabalho, saúde ou imprevistos:
1. **Pare de empilhar atrasos:** não transfira mecanicamente 5 dias perdidos para o sábado seguinte.
2. **Estabilize revisões críticas:** limite a fila diária de revisão a um teto sustentável dentro da carga planejada (ex.: hipótese inicial de 20–30% do bloco do dia, ajustável conforme o acúmulo), priorizando itens com erro recorrente e maior peso no edital.
3. **Reclassifique o restante do backlog:** empurre a trilha para frente quando houver folga no calendário, ou aplique triagem **Essencial / Desejável / Cortar** se o prazo for fixo.
4. **Retome com bloco curto de vitória rápida:** comece o retorno com 1 revisão curta + 1 bateria pequena para reconstruir ritmo sem sobrecarga cognitiva.

## 3. Arquitetura de workspace privado portátil (sem banco de dados nem automação oculta)

Para dar continuidade entre sessões sem armazenar dados pessoais no repositório público de skills e sem criar servidores, embeddings, bancos proprietários ou hooks automáticos, recomenda-se uma pasta local privada do estudante (ex.: `estudos/<nome-do-exame>/`):

```text
estudos/<nome-do-exame>/
├── 00-fontes-oficiais/        # edital, retificações, syllabus, provas e gabaritos oficiais
├── 01-matriz-edital.md        # tabela rastreável: ID edital, disciplina, tópico, peso, pré-req, fonte, estágio (N0–N4) + retenção/transferência
├── 02-objetivos-e-plano.md    # horizonte, horas reais/semana (incluindo revisão), fases, prioridades e replanejamentos datados
├── 03-progresso.md            # estado por tópico (estudado, compreendido, aplicado indep., retenção posterior e transferência separadas)
├── 04-historico-exercicios.csv# data, topico_id, proveniencia, acertos, total, tempo_min, modo, confianca
├── 05-caderno-de-erros.md     # erros recorrentes com causa raiz, contraexemplo, fonte e data de reteste
├── 06-revisoes-pendentes.md   # fila simples ordenada por data-alvo e prioridade (compatível com exportação)
├── 07-simulados/              # cadernos de simulado, folhas de resposta e relatórios de prontidão
└── 08-materiais/              # aulas, resumos ativos, roteiros de áudio (ex.: para NotebookLM) e decks TSV
```

### Regras de operação do workspace
- **Atualização explícita:** o agente só cria ou altera arquivos do workspace mediante pedido ou confirmação clara do estudante.
- **Integração opcional (nunca reimplementar plataformas):**
  - **Anki / FSRS:** exportar cartões de alta retenção em `.tsv` (`Frente \t Verso \t Tags \t Fonte`) para importação direta no Anki com FSRS habilitado.
  - **NotebookLM:** produzir textos-fonte estruturados e limpos (ou roteiros didáticos temáticos) em `08-materiais/` para o usuário carregar no NotebookLM quando desejar estudo em áudio / *Audio Overviews* ou revisão focada nas próprias fontes.
  - **Planilhas / Notion:** manter `04-historico-exercicios.csv` e tabelas Markdown limpas para importação direta sem travamento proprietário.
