# Motion Branding e Identidade Cinética

Repertório avançado para transformar logotipos e sistemas visuais em linguagens de movimento coerentes, inspirado em estúdios de referência (DIA Studio, Pentagram, Ordinary Folk) e design engineering moderno.

## 1. De "Efeito de Entrada" para Comportamento de Marca

Uma animação de logo de estúdio raramente responde à pergunta *"qual efeito aplico?"* — ela responde a *"qual lei física e rítmica governa esta marca?"*:
- **Ritmo e caráter de curva:** uma marca técnica/arquitetônica usa aceleração decidida e chegada amortecida sem overshoot; uma marca esportiva usa impulso direcional e corte seco; uma marca lúdica ou artesanal usa elasticidade tátil ou cadência orgânica (como animação em 12 fps / *stepped timing* quando motivado pelo meio).
- **Coerência com o sistema (`brand-identity-system`):** a mesma lei de movimento que constrói o logo deve aparecer nas transições de seção do site, no loading do produto, nas cartelas sociais e nos elementos gráficos dinâmicos.
- **Estado de repouso soberano:** o movimento conduz o olhar *até* a marca aprovada; nunca compete com ela nem deixa o lettering balançando sem motivo após pousar.

## 2. Repertório de Técnicas Autorais

| Família de gesto | Como construir com rigor | Onde brilha |
| --- | --- | --- |
| **Derivação geométrica** | Decomponha o símbolo em seus módulos reais (diagonais, arcos, grades, contraformas) e monte-o seguindo o próprio eixo construtivo | Símbolos modulares, geométricos e marcas arquitetônicas |
| **Lettering e traço vivo** | Use `stroke-dashoffset` sobre a ordem real dos traços ou máscaras de revelação que acompanham o fluxo da caligrafia/serifa; nunca estique/achate o glifo | Wordmarks autorais, assinaturas manuscritas, monogramas |
| **Morphing e continuidade** | Transforme uma forma do sistema (ou o ícone compacto) na assinatura completa com contagem compatível de pontos/segmentos ou sobreposição fluida | Transições entre splash/app icon/header, loaders de marca, vinhetas |
| **Identidade cinética (*"Time is form"*)** | Trate tipografia variável (`wght`, `wdth`, `opsz`), repetição modular, máscaras em colunas ou deslocamento rítmico como assinatura viva | Sites editoriais, campanhas, sistemas culturais/mídia, palcos interativos |
| **Assinatura interativa / reativa** | Conecte o comportamento do símbolo a estados reais (hover magnético contido, progresso de carga, sucesso/erro, áudio, ponteiro) com reversão interrompível | Headers de produto, botões-assinatura, estados de carregamento e onboarding |
| **Loops e vinhetas responsivas** | Projete emenda invisível (mesma posição e velocidade entre último e primeiro quadro) e variações proporcionais (horizontal 16:9, quadrado 1:1, vertical 9:16, micro-assinatura web) | Avatares animados, telas de espera, aberturas/encerramentos de vídeo |

## 3. Matriz Honesta de Motores e Formatos

Escolha pela intenção, ambiente real, manutenção e licença:

| Motor / Formato | Melhor uso | Atenção prática e licenciamento |
| --- | --- | --- |
| **SVG + CSS / WAAPI** | Microgestos em web/UI, hover, revelações limpas e leves | Zero bundle extra; preserve `viewBox`, IDs e `prefers-reduced-motion` |
| **Motion (`motion/react`)** | React/Next.js: layout compartilhado (`layoutId`), molas interrompíveis, transições símbolo↔componente | MIT; ideal para marcas integradas à interface real |
| **GSAP (Timelines / MorphSVG / DrawSVG)** | Coreografias multiestágio precisas, morphing de paths complexos, sincronismo com scroll | Verificar termos da GSAP Standard License para uso comercial |
| **Rive (`rive-wasm` / State Machines)** | Marcas e personagens interativos guiados por máquinas de estado e *Data Binding* em tempo real | Runtime web/WASM é MIT sem royalties; criar/exportar `.riv` exige conta Rive e o plano gratuito inclui splash screen |
| **Lottie (`lottie-web` / dotLottie)** | Reprodução vetorial linear exportada de After Effects / Lottie Creator | MIT player; evitar JSONs gigantes com máscaras/gradientes pesados; sempre prover fallback estático |
| **HyperFrames / Remotion / Motion Canvas** | Vinhetas audiovisuais, Reels/Stories, aberturas e exports MP4/WebM alpha/ProRes determinísticos | Separar composição editável da transcodificação FFmpeg; conferir licença do motor (ex.: termos comerciais do Remotion) |
| **Canvas 2D / WebGL / WebGPU / 3D** | Refração, partículas conceituais, luz física, materiais metálicos/vidro e integração DOM↔Canvas | Controlar orçamento de GPU, `dpr ≤ 2`, fallback estático e descarte de recursos |

## 4. Calibração Contextual (Sem Tempos Dogmáticos)

- **Microgesto em interface recorrente** (ex.: retorno ao topo, hover do logo no header, transição rápida de estado): breve e silencioso (muitas vezes 200–700 ms ou instantâneo sob alta repetição), nunca bloqueando cliques nem deslocando layout.
- **Abertura / assinatura em landing ou produto:** suficiente para a forma se revelar com clareza e assentar com presença, liberando leitura imediata e respeitando `prefers-reduced-motion` (troca direta ou fade suave para a marca completa).
- **Vinheta audiovisual / social:** tempo guiado pela narrativa, batida sonora e janela confortável de leitura da assinatura final (inclusive sem som).

## 5. Áudio Sincronizado (Quando Aplicável)

Quando houver identidade sonora ou trilha:
- **Causalidade:** o som nasce do gesto visual (um encaixe, um toque, um assentamento).
- **Harmonia no mesmo quadro:** ataque sonoro alinhado ao quadro exato do contato/resolução visual.
- **Utilidade:** silêncio também é design — nunca adicione efeitos genéricos de "whoosh" em toda aparição, e prove sempre a eficácia da peça no mudo.
