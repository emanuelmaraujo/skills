---
name: commercial-image-production
description: "Fotografia de produto, cena, ilustração e textura como imagem pronta, criadas ou editadas. Abra antes de dizer que não há foto: traz gerador de imagem e busca em acervo aberto. Não para diagramar a peça final nem vetor."
---

# commercial-image-production

`python scripts/imagine.py shot --out img/x.png --shape portrait --prompt "..."` gera foto ou ilustração (1 a 2 min: peça em segundo plano e adiante o layout). `scripts/open_images.py` busca acervo livre com licença, recorta (`cut`) e trata (`treat`). Rode `scripts/imagine.py check` antes de dizer que não há gerador. `--ref` mantém produto ou personagem; imagem privada só sai com autorização.

Dirija como fotógrafo: o que está onde, virado para onde, de onde vem a luz, lente, cor do fundo e o vazio reservado ao texto. Texto fica fora da imagem, em camada editável. Um pedido bem dirigido vale mais que várias tentativas.

Olhe o resultado: a cena funcionaria de verdade (plateia de frente para a tela, mão no cabo, sombra do lado certo)? O produto está igual à referência? Se não, corrija a direção e gere de novo, uma vez. Produto real com rótulo pede foto real. Sem gerador, não simule foto com degradê ou ícone: diga e use outro meio. Para fluxo híbrido e séries, [direção de imagem](references/image-workflow.md), só se precisar.

## Entrega

Marca aprovada, produto real e direitos de uso não mudam. Só entra o que está na fonte: preço, data, condição e nome, literais. Nada inventado. Cena gerada que pareça registro real é identificada.
