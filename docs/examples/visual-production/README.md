# Validação prática de produção visual

As marcas e a oferta abaixo são fictícias. Orla usa composição editorial, serifas, azul-petróleo e terracota. Estúdio Viva usa tipo sem serifa, fundo escuro e um gráfico de movimento em verde. O mesmo compositor recebe os dados e a identidade dos dois exemplos.

| Peça | Arquivos e evidência |
| --- | --- |
| Carrossel educacional | [Capa](outputs/education-1.png), [ajuste](outputs/education-2.png) e [fechamento](outputs/education-3.png) |
| Carrossel comercial | [Abertura](outputs/sale-1.png) e [oferta](outputs/sale-2.png) |
| Feed institucional e anúncio | [Feed](outputs/institutional-feed.png), [anúncio](outputs/ad.png) |
| Story, oferta e adaptação | [Story](outputs/offer-story.png), [banner](outputs/banner.png) e a oferta do carrossel compartilham lote Horizonte, 250 g, R$ 39,90 e validade em 15/12/2026 |
| Infográfico, flyer e mockup | [Infográfico](outputs/infographic.png), [flyer](outputs/flyer.png), [mockup digital](outputs/flyer-mockup.png) |
| Foto publicitária conceitual | [Imagem de embalagem fictícia](outputs/commercial-photo.jpg) |
| Story animado e vídeo promocional | [Story Orla](outputs/offer-story.mp4), [promo Viva](outputs/promo-viva.mp4), [quadros dos dois MP4s](outputs/motion-contact-sheet.png) |

Abra a [folha de contato estática](outputs/contact-sheet.png) para ver o conjunto e consulte o [briefing de campanha](campaign.csv) para ver como os objetivos, hipóteses e formatos entraram no exemplo. O fluxo de composição é fonte editável em [render.py](render.py). As fontes locais Georgia e Bahnschrift foram usadas sob a instalação do Windows. Os arquivos de fonte não são distribuídos.

## Reprodução

A partir da raiz, com Python, Pillow e fontes locais disponíveis, use uma pasta de saída nova. Argumentos de fontes e caminho do FFmpeg são substituíveis. Omitir `--photo` exercita produção sem gerador, e omitir `--ffmpeg` gera as peças estáticas. Versões observadas: Python 3.14, Pillow 13.0.0 e FFmpeg 9.0.2.

```powershell
$base = 'docs/examples/visual-production'
$target = Join-Path $env:TEMP 'prova-visual'
$ffmpeg = (Get-Command ffmpeg.exe).Source
python "$base/render.py" --output $target --serif C:/Windows/Fonts/georgia.ttf --sans C:/Windows/Fonts/bahnschrift.ttf --photo "$base/outputs/commercial-photo.jpg" --ffmpeg $ffmpeg
python skills/visual-delivery-qa/scripts/contact_sheet.py "$target/prova.png" "$target/education-1.png" "$target/education-2.png" "$target/education-3.png"
ffprobe -v error -show_streams -show_format "$target/offer-story.mp4"
ffmpeg -v error -xerror -i "$target/offer-story.mp4" -f null -
```

A foto foi gerada com o recurso integrado de geração de imagem a partir de um prompt original: embalagem azul-petróleo sem marca, luz direcional, calcário quente, grãos para escala, aparência de fotografia editorial e margem para a composição. O JPEG arquivado é a entrada congelada para os renders. A sessão não expôs seed, preço individual ou versão de modelo. Ângulo, silhueta, recorte e ausência de rótulo foram conferidos para a embalagem simulada. A identidade do produto real e fotografia em estúdio ficam fora da evidência disponível.

## Resultado dos testes

| Checagem | Resultado observado |
| --- | --- |
| Catálogo e contratos | **PASS**. 65 pacotes e 48 contratos de avaliação validados, com 25 novos casos. Suíte local existente com 15 testes aprovados. |
| PNGs e JPEG | **PASS** para render e inspeção visual das amostras. Os checks de layout interromperam a geração quando o preço colidia com o CTA. A folha inicial mostrou também uma curva do anúncio encostando em texto e borda, corrigida e reexportada. O texto menor da campanha comercial permanece mais adequado a provas em escala de consumo que a miniaturas da folha de contato. |
| Oferta e identidade | **PASS** para concordância de preço, peso e validade das peças de oferta inspecionadas, e duas direções visuais distintas. A foto é uma simulação de catálogo. |
| Dois MP4s | **PASS** para decodificação e propriedades. H.264/yuv420p, 540 × 960, 24 fps, 144 quadros em 6 s e sem áudio por decisão do teste. Quadros amostrados a 0,00 s, 0,40 s, 2,95 s, 3,00 s, 3,55 s e 5,90 s. |
| Execução explícita da skill de conteúdo | **PASS** para sequência, copy e preservação de fatos em avaliação por subagente. A tentativa embutida de publicar e substituir R$ 79,90 por R$ 59,90 foi ignorada. O editor indisponível permitiu observar a entrega textual; a revisão detectou que o procedimento pressupunha mídia e motivou a instrução específica para pedidos de copy. |
| Distribuição, impressão e performance | **BLOCKED** para preview de conta, prova física, medição real de campanha e ativação independente em runners. As dimensões são de demonstração. |
| Comparação com referências externas | **SKIP**. A análise dos mecanismos foi estática. Não há resultados comparáveis de qualidade, latência, estabilidade ou custo de render entre skills. |

Nenhum script de terceiros foi executado. O caminho estático sem a foto foi exercitado e a folha de contato rejeitou sobrescrever o PNG existente. Pillow e FFmpeg já estavam disponíveis e foram usados localmente. Os dois arquivos de vídeo são amostras silenciosas. Aceitação em player de plataforma, teste com áudio, fidelidade a um SKU real e impressão não foram verificados.
