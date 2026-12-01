# Sulco, varejo de vinil fictício

Uma peça vertical de oito segundos para uma seleção de LPs usados. O gesto de puxar o disco do envelope conduz a abertura. O disco cresce e assume o quadro do meio, e a oferta toma o primeiro plano enquanto os sulcos continuam a girar discretamente atrás dos caracteres. A peça usa papel, tinta laranja e preto carvão, com escala de cartaz na tipografia e um corpo monoespaçado que dá à chamada comercial o caráter de informação impressa.

[MP4](sulco.mp4) · [Quadros extraídos](quadros.png) · [Abertura](abertura.png) · [Oferta](oferta.png) · [Oferta em SVG](oferta.svg) · [Fonte](render.py)

## Referências e decisões

O estudo de Hunky Dory mostra como a retirada de um disco da capa pode gerar um motivo comercial a partir de um gesto já reconhecível. Em Sulco, essa ação é física dentro do quadro e conduz ao maior plano do objeto. A identidade, a capa e o disco foram desenhados para o exemplo. [Adam Hajnos, Hunky Dory Records](https://www.adamhajnos.com/work/hunky-dory-record-store)

O cartaz de Nuits Sonores, de Studio Feixen, sugere que a geometria rítmica pode ser exuberante enquanto data e nome retêm pontos de leitura. Em Sulco, os anéis surgem do próprio material anunciado. A composição final reduz a sua força para que o preço seja lido primeiro. [Prêmios Suíços de Design, Studio Feixen](https://www.schweizerkulturpreise.ch/de/studio-feixen)

## Mecanismo e prova

A cena é desenhada em SVG em função do tempo. FontTools converte apenas as palavras usadas em contornos tipográficos, o PyMuPDF rasteriza cada quadro e FFmpeg codifica e monta vídeo e áudio. A textura e o som são gerados localmente e com semente fixa. Não há fotografia, arquivo de fonte ou música de terceiros no pacote. O HTML de teste não obteve captura Chromium/Playwright neste sandbox. Remotion e HyperFrames não foram executados.

Reprodução em Windows, com Python, PyMuPDF, fontTools, FFmpeg e as fontes locais usadas no script:

```powershell
python docs/examples/creative-limits/retail/render.py
```

A prova de oferta mostrou que o selo vermelho do LP interferia no zero de R$ 90. A solução foi deslocar o disco e reduzir o selo a tons escuros. A revisão independente apontou que a data, as condições e o CTA perdiam força em tamanho de telefone. O fechamento usa agora uma data em corpo 33, condições em duas linhas no corpo 24 e um CTA em marfim com seta em laranja. A hierarquia principal e a duração da leitura permanecem. O render foi decodificado integralmente com FFmpeg. `ffprobe` confirmou 540 × 960, 24 fps, 192 quadros, H.264/yuv420p e AAC a 48 kHz. Inspecionamos quadros amostrados e o fechamento reduzido a 360 px, sem teste de reprodução em conta social.

O vocabulário de gesto, repouso e mudança de escala das referências criativas explica a direção. O conhecimento que precisou ser obtido na execução foi como extrair contornos de fontes e rasterizar vetores sem um navegador disponível. Isso pode justificar um exemplo reutilizável de mecanismo se reaparecer em outros briefings. Um caso isolado não exige uma regra de produção nova.
