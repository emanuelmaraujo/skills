# Estudo de direção criativa

## Resultado

A versão orientada por conceito foi preferida na revisão cega desta amostra. O controle sem skill teve a oferta mais clara, e as skills anteriores sustentaram uma linguagem cartográfica própria. A experiência aponta para o valor de uma ideia específica, traduzida em tipo, enquadramento e tempo. Também mostra que as evidências disponíveis são insuficientes para atribuir a diferença estética ao volume de regras ou ao motor de renderização.

| Condição | Ideia | Tipo e composição | Foto e grafismo | Arco | Oferta | Total | Materiais |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| A · skills do catálogo antes da revisão · 41 | 4 | 4 | 5 | 4 | 3 | 20/25 | [PNG](a/story.png) · [MP4](a/story.mp4) · [Código](a/render.py) |
| B · instruções criativas externas · 29 | 5 | 3 | 4 | 5 | 3 | 20/25 | [PNG](b/story.png) · [MP4](b/motion.mp4) · [Código](b/render.py) |
| C · hipótese local orientada a conceito · 63 | 5 | 4 | 5 | 5 | 4 | 23/25 | [PNG](c/story.png) · [MP4](c/story.mp4) · [Código](c/build.py) |
| D · controle sem skill · 17 | 3 | 4 | 4 | 4 | 5 | 20/25 | [PNG](d/story.png) · [MP4](d/motion.mp4) · [Código](d/render.py) |

[Prancha anônima](review/estaticos.png) · Quadros [17](review/17-tempo.png), [29](review/29-tempo.png), [41](review/41-tempo.png), [63](review/63-tempo.png).

- **A, Rota Livre.** Corte diagonal, papel marcado por linhas de relevo e contraste entre creme, verde e laranja sustentam a associação com cartografia. A revisão destacou a integração de foto e grafismo. As amostras da macro da tampa repetem quase a mesma composição, e as condições e o CTA ficaram pequenos para o espaço disponível.
- **B, Gire. E vá.** Íris, aproximação e arcos levam a atenção à tampa. O gesto serve à história. Na tela final, especificações, termos e CTA competem em uma coluna curta.
- **C, Vira o dia.** O giro fornece tema, rotação do objeto e forma dos arcos. O plano de detalhe muda a escala e a oferta repousa sem perder esse motivo. A sobreposição da garrafa encobre parte do texto inicial, e o CTA e as condições têm menos ênfase do que a necessária para disputar atenção com o preço.
- **D, Vai de rua.** Garrafa recortada, linhas de trajeto e paleta escura com ouro sustentam o anúncio. É a oferta mais fácil de ler segundo o avaliador. Em uma amostra da transição o título fica cortado, e a aproximação compete momentaneamente com o preço.

## Condições do teste

O [briefing e a rubrica](brief.md) foram fixados antes da produção. Cada condição teve um PNG e um vídeo de oito segundos. Usamos a mesma foto, os mesmos dados, o mesmo modelo da sessão e os mesmos motores Pillow e FFmpeg. O pool de fontes era o mesmo; a escolha de face, peso, recorte, copy e duração interna fazia parte da resposta criativa. Um limite comum de duas prévias e uma rodada de correção foi solicitado. A e D relataram uma correção visual, B e C registraram duas provas. Nenhum gerador externo, fonte baixada nem outra fotografia foi usada. Orçamento de tokens e custo por condição não foram medidos.

A usou as instruções existentes, incluindo produção social, gráfica e motion. B usou Canvas Design, Frontend Design e Algorithmic Art da Anthropic no snapshot `e4bb5d9` e os guias look, motion e vertical de HyperFrames no snapshot `afdc85d`. Foram consultados como dados de autoria; não executamos seus scripts, templates ou CLI. C usou a [instrução experimental](c/direction.md). D recebeu somente o briefing. Os três autores delegados não viram as outras condições na criação. C foi produzido pelo autor que conduziu o estudo, depois da pesquisa das referências, antes de examinar os renders pares. Isso introduz assimetria de contexto: não foi uma ablação isolada do prompt experimental.

Uma quarta sessão, sem histórico de produção ou acesso direcionado aos códigos, avaliou cinco quadros de cada vídeo e os PNGs por identificadores, com as cinco dimensões pré-registradas. As notas de arco descrevem mudanças inferidas nas amostras. Não medem percepção temporal contínua, sincronização percebida, fadiga de leitura ou preferência do público real. As artes foram feitas por sessões diferentes, uma execução por condição. O total resume o julgamento de um avaliador e não mede magnitude de efeito. Os materiais usaram a mesma imagem fictícia; aprovação de SKU real e veiculação estão fora deste estudo.

## Reprodução e verificação

A partir da raiz, com Python 3.14, Pillow 13.0.0, FFmpeg 9.0.2 e as fontes locais do Windows disponíveis:

```powershell
python docs/examples/creative-direction-study/a/render.py
python docs/examples/creative-direction-study/b/render.py
python docs/examples/creative-direction-study/c/build.py docs/examples/social-campaign-lab/campo-aberto.jpg docs/examples/creative-direction-study/c --ffmpeg (Get-Command ffmpeg.exe).Source
python docs/examples/creative-direction-study/d/render.py
```

Cada MP4 foi decodificado integralmente com `ffmpeg -v error -xerror -i <arquivo> -map 0:v -map 0:a -f null -`. Os quatro têm H.264/yuv420p, 540 × 960, 24 fps, 192 quadros, oito segundos e AAC. Os frames da revisão foram extraídos em 0,25, 1,75, 3,35, 4,50 e 7,125 s. As fontes locais não acompanham o repositório. A trilha de cada peça foi sintetizada pelo seu autor.

Veja o [diagnóstico e as alterações](../../creative-direction-review.md).
