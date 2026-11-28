# Radar de ferramentas e skills visuais — rodada 2

A lista trouxe 37 links. Dois se repetiam. Os 35 endereços distintos levaram a 33 referências de GitHub (incluindo três alternativas para caminhos com 404) e dois serviços web. Dos 33, 30 entram no radar e três já estavam monitorados.

## Como aplicar nas suas skills

1. **Vídeo programático.** Em `code-driven-motion-storytelling`, pilote um explicador de 15 segundos com HyperFrames e um motor da primeira rodada. Use o mesmo roteiro, mídia e proporção. Revise legendas, ponto de corte, três quadros de controle e o MP4 com FFmpeg/ffprobe. WhisperX e librosa entram quando alinhamento de fala ou ritmo muda a entrega.
2. **SVG e marca.** Em `logo-design` e `logo-animation`, guarde o SVG master, gere uma variante otimizada com SVGO e compare o render antes/depois com resvg e navegador. Use Paper.js quando a tarefa exigir operações de paths, SVG.js para manipulação no navegador e OpenType.js para investigar glifos.
3. **3D e motion de interface.** Em `web-3d-experience-builder`, escolha um efeito que resolva uma necessidade e meça a cena com e sem ele. Use a rubrica de Emil em `web-motion-engineer` para checar foco, interrupção e movimento reduzido. Use screenshots e critérios do projeto para avaliar as propostas de direção visual.

## Áudio, vídeo e legendas

| Fonte | Radar / licença indicada | Aplicação nas skills |
| --- | --- | --- |
| [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg) | Nova · LGPL/GPL conforme o build | Pós-produção e inspeção de mídia. `code-driven-motion-storytelling`, `logo-animation`. Separe composição de transcodificação. Valide streams, FPS, áudio e duração com ffprobe. Confira a licença do build e dos codecs. |
| [m-bain/whisperX](https://github.com/m-bain/whisperX) | Nova · BSD-2-Clause | Transcrição, alinhamento de palavras e diarização. `code-driven-motion-storytelling`. Use para gerar rascunho de legendas. Revise português, nomes próprios, tempo e troca de falantes. Valide modelo, GPU e acesso ao áudio. |
| [librosa/librosa](https://github.com/librosa/librosa) | Nova · ISC | Análise musical em Python. `code-driven-motion-storytelling`. Use batidas e ataques como candidatos a cortes, com revisão auditiva e trilha autorizada. |
| [ManimCommunity/manim](https://github.com/ManimCommunity/manim) | Já monitorada · MIT | Renderização de explicadores matemáticos em Python. `code-driven-motion-storytelling`. Já monitorado. Use quando fórmulas e transformações são parte do argumento. |
| [gongnyang/reelforge](https://github.com/gongnyang/reelforge) | Nova · Apache-2.0 | Pipeline de vídeo narrado com cenas editáveis. `code-driven-motion-storytelling`. Estude a ficha de cena, revisão por trecho e exportação repetível. Valide pressupostos de idioma, mídia e dependências. |
| [omkamal/animated-diagrams-skill](https://github.com/omkamal/animated-diagrams-skill) | Nova · Apache-2.0 | Skill para diagramas animados. `code-driven-motion-storytelling`. Reaproveite sequência de estados e destaques por etapa. Entregue diagrama estático ou texto equivalente. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Nova · Apache-2.0 | Composição e renderização de vídeo a partir de HTML. `code-driven-motion-storytelling`. Compare com Motion Canvas e Remotion sobre o mesmo roteiro. Separe composição, prévia e validação do MP4. |
| [tugrawork-creator/saas-motion-kit](https://github.com/tugrawork-creator/saas-motion-kit) | Nova · A confirmar | Storyboards e linguagem de movimento para vídeos SaaS. `product-art-direction`, `code-driven-motion-storytelling`. Use a ideia de variar tom e ritmo por objetivo. Confirme a licença antes de reutilizar templates ou transições. |
| [sarpstar/cinecode](https://github.com/sarpstar/cinecode) | Nova · MIT | Fluxo de filmes programáticos. `code-driven-motion-storytelling`. Compare storyboard, fonte editável e uso de áudio. Confira as ferramentas e a procedência dos assets citados pelo pacote. |
| [kiselas/every-frame-is-code](https://github.com/kiselas/every-frame-is-code) | Nova · MIT | Render quadro a quadro com HTML, Canvas e WebGL. `code-driven-motion-storytelling`. Avalie tempo determinístico, amostras de quadros e fallback para render. Use fixture pequena e revise o ambiente de captura. |
| [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | Nova · Apache-2.0 | Planejamento de tomadas para vídeos de produto. `code-driven-motion-storytelling`. Prototipe uma ficha de tomada com ponto de atenção, duração e continuidade. Confira direitos das prévias e editor de destino. |
| [sub-level/marketing-videos](https://github.com/sub-level/marketing-videos) | Nova · MIT | Pipeline de lançamento com Remotion. `code-driven-motion-storytelling`, `product-art-direction`. Estude a estrutura gancho, demonstração e fechamento. Use provas reais de produto e mídia autorizada. |
| [mylxsw/cinematic-video-skill](https://github.com/mylxsw/cinematic-video-skill) | Nova · MIT | Vídeo narrativo e revisão de layout. `code-driven-motion-storytelling`. Compare verificação factual, fluxo de prévia e checagem de safe area. Separe fontes factuais dos scripts de render. |
| [vibegameengine/video-motion-craft](https://github.com/vibegameengine/video-motion-craft) | Nova · MIT | Composição e edição com Remotion e FFmpeg. `code-driven-motion-storytelling`. Examine o fluxo de edição e montagem. Confira licenças e atribuições de cada material incorporado antes de reaproveitar. |

## Motion web e 3D

| Fonte | Radar / licença indicada | Aplicação nas skills |
| --- | --- | --- |
| [airbnb/lottie-web](https://github.com/airbnb/lottie-web) | Já monitorada · MIT | Player web Lottie. `logo-animation`. Já monitorado. Compare o frame estático, movimento reduzido e compatibilidade com assets do export. |
| [greensock/GSAP](https://github.com/greensock/GSAP) | Nova · GSAP Standard License | Timelines web, SVG e animação acionada por scroll. `web-motion-engineer`, `logo-animation`. Use quando a stack já usa GSAP. Verifique foco, desmontagem, movimento reduzido e termos da Standard License. |
| [cocopon/tweakpane](https://github.com/cocopon/tweakpane) | Nova · MIT | Painel de parâmetros para protótipos. `web-3d-experience-builder`. Ajuste luz, câmera ou partículas durante a prototipagem e persista presets aprovados no código. Restrinja o painel de depuração ao ambiente de desenvolvimento. |
| [Alchemist0823/three.quarks](https://github.com/Alchemist0823/three.quarks) | Nova · MIT | Partículas e efeitos para Three.js. `web-3d-experience-builder`. Pilote um único efeito que ajude a explicar o produto. Limite emissão, overdraw e carga em mobile. |
| [pmndrs/react-postprocessing](https://github.com/pmndrs/react-postprocessing) | Nova · MIT | Pós-processamento em React Three Fiber. `web-3d-experience-builder`. Meça antes/depois e desabilite passes dispensáveis no perfil limitado. |
| [pmndrs/react-three-rapier](https://github.com/pmndrs/react-three-rapier) | Nova · MIT | Física Rapier em React Three Fiber. `web-3d-experience-builder`. Use só se colisão ou gravidade fizerem parte da interação. Teste reset, desempenho e alternativa acessível. |
| [gkurt/tegaki](https://github.com/gkurt/tegaki) | Nova · MIT | Animação de escrita à mão na web. `logo-animation`, `web-motion-engineer`. Pilote uma assinatura aprovada. Verifique acentos, legibilidade, licença de fonte e quadro estático. |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | Nova · MIT | Revisão de interações, animação e acabamento de UI. `web-motion-engineer`. Transforme critérios de interrupção, foco, timing e desempenho em testes sobre o componente real. |

## Direção, design e agentes

| Fonte | Radar / licença indicada | Aplicação nas skills |
| --- | --- | --- |
| [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design) | Nova · MIT | Skill de direção visual e entregas HTML. `product-art-direction`. Examine a seleção de referências e direções. Use conteúdo real e preserve identidade aprovada. Revise direitos das amostras. |
| [AgentsORG/design-engineering](https://github.com/AgentsORG/design-engineering) | Nova · MIT | Referência de revisão e avaliação de design por agentes. `agent-skill-quality-engineer`, `web-design-orchestrator`. Extraia uma rubrica reproduzível e compare amostras com o mesmo briefing. Revise scripts, custos e permissões antes de usar o fluxo. |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | Nova · MIT | Direção visual com referências e QA em navegador. `product-art-direction`, `frontend-visual-qa`. Use brief visual e comparação antes/depois. Reaproveite critérios de revisão sem impor scripts, fontes ou estética à stack. |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | Já monitorada · A confirmar | Coleção oficial de skills para agentes. `agent-skill-quality-engineer`. Já monitorado. Use como referência de distribuição, versionamento e escopo de ativação. |
| [penpot/penpot](https://github.com/penpot/penpot) | Nova · MPL-2.0 | Plataforma de design e prototipagem. `design-system-architect`, `web-design-orchestrator`. Compare handoff de tokens, componentes e especificação de interação quando o projeto usar Penpot. |

## SVG, fontes e imagem

| Fonte | Radar / licença indicada | Aplicação nas skills |
| --- | --- | --- |
| [svgdotjs/svg.js](https://github.com/svgdotjs/svg.js) | Nova · A confirmar | Manipulação e animação de SVG. `logo-animation`, `code-driven-motion-storytelling`. Anime grupos e trajetórias de um SVG aprovado. Preserve viewBox, estados estáticos e compatibilidade com a stack. |
| [opentypejs/opentype.js](https://github.com/opentypejs/opentype.js) | Nova · MIT | Leitura de fontes OpenType em JavaScript. `logo-design`, `logo-animation`. Inspecione glifos e métricas e compare contornos. Verifique acentos, kerning e permissão de uso ou incorporação da fonte. |
| [fogleman/primitive](https://github.com/fogleman/primitive) | Nova · MIT | Aproximação de imagens por formas geométricas. `product-art-direction`. Experimente releituras de uma imagem licenciada. Compare legibilidade e reconhecimento em tamanho real. |
| [svg/svgo](https://github.com/svg/svgo) | Nova · MIT | Otimização de SVG. `logo-design`, `logo-animation`. Use configuração versionada. Prove que IDs, máscaras, referências, viewBox e semântica usados continuam válidos. |
| [linebender/resvg](https://github.com/linebender/resvg) | Nova · Apache-2.0 | Renderização de SVG. `logo-design`, `frontend-visual-qa`. Gere previews raster reproduzíveis. Compare com o navegador real quando a entrega depender de fontes, CSS ou interação. |
| [paperjs/paper.js](https://github.com/paperjs/paper.js) | Nova · MIT | Geometria vetorial e desenho 2D em Canvas. `logo-design`, `code-driven-motion-storytelling`. Use operações de paths e geometria procedural para gerar SVG editável. Compare contornos, precisão e tamanho final. |

## Referências web

- **Uizze** oferece busca de telas e jornadas para pesquisa visual. Registre o padrão observado e a origem antes de aplicar à direção de arte. [Uizze](https://uizze.com/)
- **ThinkUI** se apresenta como MCP de referências de interface, componentes, fontes e ícones. Avalie primeiro por pesquisa de referências e revise acesso e dados enviados antes de conectar. [ThinkUI](https://thinkui.xyz/)

## Links com 404

Os endereços abaixo foram resolvidos pelo t.co, mas a página de destino retornou 404. As alternativas são inferências pela organização ou pelo autor e assunto.

- [Leonxlnx/taste](https://github.com/Leonxlnx/taste) → [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill)
- [emilkowalski/s](https://github.com/emilkowalski/s) → [emilkowalski/skills](https://github.com/emilkowalski/skills)
- [vercel-labs/ag](https://github.com/vercel-labs/ag) → [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills), já no radar

## Limites da análise

Curadoria documental com repositórios públicos, metadados e fontes oficiais. As licenças indicadas são de nível de repositório ou do motor. Verifique arquivos, modelos, mídias e dependências separadamente para adoção. Os pilotos aguardam execução. O radar monitora metadados e mantém a importação automática desativada. [Termos do GSAP](https://gsap.com/community/standard-license/) · [Licenciamento do FFmpeg](https://ffmpeg.org/legal.html)
