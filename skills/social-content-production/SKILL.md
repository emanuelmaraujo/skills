---
name: social-content-production
description: "Carrossel, Reels, Story, post, thumbnail e legenda para redes sociais. Abra antes de criar: traz gerador de imagem, formatos, zonas seguras e exportação das telas. Não para calendário, estratégia nem impresso."
---

# social-content-production

Carrossel é uma história em que cada tela muda o que o leitor sabe **e** o que ele vê.

1. **A explicação.** Liste as dúvidas de quem nunca ouviu falar disto (o que é, como funciona, o que pode e não pode, o que eu ganho, como entro) e responda cada uma numa tela, na ordem em que surgem, com passos numerados quando houver passos. Beleza que atrasa a resposta sai. Escreva a lista das telas só com as frases; corte a que não muda nada.
2. **O condutor.** Escolha um objeto tirado do assunto que muda de estado de uma tela para a outra e continua até a última. A capa diz o assunto e derruba a maior objeção; tem uma coisa só, grande (um número, uma frase ou uma cena), e abre uma pergunta concreta: dois números disputando já são duas capas; a resposta vem explicada no miolo; o fecho traz uma coisa que valha guardar e um convite.
3. **Dê corpo.** `python ../commercial-image-production/scripts/imagine.py shot --out img/x.png --shape portrait --prompt "..."` gera foto ou ilustração (1 a 2 min: peça em segundo plano e adiante o layout; se a segunda tentativa não servir, troque de meio). `open_images.py`, na mesma pasta, busca acervo livre com licença. Numa série, use a primeira imagem aprovada como `--ref` das outras. Desenho, dado encenado e tipografia também valem. Varie escala e enquadramento entre telas; caixa com título e lista é slide, não carrossel. `python ../graphic-design-production/scripts/arte.py nova entrega/editavel --telas 6` dá um `arte.html` em branco com 16 fontes livres já ligadas e diz como é cada uma; não é preciso procurar fonte nem escrever exportador. Escreva todas as telas de uma vez.
4. **Olhe.** `python ../graphic-design-production/scripts/arte.py ver entrega/editavel/arte.html --saida entrega` exporta as telas, junta todas em `folha.png` no tamanho do celular e aponta texto cortado, cruzado ou miúdo. Abra a folha e as telas em dúvida, anote tudo o que quer mudar e mude numa edição só. Quem fez a peça já não vê o erro dela. Se houver imagem gerada ou cena desenhada, e você puder abrir um subagente, peça uma leitura às cegas, uma vez só, com este texto e o caminho do arquivo: "Abra só esta imagem, sem ler mais nada. Escreva o que acontece nela: cada objeto importante, onde está, para onde aponta, no que toca, se funcionaria de verdade; depois, o que a peça quer que se entenda e se faça. Só então leia o pedido e os fatos em [caminho] e compare. Dê no máximo três correções, a mais grave primeiro: o defeito que se vê, onde, a menor mudança que o cura. Se nada for grave, diga isso." Defeito grave se conserta na peça (gere só aquela imagem de novo, mude só aquele trecho); não se justifica nem se manda a outro parecer. Pare aí.

## Entrega

Marca aprovada, produto real e direitos de uso não mudam. Só entra o que está na fonte: preço, data, condição e nome, literais. Nada inventado. Se falta um dado ou duas fontes se contradizem, produza o resto com esse valor marcado como pendente e pergunte uma vez. Cena gerada que pareça registro real é identificada. Entregue as telas numeradas, o editável, a legenda e o texto alternativo. Pedido só de texto recebe só texto, com o que cada tela mostra. Publicar exige autorização.

Só se precisar: [carrossel](references/carousel.md), [Reels](references/reels.md), [achar a história](references/editorial.md), [participação](references/engagement.md), [direção de arte](references/social-art-direction.md), [histórico da marca](references/brand-memory.md) (`scripts/creative_memory.py`).
