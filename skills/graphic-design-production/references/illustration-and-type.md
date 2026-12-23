# Ilustração e tipografia como matéria

## Escolha a linguagem pelo assunto

| Linguagem | Diz | Cuidado |
| --- | --- | --- |
| Fotografia ou 3D fotográfico | isto existe, dá para tocar | luz e sombra coerentes com o lugar |
| Forma chapada com granulado | calor, ofício, editorial | parecer banco de ilustração |
| Gravura, retícula, risografia | impresso, urgente, popular | textura por cima de desenho fraco |
| Só tipografia | convicção | precisa de uma frase que aguente |
| Colagem (`open_images.py cut` + cor chapada por baixo do traço) | choque de contextos | direitos de cada pedaço |
| Diagrama, régua, mapa | prova, precisão | dado inventado |
| Traço à mão | intimidade, humor | fonte "manuscrita" no lugar do traço |

O mesmo estúdio faz um cartaz quase vazio e outro lotado. Vazio serve quando uma coisa só importa; lotado, quando a abundância é o assunto. Pergunte qual dos dois o tema pede e vá até o fim: o meio-termo é onde moram os cartões e os degradês.

## Desenhar em código sem parecer código

`scripts/ink.js` dá tinta a um canvas: massas com sombra granulada, traço, registro fora do lugar, retícula, papel; e papel recortado em SVG (`Ink.cut`, `Ink.tube`). Copie-o para junto da peça e use `film.py shots` (skill `code-driven-motion-storytelling`) ou qualquer navegador para exportar.

1. Silhueta primeiro, em preto. Se não se reconhece, não detalhe.
2. Três valores: claro, médio, escuro. Só depois a cor.
3. Luz de um lado só na peça inteira; a sombra é granulado que se dissolve, não degradê liso.
4. Repita uma forma em tamanhos muito diferentes (1 : 3 : 9), em vez de vários elementos médios.
5. Sobreponha: algo passa na frente da letra, algo sai do quadro.
6. Evite simetria e intervalos iguais; varie com semente fixa, para a peça ser reproduzível.

## Tipografia

- Duas vozes no máximo. Contraste por função e tamanho, não por coleção de fontes.
- O título ganha espaço negativo e ajuste óptico próprios: entreletra menor em corpo grande, pares corrigidos à mão, entrelinha de 0,9 a 1,0.
- Alinhe pelo desenho da letra, não pela caixa: a haste do "A" fica visualmente dentro da margem.
- Quebre linhas pelo sentido. Leia cada linha sozinha.
- Quando uma letra vira imagem (a castanha é o C), a palavra precisa ser lida por quem não sabe da ideia: teste em 200 px.
- Confira a licença da fonte e entregue-a junto.

## Embalagem, impresso e série

Impresso: sangria de 3 mm, preto composto só em áreas grandes, imagem a 300 dpi no tamanho final, prova em papel antes da tiragem. CMYK e cor especial são fechados com o perfil da gráfica; sem ele, diga que a cor não foi validada. Embalagem: desenhe sobre a faca real e olhe a caixa montada; textos obrigatórios são responsabilidade de quem aprova o produto.

Série: fixe dois elementos (por exemplo, o fundo e a voz) e varie todos os outros. Carrossel pode ser um desenho só, cortado: algo que atravessa a borda faz o dedo continuar.
