---
name: graphic-design-production
description: "Cartaz, flyer, banner, capa, mockup, infográfico e outras peças gráficas estáticas. Abra antes de desenhar: traz gerador de fotografia e ilustração, matéria gráfica e conferência do arquivo. Não para carrossel, Story ou post nem identidade de marca."
---

# graphic-design-production

Uma peça estática vence quando se entende na hora **o que é e o que eu ganho**, e depois se gosta dela. Clareza primeiro; a graça vem da imagem, tirada de um fato só deste assunto.

1. **Ache a cena.** Nos fatos, procure o detalhe que só este assunto tem (um objeto, um hábito, um número com forma). Pense numa situação visível que o faça entender sem o texto, e numa frase que diga a oferta com as palavras de quem precisa dela. Se a cena serviria a outro cliente, procure de novo. **Teste de um segundo:** quem lê só a maior frase e olha a imagem sabe dizer o que se oferece e o que fazer? Trocadilho ou frase que precisa do parágrafo para fazer sentido perde para a direta: ela desce para segunda linha. Se a cena é bonita e o assunto some, ponha nela o sinal que só o assunto tem.
2. **Dê corpo a ela.** Escolha o meio que a cena pede. `python ../commercial-image-production/scripts/imagine.py shot --out img/x.png --shape portrait --prompt "..."` gera foto ou ilustração (1 a 2 min: peça em segundo plano e adiante o layout). `open_images.py`, na mesma pasta, busca acervo livre com licença. Diga no pedido onde cada coisa está, para onde aponta, de onde vem a luz e onde fica o vazio do texto. Também servem `scripts/ink.js` (desenho com textura) e tipografia pura, quando a palavra é a imagem.
3. **Componha** em HTML/CSS com fontes ao lado do arquivo: uma imagem, um título que se lê de longe, e o que, quando e onde legíveis no celular.
4. **Olhe.** Abra o PNG final uma vez em 100% e uma vez a 360 px de largura. Quem fez a peça já não vê o erro dela. Se houver imagem gerada ou cena desenhada, e você puder abrir um subagente, peça uma leitura às cegas, uma vez só, com este texto e o caminho do arquivo: "Abra só esta imagem, sem ler mais nada. Escreva o que acontece nela: cada objeto importante, onde está, para onde aponta, no que toca, se funcionaria de verdade; depois, o que a peça quer que se entenda e se faça. Só então leia o pedido e os fatos em [caminho] e compare. Dê no máximo três correções, a mais grave primeiro: o defeito que se vê, onde, a menor mudança que o cura. Se nada for grave, diga isso." Defeito grave se conserta na peça (gere só aquela imagem de novo, mude só aquele trecho); não se justifica nem se manda a outro parecer. Pare aí.

## Entrega

Marca aprovada, produto real e direitos de uso não mudam. Só entra o que está na fonte: preço, data, condição e nome, literais. Nada inventado. Se falta um dado ou duas fontes se contradizem, produza o resto com esse valor marcado como pendente e pergunte uma vez. Cena gerada que pareça registro real é identificada. Entregue o PNG, o editável com fontes e a ideia em uma frase. Para impressão, veja [produção](references/production.md); para repertório, [ofício](references/creative-craft.md) ou [ilustração e tipografia](references/illustration-and-type.md), só se precisar. Se pedirem várias opções, `scripts/desvio.py rotas` sorteia pontos de partida.
