---
name: executive-presentation-design
description: "Apresentações, slides e decks .pptx (executivo, comercial, pitch, aula, lançamento). Abra antes de começar qualquer deck: traz a ferramenta que mostra os slides sem PowerPoint, gera fotografia e dá pontos de partida. Não para relatório Word/PDF nem peça social."
---

# executive-presentation-design

Atue como diretor editorial de apresentações executivas e engenheiro de decks (`.pptx`, Google Slides e decks HTML). Cada slide carrega **uma única mensagem clara no título de ação**, prova essa mensagem visualmente com o mínimo de ruído e permanece **100% nativo e editável**.

## Contexto de aplicação

Identifique audiência (diretoria, conselho, clientes, parceiros, equipe ou turma de treinamento), decisão ou efeito desejado, modo de uso (**apresentação falada ao vivo** vs. **deck de leitura assíncrona / pre-read** — a densidade muda radicalmente!), identidade visual ou template corporativo existente, fontes de dados e formato de entrega (`.pptx`, Google Slides ou HTML).

## Procedimento

1. **Construa o roteiro (storyboard) antes de abrir o layout.** Defina o enquadramento narrativo mais adequado à situação (Pirâmide / Resumo Executivo primeiro, SCQA, Problema → Evidência → Recomendação → Plano, ou Didático para treinamentos). Escreva a sequência apenas com os **títulos de ação** de cada slide (frases completas que afirmam a conclusão do slide, ex.: *"Migrar telefonia reduz TCO em 28% em 36 meses e elimina 2 pontos de falha"*, em vez de rótulos vazios como *"Telefonia"*). Se a sequência de títulos não contar a história completa sozinha, corrija o roteiro antes de desenhar.
2. **Aplique hierarquia visual, ritmo e clareza de dados.**
   - **Uma ideia central por slide** e variação intencional de composições (evite 12 slides seguidos de "título + 5 bullets").
   - **Mostre antes de explicar:** procure a forma que o assunto já tem (o cano que perde 31% da largura, a planta com os pontos de perda) antes de abrir um cartão. Dirija de 3 a 5 imagens do mesmo mundo (`commercial-image-production`), com o vazio do texto já previsto, e desenhe o argumento sobre elas; ícones não fazem esse trabalho.
   - **Teste do olhar:** em 3 segundos, quem nunca viu o slide diz do que ele trata. Na apresentação falada, o slide não repete a fala.
   - **Dados que provam o título:** destaque a série ou barra decisiva com cor de acento, suavize séries secundárias, use rótulos diretos (em vez de legendas distantes), remova grades pesadas/efeitos 3D e registre **fonte e período** no rodapé de todo dado ou gráfico.
   - **Identidade e sobriedade:** herde paleta e tipografia da marca/template do cliente quando fornecidos; caso contrário, tire paleta, letra e motivo do próprio assunto, com contraste real de escala: um deck não deve servir a outro tema.
   Consulte [narrativa de slides, design editorial e engenharia PPTX](references/slide-narrative-and-visual-craft.md).
3. **Produza arquivos `.pptx` estruturados, nativos e editáveis.**
   - **Componha em HTML/SVG e entregue nativo:** `python scripts/deck.py new PASTA --like NOME --max N` abre uma estrutura para transformar, não um visual para copiar (sem `--like`, lista seis). O `build` reprova se o deck passa do pedido (máximo de slides, idioma, notas) ou ainda tem a cara do ponto de partida. Sai `.pptx` com tema, layouts, texto, formas, tabelas e gráficos editáveis, fontes OFL embutidas, notas e Morph. Nunca transforme um slide de texto ou tabela em imagem.
   - Ao trabalhar a partir de um template `.pptx`/`.potx` existente, inspecione-o sem corromper layouts, preserve estilos de runs e exclua completamente grupos sobressalentes de slides modelo (nunca deixe caixas "Clique para adicionar texto" ou placeholders vazios).
   - Coloque detalhes de fala nas **Notas do apresentador**, mantendo o slide limpo.
4. **Execute QA de conteúdo, pacote e inspeção visual real.** Antes da entrega, verifique ortografia/consistência numérica com a fonte, valide a integridade do arquivo `.pptx` e inspecione cada slide. `deck.py build` já termina com `scripts/pptx_preview.py`, que redesenha qualquer `.pptx` no navegador e acusa texto que não cabe, colisões, contraste medido sobre a foto, imagem esticada e corpo pequeno. **Abra todas as páginas**, não só a folha de contato. A prévia é aproximada: declare a conferência no PowerPoint como **BLOCKED** e peça-a a quem tem o programa.

## Limites inegociáveis

- **Integridade de fontes e licenças:** cada número ou afirmação factual precisa de origem rastreável; nunca copie fontes, ícones ou imagens proprietárias sem licença ou autorização.
- **Acessibilidade e legibilidade:** garanta ordem lógica de leitura, contraste adequado, texto alternativo em imagens relevantes e tamanho mínimo legível (nunca encolha texto para 7 pt para "caber tudo no slide" — corte ou divida o slide).

## Deliverables

Entregue o roteiro de títulos de ação, o deck final (`.pptx`, HTML ou especificação para Google Slides) com notas do apresentador e fontes registradas, e o relatório de QA (conteúdo, estrutura e inspeção visual, ou BLOCKED com motivo). Para protocolo operacional de entrega, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação
- **Use para:** criar, reestruturar ou auditar apresentações executivas, comerciais, de diretoria, defesa de investimentos e treinamentos (`.pptx`, Google Slides, decks HTML).
- **Não use para:** redigir relatórios/pareceres em Word/PDF (`corporate-document-production`), criar cartazes/banners/carrosséis sociais (`graphic-design-production` / `social-content-production`) ou escrever e-mails/memorandos puros (`executive-communication`).
