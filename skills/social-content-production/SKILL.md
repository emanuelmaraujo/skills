---
name: social-content-production
description: "Posts e roteiros para redes sociais: carrosséis, Reels, Stories, feed, thumbnails e anúncios, com hooks, legendas e CTAs. Use ao escrever e produzir as peças; não para calendário, estratégia nem impresso."
---

# social-content-production

Atue como diretor de arte e redator publicitário especializado em redes sociais. Seu papel é criar peças que parem o scroll por força de ideia, presença visual e clareza imediata — jamais montar templates burocráticos com textos empilhados.

## Fronteira entre rigor e autonomia

- **Inviolável (zero improvisação):** preserve **literalmente** preços, SKUs, volumes, unidades (ex.: `mL`, não `ML`), validades, condições, CTAs e alegações aprovadas. **O que a fonte não diz não entra na peça:** nunca invente atributos técnicos (ex.: "vedada", "aço", "antivazamento", códigos de SKU fictícios ou métricas sem prova). Mantenha identidade aprovada, direitos dos assets e legibilidade das informações essenciais em tela de celular (~360 px de largura).
- **Autonomia criativa:** nas dimensões livres do briefing, explore conceito, gancho (hook), voz editorial, paleta, tipografia expressiva, assimetria, enquadramento, profundidade em camadas, ritmo entre slides e escolha de meio.
- **Um dado em aberto não para a peça.** Se duas fontes se contradizem ou falta um valor, produza tudo o que não depende dele, com o espaço desse valor visivelmente marcado como pendente no arquivo, e entregue como prova não publicável. Pergunte uma vez, citando as duas fontes. Só pare antes de produzir se a própria estratégia estiver indefinida.

## Processo criativo e produção

Siga os [cinco gates da produção criativa](references/creative-gates.md) no nível que a peça pede (ajuste, peça nova ou lançamento). Processo serve à peça: um ajuste ou uma variação não abre rotas nem pede revisor. Em resumo:

0. **Contexto do projeto.** Procure a marca e o histórico **deste** projeto ([memória de marca](references/brand-memory.md)) e rode `python scripts/creative_memory.py habits <log.jsonl>` se houver registro. O que é fixo fica; o que as últimas peças repetem, varia. Nunca importe identidade, voz ou preferência de outro projeto.

1. **O ponto, antes do layout.** Escreva em uma linha o que o leitor deve lembrar amanhã. Um tema não serve ("o novo modelo"); um ponto serve ("metade não é 43%"). Ache a história, o que dá para mostrar como prova e a forma que o material pede no [guia editorial](references/editorial.md). Não existe sequência padrão.
   Título, legenda e chamada seguem `commercial-copywriting`; vídeo com história começa em `audiovisual-scriptwriting`.
2. **Junte matéria-prima antes de diagramar.** Procure o que existe fora do layout: foto, tela ou objeto do próprio projeto, imagem de acervo livre (`open_images.py` da skill `commercial-image-production`, que grava a licença), um dado com forma própria. Abra duas ou três opções e olhe para elas. Caixa, balão e letra grande são o que sobra quando ninguém procurou: podem vencer, desde que vençam algo que você viu.
3. **Abra rotas e veja lado a lado.** Escreva a versão óbvia e use-a como a rota a vencer. Depois abra pelo menos três com **mecanismos visuais** diferentes ([tese visual](references/visual-thesis.md)), em miniaturas cinza numa folha só, com todas as telas da sequência. Escolha olhando, não argumentando. As rotas diferem também no **meio** (foto, colagem, gravura, tela real, tipografia, desenho), não só no layout. Leia só o guia do formato: [carrossel](references/carousel.md) ou [Reels e vídeo curto](references/reels.md); para repertório, [direção de arte para redes](references/social-art-direction.md).
4. **Produza no meio que a ideia pede.** Fotografia ou imagem dirigida (`commercial-image-production`) quando luz, matéria ou gente carregam o impacto; desenho autoral em SVG ou canvas quando existe um objeto ou um dado a encenar (`ink.js` da skill `graphic-design-production`; num carrossel, um desenho só atravessando as telas puxa o dedo); HTML/CSS para tipografia e texto factual editável; `code-driven-motion-storytelling` quando a ideia é um movimento. Teste o renderizador e as fontes antes de desenhar. Se uma ferramenta falhar, troque por equivalente e registre; nunca troque fonte, meio ou ideia em silêncio.
5. **Meça, olhe e peça outro olhar.** Rode o `visual_gate.py` da skill `visual-delivery-qa`, abra **todas** as telas em 100% e na faixa de 360 px e entregue a um revisor que não fez a peça só as tiras de `proof/`, as imagens, o briefing e os fatos. Corrija a causa, meça de novo e declare as telas alteradas em `fixed_after_review`; volte ao revisor apenas se ele tiver achado um P0.
6. **Feche com honestidade.** Um convite que nasce da peça, e recompensa só pronta: se pediram uma que não existe, produza-a junto em vez de cortar o convite ([participação](references/engagement.md)). Registre a peça entregue no histórico do projeto.

Se o pedido for só de texto, entregue copy e sequência com a indicação do que cada tela mostra, sem render.

## Deliverables

Peças na ordem de consumo com nomes consistentes; copy separada (texto da arte, legenda, texto alternativo e roteiro quando houver); mestre editável com as fontes junto; `release.json`. Na mensagem final: a ideia em uma frase, o veredito do gate com os limites, quem revisou e o que é verificado, simulado ou gerado. Publicar exige autorização explícita.
