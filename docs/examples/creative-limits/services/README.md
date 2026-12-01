# Oficina Catraca

Peça de feed vertical para uma oficina fictícia. Oferta de demonstração: revisão urbana por R$ 149, com ajuste de freios e marchas, lubrificação e reaperto. Peças à parte. O anúncio convida a agendar na oficina.

![Anúncio Volta a girar](oficina-catraca.png)

A ideia **Volta a girar** liga reparo a movimento. Um pedivela desenhado para a peça interrompe a manchete, cruza as linhas de velocidade e se projeta para fora do quadro. Formas dentadas, anéis concêntricos, gradientes metálicos e uma sombra relativizam a impressão plana. A base escura desacelera a composição onde começa a oferta. O vermelho é usado como campo de movimento e volta como traço junto ao CTA.

Referências estudadas: Bike Expo New York demonstra como fazer uma imagem que condensa a bicicleta e sua relação com a rua. No material de Nuits Sonores, a passagem de textura para tipografia informativa mostra que uma composição pode ter registros visuais de densidades bem diferentes. O anúncio da Catraca toma emprestadas essas decisões de alto nível e usa geometria, textos, paleta e figura próprios. [Bike Expo New York, Pentagram](https://www.pentagram.com/work/bike-expo-new-york) · [Nuits Sonores, DIA](https://dia.tv/project/nuits-sonores/)

## Fonte e exportação

[Gerador Node](build.mjs) · [SVG editável](oficina-catraca.svg) · [HTML autocontido](render.html) · [PNG 1080 × 1350](oficina-catraca.png)

A execução de `node docs/examples/creative-limits/services/build.mjs` regenera o SVG e o HTML. O PNG foi exportado pelo Chrome em modo headless via Playwright, com viewport 1080 × 1350, depois de `document.fonts.ready`. As requisições HTTP da página foram bloqueadas. A fonte usa Impact, Arial e Consolas do Windows; os arquivos tipográficos não são distribuídos. As formas são criadas localmente e não há imagens, scripts ou fontes remotas.

A inspeção do PNG verificou o preço, a condição, o escopo e a ação em um campo de alto contraste. Após a revisão visual, baixei e achatei o pedivela, ajustei a altura da segunda linha e liberei os traços decisivos da terminação de “GIRAR”. A tinta do metal ganhou um grão próprio, áreas de tom mais discretas e uma sombra de contato menor. A roda ainda cruza a borda inferior da manchete de propósito. A interseção é parte da leitura da composição e fica longe dos dados comerciais. O acabamento metálico tem aparência de ilustração, apropriada para uma oficina fictícia. Se a peça anunciar um componente real, a silhueta e seus detalhes precisariam ser conferidos com o modelo aprovado. A ferramenta foi útil para construir a perspectiva, a textura e a tipografia como camadas controláveis. As skills dão base para a relação entre gesto e layout; a distinção entre engrenagens, os raios, a deformação e a modelagem de luz foram resolvidas durante a criação.
