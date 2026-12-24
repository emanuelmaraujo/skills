---
name: executive-presentation-design
description: "Apresentações, slides e decks .pptx (executivo, comercial, pitch, aula, lançamento). Abra antes de começar qualquer deck: traz a ferramenta que mostra os slides sem PowerPoint, gera fotografia e dá pontos de partida. Não para relatório Word/PDF nem peça social."
---

# executive-presentation-design

Um deck vence quando os títulos sozinhos contam a história e cada slide **mostra** a sua prova.

1. **Títulos primeiro.** Frases que afirmam a conclusão, na ordem em que convencem. Respeite máximo de slides, idioma e notas pedidos.
2. **Um mundo visual do assunto**, não um template: paleta, letra e um motivo tirados dele. Três a cinco imagens do mesmo lugar, com o vão do texto previsto. `python ../commercial-image-production/scripts/imagine.py shot --out img/x.png --shape landscape --prompt "..."` gera foto ou ilustração (1 a 2 min: peça em segundo plano e adiante o layout). `open_images.py`, na mesma pasta, busca acervo livre com licença. Dado vira gráfico nativo com a série decisiva em destaque e fonte no rodapé.
3. **Construa** com `python scripts/deck.py --help`: compõe em HTML e entrega `.pptx` nativo, editável, com notas. `new PASTA` lista estruturas para desmontar, se ajudarem.
4. **Olhe** todos os slides que o `build` desenha. Corrija no máximo três coisas além do que ele reprovar. Quem fez a peça já não vê o erro dela. Se houver imagem gerada ou cena desenhada, e você puder abrir um subagente, peça uma leitura às cegas, uma vez só, com este texto e o caminho do arquivo: "Abra só estas imagens, sem ler mais nada. Escreva o que acontece em cada uma: cada objeto importante, onde está, para onde aponta, no que toca, se funcionaria de verdade; depois, o que a peça quer que se entenda e se faça. Só então leia o pedido e os fatos em [caminho] e compare. Dê no máximo três correções, a mais grave primeiro: o defeito que se vê, onde, a menor mudança que o cura. Se nada for grave, diga isso." Defeito grave se conserta na peça (gere só aquela imagem de novo, mude só aquele trecho); não se justifica nem se manda a outro parecer. Diga que falta conferir no PowerPoint.

## Entrega

Marca aprovada, produto real e direitos de uso não mudam. Só entra o que está na fonte: preço, data, condição e nome, literais. Nada inventado. Se falta um dado ou duas fontes se contradizem, produza o resto com esse valor marcado como pendente e pergunte uma vez. Cena gerada que pareça registro real é identificada. Texto e tabela nunca viram imagem; nada abaixo de 12 pt. Em template existente, preserve os layouts e apague os espaços de exemplo que sobrarem. Para estrutura da narrativa e detalhes do arquivo, [guia de slides](references/slide-narrative-and-visual-craft.md), só se precisar.
