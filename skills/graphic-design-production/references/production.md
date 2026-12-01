# Produção de peças estáticas

| Entrega | Decisões de composição | Caminho de produção |
| --- | --- | --- |
| Cartaz, flyer ou capa | Ponto focal legível à distância, dados secundários em bloco, prova com maior título e menores condições | Figma, Inkscape ou editor editorial. Para impressão confirme acabamento, sangria, perfil ICC, escala, fontes e PDF exigido pela gráfica. |
| Banner, thumbnail ou anúncio | Promessa visível no recorte, alto contraste, assinatura com espaço, oferta inseparável das condições essenciais | HTML/CSS com screenshot para texto denso, SVG para vetores, composição raster para imagem. Confirme tamanho de veiculação e bordas de corte. |
| Infográfico ou editorial | Escolha a forma pela relação dos dados: barras para magnitude, linha para série, mapa somente para relação espacial. Inclua unidade, período e fonte. Inspecione eixos, arredondamento e ordem de leitura. | Use SVG para gráficos e HTML/PDF para texto. Para artigos, distribua imagens pelos trechos que realmente precisam de explicação ou transição. |
| Mockup | Determine perspectiva, máscara, acabamento e contexto de uso. Preserve proporção e aparência do original. | Aplique a arte a um plano via transformação de perspectiva em editor, Pillow ou ImageMagick. Exporte também a arte plana aprovada. |

Use contrastes de escala, peso e espaço para definir hierarquia antes de adicionar efeitos. Valide fonte com os caracteres reais e pares de cor sobre o fundo efetivo. Em sistemas editoriais, modele colunas e gutters separados dos estilos de texto. Use margens ópticas para títulos e alinhamento numérico para tabelas e preços. Para uma identidade simples, registre funções de cor, escala, grid, tratamento fotográfico, exemplos e exceções. Preserve os elementos aprovados e teste a nova direção em uma peça densa e uma econômica.

Para capturar HTML/CSS, fixe viewport, escala e fontes locais. Aguarde carregamento de fontes e decodificação de imagens, desabilite movimento e inspecione overflow antes da captura via Playwright, Puppeteer ou navegador disponível. Preserve as fontes com licença no projeto. Pillow, Sharp e ImageMagick funcionam bem para composição raster, recorte, normalização e processamento em lote. Canvas funciona para desenho programático e arte procedural: fixe seed e parâmetros e exporte a prova. Satori pode servir a cartões repetíveis se o CSS e as fontes necessários forem suportados. Compare um caso com acentos e quebras antes de escolher.

Rasterize na dimensão de entrega. Em formatos impressos, calcule densidade efetiva da imagem na área final e verifique transparência e conversão de cor com a gráfica. SVG distribuído precisa de viewBox correto; elimine referências remotas e scripts. Preserve uma fonte editável quando o arquivo de entrega exigir texto convertido em curvas. Se o render remoto expuser imagens privadas, utilize um motor local ou aguarde autorização.

## Uma forma original como parte do argumento

Uma peça de serviço pode usar a geometria de um objeto como imagem principal. No cartaz Catraca, o eixo, a inclinação e os dentes do pedivela deram sentido à manchete, e a oferta ficou em uma base quieta. O vetor permitiu liberar traços de letras encobertas e aproximar a textura do objeto da impressão. Para uma peça real, a ilustração precisaria respeitar as características aprovadas do componente. [Cartaz Catraca](https://github.com/emanuelmaraujo/skills/blob/main/docs/examples/creative-limits/services/oficina-catraca.png)
