# Laboratório de campanhas para redes sociais

## Campo Aberto, varejo

**Briefing fictício.** Apresentar uma garrafa térmica laranja de 600 mL com tampa de rosca preta por R$ 89,90, até 15/12/2026 e enquanto durar o estoque. A garrafa e a fotografia foram geradas para o exemplo. A direção usa azul, laranja, contraste de escala e fotografia recortada por função. Para reprodução comercial de um SKU real, seria necessário partir de fotografias ou referências aprovadas.

| Material | Arquivos | Decisão de direção |
| --- | --- | --- |
| Carrossel | [Capa](outputs/carrossel-01.png) · [Contexto](outputs/carrossel-02.png) · [Detalhe](outputs/carrossel-03.png) · [Oferta](outputs/carrossel-04.png) | A capa mostra a garrafa inteira. As telas centrais alternam composição lateral e detalhe, ligadas por uma linha na mesma altura. A oferta tem uma hierarquia própria. |
| Feed e anúncio | [Feed](outputs/feed.png) · [Variação de anúncio](outputs/anuncio.png) | A mesma oferta recebe dois pontos de entrada e enquadramentos, com condições sempre junto ao preço. |
| Stories | [Gancho](outputs/story-01.png) · [Interação](outputs/story-02.png) · [Oferta](outputs/story-03.png) · [Versão animada](outputs/story-animado.mp4) | Na tela 2, reserve a caixa x=60–455, y=675–785 para criar a enquete nativa. Pergunta «Para onde ela vai com você?» e opções «Na mochila» e «Para o trabalho». [Prova de zonas](outputs/story-02-zonas.png). |
| Reel e capa | [MP4](outputs/reel.mp4) · [Capa](outputs/reel-capa.png) · [Quadros](outputs/reel-quadros.png) · [SRT](outputs/reel.srt) | Gancho em 0 s, detalhe em 3 s e preço em 6 s. Texto animado, cortes sobre os acentos do áudio e três segundos de exposição da oferta. A trilha é instrumental sintética original para teste. O SRT entrega o texto informativo opcional. |

[Prancha de campanha](outputs/campanha.png). Legenda proposta: “Da mochila à mesa. Garrafa térmica de 600 mL na cor laranja, com tampa de rosca preta, por R$ 89,90. Oferta até 15/12/2026, enquanto durar o estoque. Confira a oferta.” As informações podem ser reaproveitadas em texto alternativo junto de uma descrição breve do enquadramento de cada peça. A interação foi especificada para montagem nativa e requer uma prévia da plataforma.

## Provas dos outros segmentos

| Segmento | Arquivo | Direção |
| --- | --- | --- |
| Restaurante | [Arte de menu](outputs/restaurante.png) | Ilustração de prato, serifas e paleta quente. Preço, horário e consumo no salão em texto editável. |
| Tecnologia | [Feed](outputs/tecnologia.png) · [Carrossel 1](outputs/tech-carrossel-01.png) · [Carrossel 2](outputs/tech-carrossel-02.png) · [Carrossel 3](outputs/tech-carrossel-03.png) | Traçado contínuo em dois cortes, contraste por etapa e eixo editorial. A curva é ilustrativa e não apresenta medição real. |
| Estética | [Feed](outputs/estetica.png) | Serifas e composição suave, com espaço negativo e forma abstrata. Sem imagem de antes/depois. |
| Serviços | [Feed](outputs/servicos.png) | Contraste amarelo, forma geométrica e hierarquia de serviço e agendamento. |
| Institucional | [Feed](outputs/institucional.png) | Tipografia editorial, camadas verdes e dados do evento separados por hierarquia. |

[Prancha dos segmentos](outputs/segmentos.png).

## Homologação das amostras

- **PASS — inspeção visual e correção.** Primeira prova revelou recorte indevido da tampa na capa e excesso de largura no terceiro slide de tecnologia. As fontes foram ajustadas e os arquivos reexportados. Preços, volume e validade foram confrontados com o briefing. A comparação visual considerou a garrafa inteira na capa, o detalhe da tampa, a mudança de ritmo entre telas e a leitura das condições.
- **PASS — checagem de zona segura.** Foram verificadas as caixas críticas de 18 imagens exportadas com máscara provisória de composição. O utilitário registrou zero achados após a correção. Um teste negativo colocou uma caixa dentro da área reservada para a enquete. O erro foi registrado com o arquivo e coordenadas e devolveu código 1. A máscara é uma hipótese de projeto. Perfil e overlays reais dependem da plataforma.
- **PASS — vídeo.** FFmpeg e ffprobe verificaram os MP4s de 540 × 960, 24 fps, H.264/yuv420p com trilha AAC de 48 kHz. O Reel tem 216 quadros em 9 s, e o Story animado tem 144 quadros em 6 s. Amostras ao redor dos cortes e no fechamento foram extraídas do Reel. A detecção de áudio confirmou batidas próximas a 3 e 6 s no Reel.
- **PASS — teste comparativo de render estático.** [Prancha A/B](outputs/comparacao.png), quatro telas upstream na primeira fila e quatro locais na segunda. Usou o snapshot revisado de [Instagram Carousel Skill](https://github.com/social-media-skills/instagram-carousel-skill/tree/00722be062e804f8ff3ea4b031ebf139116b81e4), o mesmo briefing, foto, Pillow, família Inter, dimensões 1080 × 1350 e configurações JPEG. A baseline usa pesos variáveis e uma predefinição editorial. A versão local escolhe posições, quebras e cores por função. A baseline deu uma capa mais imersiva e produziu prévia de grade e manifesto. A local mostrou a garrafa sem sobrepor a copy, deu foco à tampa e manteve a imagem na tela de oferta. Um teste mediu 0,816 s do renderizador externo com geração de prévias e manifesto, e 0,154 s para desenhar e salvar os quatro JPEGs locais. Como as etapas cronometradas divergem, os valores não estimam ganho de velocidade. Sem custo de API no comparativo. O snapshot ficou fora do catálogo, com fontes locais dele usadas só no teste, chamadas de fallback por rede bloqueadas e sem script de publicação.
- **A validar.** Aceitação em conta real, revisão com outro avaliador, comparação audiovisual com Remotion e HyperFrames, fala e captions sincronizadas a voz, comportamento com SKU real e generalização em múltiplos agentes.

## Reprodução

A partir da raiz, use Python 3.14, Pillow 13.0.0, fontes locais e FFmpeg 9.0.2 para reproduzir as condições da prova. Os argumentos de fonte permitem usar a mesma composição em outros sistemas. Disponibilize Arial regular/negrito e Georgia, ou ajuste a composição ao substituir métricas tipográficas.

```powershell
$lab = 'docs/examples/social-campaign-lab'
$target = Join-Path $env:TEMP 'minha-prova-social'
$ff = (Get-Command ffmpeg.exe).Source
python "$lab/build.py" --photo "$lab/campo-aberto.jpg" --output $target --ffmpeg $ff
python skills/visual-delivery-qa/scripts/social_preflight.py "$target/preflight.json" --overlays "$target/provas"
ffprobe -v error -show_streams -show_format "$target/reel.mp4"
ffmpeg -v error -xerror -i "$target/reel.mp4" -map 0:v -map 0:a -f null -
```

Para reproduzir o comparativo, `compare.py` recebe o caminho de um clone previamente revisado de `social-media-skills/instagram-carousel-skill`, o JPEG da campanha e uma pasta temporária inexistente. Ele extrai somente o script de render e duas fontes do commit fixado. A rotina foi executada sem rede, com o fallback de download explicitamente bloqueado. Inspecione o código antes da execução em outro ambiente. Os assets da campanha, inclusive a foto gerada, são originais. Nenhum arquivo de fonte de terceiros acompanha o laboratório.
