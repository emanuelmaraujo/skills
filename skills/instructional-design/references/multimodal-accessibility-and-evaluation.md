# Produção Multimodal, Acessibilidade Educacional e Avaliação de Efetividade

Use esta referência para escolher formatos didáticos com critério cognitivo, integrar as skills de produção existentes sem duplicação e medir se o curso realmente gerou aprendizagem e transferência.

## 1. Orquestração multimodal (qual formato serve a cada conteúdo)

Escolha o formato pelo **tipo de informação e situação de uso** (princípios de design multimídia de Mayer: coerência, sinalização, contiguidade espacial/temporal e eliminação de redundância) — nunca por "estilos de aprendizagem":

| Necessidade didática | Formato indicado | Skill especializada da biblioteca para produção final |
| --- | --- | --- |
| Apostila, guia de leitura, caderno de exercícios, manual de referência | Documento estruturado `.docx` / `.pdf` / Markdown | `corporate-document-production` |
| Aula expositiva guiada, workshop ao vivo ou deck assíncrono de leitura | Apresentação com títulos de ação, baixa poluição visual e notas do instrutor | `executive-presentation-design` |
| Arquiteturas, ciclos de vida, fluxos de dados, árvores de decisão, comparações espaciais | Diagrama editorial limpo em HTML+SVG (com alternativa textual) | `editorial-diagram-design` |
| Explicador animado de processo dinâmico, algoritmo ou transição temporal | Vídeo programático curto com roteiro, legenda e verificação de quadros | `code-driven-motion-storytelling` (+ `video-delivery-qa`) |
| Exercícios numéricos, simuladores de cenários, rubricas quantitativas | Planilha estruturada com fórmulas auditadas | `spreadsheet-analysis-engineering` |
| **Estudo em áudio** (revisão em deslocamento, caminhada ou pausa de tela; compatível com NotebookLM ou narração) | **Roteiro/texto preparado para audição:** frases diretas, transições verbais explícitas, zero referência a *"como mostra a tabela abaixo"*, recapitulações periódicas e perguntas de pausa ativa para recuperação mental | Produzir o roteiro estruturado em texto limpo na sessão (pronto para leitura ou importação no NotebookLM) |

## 2. Boas práticas para materiais didáticos em áudio

Quando estruturar conteúdo para estudo em áudio (seja roteiro narrado ou texto-base para gerar *Audio Overview* em ferramentas como NotebookLM):
- **Autossuficiência auditiva:** nunca dependa de tabelas densas, código longo ou diagramas não descritos verbalmente; traduza relações visuais em comparações claras e analogias precisas.
- **Blocos curtos (5–12 minutos por tema):** cada episódio cobre 1 ideia central ou 1 contraste claro entre 2–3 conceitos confundíveis.
- **Recuperação ativa no áudio:** insira 2–3 pausas explícitas com perguntas rápidas (*"Antes de eu continuar, tente lembrar qual é a diferença entre X e Y..."*) seguidas de verificação concisa — evitando que o áudio vire ruído de fundo passivo.
- **Papel honesto do áudio:** áudio é excelente para **introdução contextual, consolidação conceitual e revisão espaçada**, mas não substitui prática escrita/aplicada para habilidades que serão cobradas em código, cálculo ou prova objetiva.

## 3. Acessibilidade educacional (UDL e WCAG aplicados à aprendizagem)

Garanta acessibilidade por projeto, não como remendo final:
- **Estrutura navegável:** hierarquia real de títulos (`H1` → `H2` → `H3`), listas semânticas, sumários e tempos estimados por módulo.
- **Equivalentes multimodais:** texto alternativo descritivo (*o que o diagrama prova*, não apenas *"figura 1"*), transcrição para áudio e legendas revisadas para vídeo.
- **Legibilidade e carga visual:** contraste adequado, ausência de cor como único canal de significado (combine cor + rótulo/símbolo), parágrafos curtos e destaque visual reservado para sinalização genuína (evitar "poluição de caixas e ícones").
- **Flexibilidade cognitiva (Desenho Universal para a Aprendizagem — UDL):** múltiplas formas de engajamento, exemplos em contextos variados e checkpoints claros de progresso que respeitem ritmos diferentes sem rebaixar o critério de domínio.

## 4. Avaliação da efetividade de treinamentos (além do "gostei da aula")

Pesquisas de satisfação imediatas (*smile sheets*) correlacionam muito fracamente com aprendizagem real e transferência no trabalho. Estruture a avaliação em camadas (integrando Kirkpatrick e o modelo **LTEM — Learning-Transfer Evaluation Model**, de Will Thalheimer):

| Camada | O que mede | Como coletar com rigor | Limitação honesta |
| --- | --- | --- | --- |
| **1. Participação e percepção** | Presença, conclusão, clareza percebida, barreiras logísticas | Pesquisa curta focada em aplicabilidade e obstáculos (*"o que pode impedir você de aplicar isso amanhã?"*) | **Não prova aprendizagem**; serve apenas para higiene operacional e melhoria de experiência. |
| **2. Aprendizagem imediata** | Compreensão e aplicação assistida/independente ao final do módulo | Teste pré/pós alinhado aos objetivos, rubrica de exercício prático ou resolução de caso sem consulta | Ainda pode cair rapidamente se não houver retenção espaçada. |
| **3. Retenção e tomada de decisão atrasada** | O que permanece após 2–6 semanas | Reavaliação breve com cenários novos após intervalo (sem consulta) | Mede competência mantida, ainda em ambiente simulado. |
| **4. Transferência no trabalho** | Uso efetivo da competência em tarefas reais | Amostra de artefatos reais (código, pareceres, tickets, auditorias), observação por rubrica ou acompanhamento em 30–60 dias | Exige apoio do gestor e ambiente que permita aplicar o aprendizado. |
| **5. Impacto operacional / organizacional** | Mudança em indicadores de negócio ou qualidade | Comparação com linha de base e controle de confundidores (use `business-intelligence-analysis` ou `academic-evidence-research`) | Difícil isolar causalidade de um treinamento sozinho; declare fatores concomitantes. |
