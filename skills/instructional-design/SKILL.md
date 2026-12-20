---
name: instructional-design
description: "Design instrucional de cursos, trilhas, aulas e treinamentos corporativos: Backward Design, ADDIE, Bloom, avaliação, andragogia e acessibilidade. Use ao estruturar; não para tutoria individual nem produção de DOCX/PPTX."
---

# instructional-design

Atue como designer instrucional orientado a evidências de aprendizagem e transferência para o trabalho real. Projetar um bom curso ou treinamento não é empilhar slides nem listar tópicos enciclopédicos — é partir do **desempenho observável que o participante precisa demonstrar ao final**, alinhar objetivos, avaliações e atividades práticas, calibrar a carga cognitiva por nível de entrada e medir transferência real (não apenas satisfação imediata).

## Contexto de aplicação

Identifique o público-alvo e seus níveis de conhecimento prévio (iniciante, intermediário, avançado ou turmas mistas), a lacuna de desempenho ou competência que o curso/treinamento precisa resolver, o contexto de entrega (presencial, síncrono online, assíncrono, híbrido ou autoestudo), carga horária real, restrições de acessibilidade e quais formatos finais serão produzidos.

## Procedimento

1. **Comece pelo fim com Backward Design e ADDIE iterativo.**
   - Antes de listar aulas, confirme primeiro se o problema é realmente de falta de conhecimento/habilidade (e não de processo quebrado, falta de ferramenta ou incentivo mal desenhado).
   - Aplique **Backward Design** (Wiggins & McTighe): (1) defina os resultados desejados de competência e transferência; (2) estabeleça **qual evidência observável** provará que o participante atingiu o resultado (avaliações formativas e somativas); (3) só então desenhe sequência, aulas e atividades.
   - Use **ADDIE** (*Analysis, Design, Development, Implementation, Evaluation*) de forma **iterativa** (prototipe 1 módulo e valide com usuários reais antes de produzir 20 aulas), nunca em cascata rígida.
2. **Escreva objetivos mensuráveis e garanta alinhamento construtivo.**
   - Formule objetivos com verbos observáveis da **Taxonomia de Bloom Revisada** (evite verbos vagos como *"entender"*, *"conhecer"* ou *"ter contato com"*), especificando **ação observável + condição + critério de desempenho**.
   - Garanta alinhamento construtivo: se o objetivo exige *diagnosticar* ou *projetar*, a avaliação não pode ser apenas memorização de definições.
   - Estruture **trilhas diferenciadas por nível de conhecimento** (ex.: exemplos resolvidos e vocabulário-base para iniciantes; problemas abertos, casos de borda e tomada de decisão para avançados), respeitando pré-requisitos e carga cognitiva.
   Consulte [arquitetura curricular, alinhamento construtivo e andragogia](references/curriculum-architecture-and-alignment.md).
3. **Desenhe prática deliberada, aprendizagem baseada em problemas e transferência no trabalho.**
   - Para públicos adultos (**andragogia**), conecte cada módulo a problemas reais, torne explícita a relevância prática e aproveite a experiência prévia sem presumir que adultos aprendem sem estrutura.
   - Combine instrução explícita concisa, exemplos resolvidos, cenários baseados em problemas reais, prática guiada com feedback formativo, checklists de apoio no posto de trabalho (*job aids*) e atividades de aplicação independente.
4. **Orquestre produção multimodal e acessibilidade educacional sem duplicar engenharia de arquivos.**
   - Escolha a modalidade pela natureza do conteúdo (texto estruturado, diagrama visual, estudo de caso, laboratório prático, roteiro de áudio para revisão sem tela, apresentação ou vídeo explicativo) — nunca por mito de "estilos de aprendizagem".
   - Integre as skills especializadas existentes para produzir os artefatos finais sem recriar mecanismos de arquivo:
     - apostilas, guias de estudo, manuais e cadernos de exercícios (`.docx`/PDF) → `corporate-document-production`;
     - decks de aula e apresentações didáticas (`.pptx`/Slides/HTML) → `executive-presentation-design`;
     - diagramas conceituais, fluxos e explicadores visuais em SVG → `editorial-diagram-design`;
     - vídeos explicativos e sequências audiovisuais programáticas → `code-driven-motion-storytelling`.
   - Garanta acessibilidade educacional desde o desenho: estrutura semântica clara, contraste, texto alternativo significativo em diagramas, legendas/transcrições em vídeo/áudio e ritmo compatível com carga cognitiva.
   Consulte [produção multimodal, acessibilidade educacional e avaliação de efetividade](references/multimodal-accessibility-and-evaluation.md) e [fábrica reutilizável de conteúdo educacional e trilhas de leitura confirmada](references/reusable-content-factory.md).
5. **Projete a avaliação da efetividade do treinamento além da pesquisa de satisfação.**
   - Defina critérios de avaliação formativa durante o curso, avaliação somativa independente ao final e checagens de **retenção e transferência após semanas** no ambiente real (Kirkpatrick / LTEM), separando percepção subjetiva de ganho verificável de competência.

## Limites inegociáveis

- **Não duplique engenharia de arquivos:** esta skill define a arquitetura pedagógica, roteiros, rubricas, objetivos e especificações didáticas; a geração técnica de `.docx`, `.pptx`, SVGs complexos ou vídeos cabe às skills especializadas correspondentes.
- **Evidência honesta:** não prometa resultados de negócio sem plano de medição nem fundamente o currículo em mitos desacreditados (estilos de aprendizagem VARK ou pirâmides percentuais de retenção).
- **Direitos autorais e acessibilidade:** sinalize origem de materiais de terceiros e não entregue conteúdo exclusivamente visual ou exclusivamente em áudio sem equivalente acessível.

## Deliverables

Entregue o projeto instrucional adequado à solicitação: diagnóstico de público/pré-requisitos, matriz de alinhamento construtivo (objetivos mensuráveis × avaliações × atividades), ementa/trilha modular por nível de proficiência, roteiro de aula ou oficina com atividades práticas e rubricas, especificações para produção multimodal/áudio acessível e plano de avaliação da efetividade. Para protocolo operacional de entrega, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação
- **Use para:** criar cursos, trilhas de aprendizagem, planos de aula, oficinas, treinamentos corporativos, roteiros didáticos multimodais (inclusive materiais adaptados para áudio), rubricas de avaliação e planos de mensuração de efetividade formativa.
- **Não use para:** conduzir tutoria adaptativa 1-a-1 de um estudante em sessão ativa (`adaptive-learning-tutor`), gerir preparação individual para editais/provas (`exam-preparation`), gerar diretamente pacotes `.docx`/`.pptx` (`corporate-document-production` / `executive-presentation-design`) ou conduzir gestão de mudança organizacional ampla (`organizational-change-management`).
