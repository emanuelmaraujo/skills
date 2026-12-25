# Produção e escolha de ferramenta para peças estáticas

A ferramenta serve à intenção artística, à fidelidade exigida e à necessidade de edição futura — nunca o inverso.

## Escolha do caminho de produção

| Intenção / Necessidade da peça | Caminho preferencial | Quando evitar ou complementar |
| --- | --- | --- |
| Tipografia expressiva + dados comerciais editáveis (preços, validades, variantes, carrosséis, Stories, banners) | **HTML/CSS/SVG + navegador headless (Playwright/Chrome)** com fontes da marca ou famílias OFL carregadas e verificadas (`document.fonts.ready`). Entrega subpixel, kerning, filtros ópticos, `mix-blend-mode` e controle exato de dimensões. | Não substitui fotografia real de SKU; combine com foto aprovada ou ativo visual em camada. |
| Atmosfera fotográfica rica, luz direcional sob medida ou lettering artístico único integrado à cena | **Fotografia de estúdio / edição assistida / geração nativa de imagem** (via `commercial-image-production`), preservando espaço negativo planejado para o texto. | Se preços, datas ou variantes precisarem mudar, mantenha a copy factual em camada editável (HTML/SVG) sobre a imagem limpa. |
| Objeto gráfico original, emblema, infográfico ou silhueta que interage com a tipografia | **SVG autoral ou procedural** (via código, `fontTools`/PyMuPDF, navegador, Inkscape ou Figma) — útil quando contornos, perspectiva e oclusão precisam de ajuste localizado. | Se representar produto físico real vendido, valide proporções com a referência aprovada. |
| Recorte, normalização de lote, redimensionamento, folha de contato, conversão ICC ou prototipagem raster direta | **Pillow, Sharp ou ImageMagick**. | Quando o objetivo exigir tipografia editorial refinada, kerning óptico, filtros CSS/SVG ou camadas editáveis ricas, prefira HTML/CSS/SVG + navegador ou editor gráfico em vez de forçar layout complexo com fontes genéricas de sistema. |
| Impressão profissional, acabamento especial ou colaboração multi-designer | **Figma, InDesign/Affinity/Inkscape** com sangria (3 mm), perfil ICC, 300 DPI efetivos e fontes licenciadas/convertidas conforme gráfica. | Sempre preserve um mestre com texto editável separado do arquivo fechado em curvas. |
| Arte generativa/procedural ou padrões sistemáticos | **Canvas / p5.js / SVG procedural** com seed e parâmetros registrados para explorar variações e reproduzir o resultado escolhido. | — |

## Quando a ferramenta falha

1. `visual_gate.py doctor --font "Família"` (skill `visual-delivery-qa`) tenta de verdade cada Chromium, Chrome e Edge da máquina e devolve o `launch_with` do que funciona. Um navegador padrão quebrado não é motivo para trocar de meio.
2. Fonte ausente: use o arquivo da marca ou da família OFL ao lado do mestre com `@font-face`. Sem arquivo e sem rede, escolha outra família **e diga qual**; não deixe o navegador escolher.
3. Imagem: rode `imagine.py check` (skill `commercial-image-production`) antes de supor que não há gerador. Sem cota ou sem autorização, vá de desenho autoral, gravura recortada (`open_images.py cut`), tipografia ou dado. Não simule foto com degradê.
4. Sem navegador nenhum: SVG com PyMuPDF ou Pillow só para composições que esses meios fazem bem; a medição de fontes e colisões fica **não realizada** e isso vai na entrega.

## Decisões técnicas por formato

- **Cartaz, flyer ou capa:** ponto focal legível à distância, hierarquia clara entre título e condições, prova com o maior título e o menor texto legal. Para impressão, confirme sangria, margem de segurança, conversão CMYK/ICC e densidade efetiva (DPI real na área impressa).
- **Banner, anúncio ou thumbnail:** promessa inteligível no recorte mais apertado, contraste medido sobre o fundo real da imagem, oferta inseparável das condições essenciais. Em formatos muito pequenos (ex.: 300×250, 728×90), renderize texto em HTML/CSS para nitidez máxima em vez de achatar texto em geração raster.
- **Infográfico ou editorial:** escolha a forma pela relação dos dados (barras para magnitude, linha para série, mapa apenas para relação espacial), com unidade, período e fonte. Use SVG para gráficos e HTML/PDF para texto.
- **Mockup:** alinhe perspectiva, iluminação, máscara e sombra de contato ao ambiente; exporte sempre a arte plana aprovada junto do mockup.

## Higiene de exportação

- **HTML/CSS → PNG/PDF:** fixe viewport e `device_scale_factor` na resolução real de entrega (ex.: 1080×1920 para Stories, 1080×1350 para carrossel 4:5), aguarde `document.fonts.ready` e decodificação de imagens, desabilite animações na captura estática e confirme ausência de overflow.
- **SVG distribuído:** garanta `viewBox` exato, elimine scripts e referências remotas inesperadas.
- **Privacidade e direitos:** não envie assets confidenciais ou não autorizados a serviços externos de geração ou renderização; registre fontes, licenças e pendências de gráfica/plataforma na entrega.
