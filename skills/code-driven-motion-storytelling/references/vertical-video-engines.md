# Motores para Reel e Story animado

| Motor | Use quando | Prova mínima |
| --- | --- | --- |
| Remotion | A composição precisa de props tipadas, componentes React e versões de mesma timeline. | Defina fps, duração e dimensões na composição. Use Sequence para intervalos e derive posições do frame local. Trave versões e a resolução de fontes e mídia. Renderize o mesmo frame por seek isolado e sequencial; compare imagem, legenda e composição. |
| HyperFrames | A fonte desejada é HTML/CSS editável e a equipe já usa timelines no navegador. | Declare clipes e durações na composição. Registre timeline pausada com chave estável e siga o contrato da versão local. Faça check e snapshots com a interface permitida, confira dois quadros de cada emenda, depois renderize e decodifique. |
| FFmpeg | A autoria é por quadros, mídia já editada ou filtros de composição e áudio. | Trave timebase, FPS, escala e pixel format. Se usar xfade, normalize timebase, resolução e FPS de ambas as entradas. Confira amostras antes e depois do ponto de transição. Use ffprobe e decode integral nos streams que entram na entrega. |
| Editor com timeline | A revisão editorial e os ajustes manuais de áudio ou vídeo dominam a tarefa. | Entregue versão editável e exportação. Garanta a localização de fontes/mídias e documente codecs, mix e zonas seguras. |

Escolha o motor que represente o que precisa permanecer editável. Preserve storyboard, fatos, fontes, imagens e áudio em uma comparação. Meça separadamente custo de configuração, tempo de render e falhas de saída. Confira licença de distribuição do motor, assets e codecs. Use dependências fixadas e inspecione download, registry e telemetria. A visualização pode usar assets locais, mesmo que um upstream sugira publicar ou enviar um evento.

Trate tempo de corte como contrato: numere frames desde zero, use intervalos com fim exclusivo, mantenha título e preço em tela depois do movimento e cheque primeiro frame, emenda e último frame. Mapeie transições à função narrativa (corte de ação, correspondência de forma ou passagem de seção). Use entrada veloz e repouso para leitura. Para captions, agrupe por unidade de sentido e exporte SRT ou WebVTT quando necessário, além de queima na imagem quando exigida. Aplique destaque progressivo apenas se estiver ligado à fala ou ao beat e revise no MP4. Confira a leitura com som desligado.

Teste áudio e imagem juntos em um ponto de sincronização: gesto, corte, entrada de texto ou palavra. Meça eventos nas trilhas e confirme visualmente no render final. Selecione música e voz licenciadas; controle pico e balanço, e use loudness alvo apenas se o destino o especificar. Preserve a trilha original para reedição. Use material gerado para cenas compatíveis com o briefing, alinhando perspectiva, cor, continuidade e direitos antes da composição.

[Remotion CLI](https://www.remotion.dev/docs/cli/render) · [Remotion Sequence](https://www.remotion.dev/docs/sequence) · [HyperFrames](https://github.com/heygen-com/hyperframes) · [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html)
