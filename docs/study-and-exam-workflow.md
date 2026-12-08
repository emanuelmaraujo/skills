# Guia Prático de Estudos, Concursos e Pesquisa Científica

Este guia mostra como combinar as 4 novas skills educacionais (`adaptive-learning-tutor`, `exam-preparation`, `instructional-design`, `academic-evidence-research`), as skills de apoio (`professional-productivity-management`, `corporate-document-production`, `executive-presentation-design`, `editorial-diagram-design`, `spreadsheet-analysis-engineering`) e o agente `research-intelligence` em qualquer trilha de estudo — incluindo um fluxo reutilizável pronto para iniciar sua preparação para o **concurso de TI da Rede Sarah** assim que os documentos oficiais forem colocados no workspace privado.

> **Regra de separação:** nenhum conteúdo específico de edital, nota pessoal, histórico de exercícios ou caderno de erros deve ser salvo neste repositório público de skills. Todo progresso pessoal fica em uma pasta local privada (fora de `D:\Dev\skills`).

## 1. Workspace privado portátil de estudos

Crie uma pasta privada por objetivo (ex.: `D:\Estudos\rede-sarah-ti\` ou `~/estudos/<exame>/`), usando apenas arquivos simples em Markdown e CSV — sem banco de dados, sem servidor, sem embeddings, sem hooks e sem memória automática. O agente **só atualiza arquivos mediante seu pedido ou confirmação explícita**.

```text
<workspace-privado-de-estudos>/
├── 00-fontes-oficiais/           # edital vigente, retificações, provas anteriores e gabaritos definitivos
├── 01-matriz-edital.md           # conteúdo programático rastreável ao item oficial + estágio (N0–N4) e evidências de retenção/transferência
├── 02-objetivos-e-plano.md       # data-alvo, horas reais/semana (já incluindo revisão), prioridades e histórico de replanejamentos
├── 03-progresso.md               # síntese por disciplina (estudado, compreendido, independente, retenção posterior e transferência separadas)
├── 04-historico-exercicios.csv   # registro objetivo de baterias e simulados
├── 05-caderno-de-erros.md        # autópsia de erros recorrentes com causa raiz, fonte e data de reteste
├── 06-revisoes-pendentes.md      # fila simples de revisões ordenadas por data-alvo e prioridade
├── 07-simulados/                 # cadernos de simulado, respostas e relatórios de prontidão
└── 08-materiais/                 # aulas geradas, roteiros para áudio/NotebookLM, decks TSV para Anki/FSRS
```

### Escala de domínio e evidências separadas (evita ilusão de competência)

Trate quaisquer intervalos de revisão ou metas quantitativas como **hipóteses adaptáveis ao tema e ao desempenho observado**, não como regras universais. Registre **Retenção posterior** e **Transferência** como evidências distintas:

| Estágio / Evidência | Estado | Critério verificável (adaptável) |
| --- | --- | --- |
| **N0** | Não iniciado | Ainda não estudado nem diagnosticado. |
| **N1** | Exposição | Leu ou assistiu ao conteúdo; ainda sem recuperação ativa. |
| **N2** | Compreensão | Explica com palavras próprias e diferencia conceitos vizinhos sem erro conceitual. |
| **N3** | Aplicação assistida | Resolve questões/casos com pistas progressivas ou consulta. |
| **N4** | Aplicação independente | Resolve sem ajuda, sem pistas e no tempo adequado. |
| **Retenção posterior** | Estabilidade ao longo do tempo | Mantém recuperação e acerto independente após intervalo adaptável (ex.: dias ou semanas) em conteúdo já estudado. |
| **Transferência** | Generalização para o inédito | Aplica o conceito corretamente em problema inédito, caso situacional novo ou combinação intercalada (*interleaving*). |

### Templates mínimos para copiar no workspace privado

**`01-matriz-edital.md`**
```markdown
| ID | Disciplina | Tópico do edital (referência exata) | Peso / Relevância | Pré-requisitos | Fonte confiável | Estágio (N0–N4) | Retenção | Transferência | Próxima revisão |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TI-01 | [Disciplina do edital] | [Item exato do edital/retificação] | [Conforme edital] | [IDs] | [Doc oficial / livro / norma] | N0 | Pendente | Pendente | — |
```

**`04-historico-exercicios.csv`**
```csv
data,topico_id,modo,proveniencia,questoes,acertos,tempo_min,confianca_media,observacao
```
*(Valores de `proveniencia`: `OFICIAL`, `ADAPTADA`, `INEDITA_IA` ou `MISTA`.)*

**`05-caderno-de-erros.md`**
```markdown
### [AAAA-MM-DD] — [ID do tópico] — [OFICIAL | ADAPTADA | INÉDITA — IA]
- **Confiança antes do gabarito:** Alta / Média / Baixa
- **Causa raiz:** `LACUNA_TEORICA` | `ESQUECIMENTO` | `ERRO_CONCEITUAL` | `LEITURA_PEGADINHA` | `GESTAO_TEMPO` | `CHUTE_INCERTEZA`
- **O que me induziu ao erro:** ...
- **Regra corretiva + fonte verificada:** ...
- **Reteste independente:** [AAAA-MM-DD] (critério inicial adaptável: ex. 2 acertos independentes em datas distintas)
```

## 2. Integrações opcionais (sem recriar plataformas)

- **Anki + FSRS:** peça para exportar os erros recorrentes e regras essenciais de alta retenção em formato TSV (`Frente \t Verso \t Tags \t Fonte`) para importar no Anki com FSRS ativado.
- **NotebookLM (estudo em áudio):** peça com `instructional-design` um **texto/roteiro otimizado para audição** (sem tabelas visuais soltas, com contrastes claros e pausas de recuperação ativa) salvo em `08-materiais/` para subir como fonte no NotebookLM e gerar *Audio Overviews* focados no seu edital.
- **Planilhas / Notion:** use `04-historico-exercicios.csv` diretamente no Excel/Google Sheets/Notion (ou analise tendências e taxa de acerto por disciplina com `spreadsheet-analysis-engineering` / `business-intelligence-analysis`).

## 3. Fluxo prático reutilizável (exemplo de aplicação: concurso de TI da Rede Sarah)

> **Importante:** não foram inventados dados, disciplinas, banca, pesos ou regras do concurso de TI da Rede Sarah. Ao iniciar sua preparação real, baixe o edital oficial, eventuais retificações e provas anteriores oficiais (se houver) para `00-fontes-oficiais/` e execute as fases abaixo na ordem.

### Fase 1 — Análise do edital e matriz rastreável (`exam-preparation`)
1. Coloque edital, retificações e provas anteriores oficiais em `00-fontes-oficiais/`.
2. Peça na sessão:
   > *"Analise os arquivos em `00-fontes-oficiais/` (edital e retificações vigentes). Extraia estrutura da prova, pesos, mínimos, datas e construa `01-matriz-edital.md` mapeando cada tópico ao item exato do edital, sinalizando pré-requisitos e eventuais pontos não informados nos documentos."*
3. Confirme se todas as retificações prevalecem sobre o texto original e autorize a gravação de `01-matriz-edital.md`.

### Fase 2 — Curadoria de fontes confiáveis por matéria (`exam-preparation` + `research-intelligence`)
1. Para cada bloco técnico/normativo do edital, mapeie fontes primárias confiáveis (documentação oficial, RFCs, padrões ISO/NIST/ABNT, legislação seca vigente, livros-referência clássicos).
2. Quando precisar verificar normas atualizadas, versões ou literatura de referência, invoque `research-intelligence` (com `academic-evidence-research` sob demanda) para validar datas, versões e referências sem invenções.

### Fase 3 — Diagnóstico inicial e prioridades (`adaptive-learning-tutor` + `exam-preparation`)
1. Peça um diagnóstico enxuto por bloco do edital (reaproveitando evidências recentes já documentadas quando existirem, ou usando questões conceituais e aplicadas curtas sem consulta onde o nível ainda for desconhecido) para classificar cada tópico entre `N0` e `N4` — evitando perder semanas revisando o que você já domina ou subestimando lacunas silenciosas.
2. Gere `02-objetivos-e-plano.md` cruzando **peso oficial × lacuna diagnosticada × pré-requisitos × suas horas reais disponíveis na semana**. **O tempo reservado à revisão espaçada integra a carga horária planejada** (como hipótese inicial adaptável, ~80–85% das horas livres e ~20–30% desse total alocados a revisão, sempre ajustáveis ao desempenho).

### Fase 4 — Estudo guiado, aulas e materiais complementares (`adaptive-learning-tutor` + `instructional-design`)
- **Estudo ativo de tópico novo:** peça uma sessão guiada com `adaptive-learning-tutor` (explicação direta concisa — sempre preservada quando você pedir — → exemplo resolvido → tentativa guiada → tentativa independente sem consulta).
- **Aulas e materiais sob medida:** use `instructional-design` para estruturar aulas por nível (iniciante/intermediário/avançado) e, quando quiser artefatos polidos, combine com:
  - `corporate-document-production` → apostila ou caderno de exercícios em `.docx`/PDF;
  - `editorial-diagram-design` → diagramas arquiteturais/conceituais limpos em SVG;
  - `executive-presentation-design` → slides de revisão com títulos de ação;
  - **Estudo em áudio:** peça um roteiro limpo em `08-materiais/audio-<topico>.md` pronto para escuta ou importação no NotebookLM.

### Fase 5 — Treinamento por assunto, simulados e autópsia de erros (`exam-preparation`)
- **Treinamento por assunto:** solicite baterias focadas ou intercaladas (*interleaving*) sempre exigindo rótulo explícito `[OFICIAL]`, `[ADAPTADA]` ou `[INÉDITA — gerada por IA]` e justificativa para a correta e para cada distrator.
- **Simulados cronometrados:** solicite explicitamente o **modo simulado** (formato e tempo proporcionais ao edital). O modelo entregará apenas enunciados, tempo e regras — mantendo **gabarito e justificativas inacessíveis** (zero respostas junto das questões e zero pistas) até você enviar seu gabarito final.
- **Análise de erros:** após cada bateria ou simulado, faça a autópsia dos erros e acertos por chute, atualize (com sua autorização) `04-historico-exercicios.csv`, `05-caderno-de-erros.md` e `06-revisoes-pendentes.md`, e exporte cartões críticos para Anki/FSRS se desejar.

### Fase 6 — Rotina semanal, replanejamento após dias perdidos e acompanhamento (`professional-productivity-management` + `exam-preparation`)
- Uma vez por semana (15 min), revise blocos reais da próxima semana, fila de revisões vencidas e evolução de estágios (`N0–N4`) mais evidências separadas de **Retenção posterior** e **Transferência** em `03-progresso.md`.
- Se perder dias por imprevistos, peça explicitamente um **replanejamento sem bola de neve**: priorizar revisões críticas e itens de maior peso/pré-requisito, diluir excesso e retomar com bloco curto verificável.

## 4. Instalação recomendada quando a PR for aprovada e revisada

Após revisar e aprovar as alterações (não execute antes da revisão):
- **Perfil educacional enxuto (9 skills — ~1.100 tokens no catálogo):**
  ```text
  python scripts/skills.py install --profile education
  ```
  *(Lembrete: `install --profile` é aditivo; se já tiver a biblioteca inteira instalada e quiser reduzir ao perfil `education`, rode `uninstall` antes.)*
- **Biblioteca completa (84 skills) + atualização do agente `research-intelligence`:**
  ```text
  python scripts/skills.py install
  python scripts/agents.py install
  python scripts/skills.py doctor
  python scripts/agents.py status
  ```
