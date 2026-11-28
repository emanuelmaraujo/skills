# Radar de motion, 3D e vídeo programático

## Mapa dos 14 repositórios

| Fonte | Uso principal | Como explorar nas skills | Licença a considerar |
| --- | --- | --- | --- |
| [Three.js](https://github.com/mrdoob/three.js) | Biblioteca 3D para navegador | `web-3d-experience-builder`. Viewer de GLB com câmera, iluminação, controles HTML e imagem de fallback. Compare desempenho, perda de contexto e descarte de geometrias/texturas. | MIT |
| [Blender](https://github.com/blender/blender) | Aplicativo 3D e espelho oficial | `web-3d-experience-builder`, `logo-animation`. Prepare e valide um GLB no Blender e confira material, escala, eixos, texturas e peso no viewer. Aplique também a renders de vinhetas. | GNU GPL |
| [gifenc](https://github.com/mattdesl/gifenc) | Codificador de GIF em JavaScript | `logo-animation`. Crie a versão GIF a partir de quadros aprovados. Verifique paleta, banda de cor, transparência binária, duração e emenda. Preserve o master. | MIT |
| [LUME](https://github.com/lume/lume) | Componentes declarativos 3D para web | `web-3d-experience-builder`. Avalie uma cena pequena se o projeto já usar Web Components. Compare fallback, integração com SSR, carga e comportamento em mobile. | MIT |
| [TweenJS](https://github.com/CreateJS/TweenJS) | Interpolação e timelines CreateJS | `web-motion-engineer`. Use como referência de manutenção em projetos CreateJS. Revise easing, cancelamento e descarte. Compare com CSS ou Web Animations em projetos novos. | MIT |
| [lottie-web](https://github.com/airbnb/lottie-web) | Player web de animações Lottie/Bodymovin | `logo-animation`, `web-motion-engineer`. Reproduza uma assinatura vetorial aprovada. Confira suporte do export, assets externos, quadro estático, movimento reduzido e descarte do player. | MIT |
| [Two.js](https://github.com/jonobr1/two.js) | API de desenho 2D com renderizadores SVG, Canvas e WebGL | `code-driven-motion-storytelling`. Prototipe diagramas vetoriais dirigidos pelo tempo. Escolha o renderizador pelo volume e pelo destino. Verifique nitidez, custo e fallback. | MIT |
| [Shifty](https://github.com/jeremyckahn/shifty) | Interpolação independente de renderizador | `web-motion-engineer`, `code-driven-motion-storytelling`. Separe interpolação, relógio e desenho. Prove estados em instantes conhecidos e cancelamento de animações, mesmo usando outra biblioteca. | MIT |
| [Manim Community](https://github.com/ManimCommunity/manim) | Animação matemática e explicadores em Python | `code-driven-motion-storytelling`. Use cenas, equações e transformações explícitas para vídeos didáticos. Confira legibilidade e dependências do projeto, incluindo LaTeX se usado. | MIT |
| [Anime.js](https://github.com/juliangarnier/anime) | Motor de animação JavaScript com timelines e SVG | `web-motion-engineer`, `logo-animation`. Use para sequências DOM/SVG quando já fizer parte da stack. Valide versão, interrupção, movimento reduzido e cleanup. | MIT |
| [Ola](https://github.com/franciscop/ola) | Interpolação suave de valores numéricos variáveis | `premium-dashboard-builder`, `web-motion-engineer`. Experimente suavizar valores de telemetria sem alterar o dado canônico. Valide mudanças abruptas e leitura imediata em movimento reduzido. | MIT |
| [Motion](https://github.com/motiondivision/motion) | Biblioteca de animação para React e JavaScript | `web-motion-engineer`, `premium-dashboard-builder`. Pilote transições de layout e entrada/saída em componentes React. Teste foco, navegação rápida, movimento reduzido e custo de carregamento. | MIT no repositório; conteúdo premium separado |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | Biblioteca TypeScript e editor de animação vetorial | `code-driven-motion-storytelling`. Compare cenas compostas por geradores, prévia e sincronização com voz. Renderize uma amostra curta antes de escolher o exportador do projeto. | MIT |
| [Remotion Agent Skills](https://github.com/remotion-dev/skills) | Pacote oficial de skills de composição, preview, render, legendas e licenças | `code-driven-motion-storytelling`, `logo-animation`. Reaproveite o método de separar composição, prévia, stills de controle, legendas e exportação final. Revise os termos do motor e a proveniência antes de copiar arquivos do pacote. | Motor com termos próprios; licença dos arquivos do pacote a confirmar |

## O que vale testar primeiro

1. **Explicador de 15 segundos.** Compare Remotion e Motion Canvas sobre o mesmo roteiro e os mesmos arquivos. Aceite com source editável, prova de abertura, meio e fim, FPS, duração e sincronia de legenda/áudio. Use Manim quando as equações ou transformações matemáticas forem o objetivo.
2. **GLB do Blender no Three.js.** Teste um ativo aprovado com escala, material e texturas conferidos. Meça tamanho do GLB e tempo de carregamento em mobile. Exija fallback estático e a operação principal da página disponível mesmo se a cena falhar.
3. **Uma interação real em React.** Use a biblioteca já adotada ou compare Motion com CSS/WAAPI. Verifique foco, navegação rápida, movimento reduzido e custo. Para vinhetas vetoriais já aprovadas, faça um piloto separado em Lottie. Gere GIF só quando o canal pedir.

Mantenha os critérios nas skills existentes e documente os motores como opções carregadas conforme o contexto. Use TweenJS em manutenção de CreateJS. Use Ola, Shifty e Two.js como referências para isolar, respectivamente, suavização de valores, interpolação e desenho. Considere uma skill nova quando um piloto mostrar um fluxo recorrente que as atuais não cobrem.

## Evidência e adoção

Os repositórios e seus metadados públicos foram consultados em 28/11/2026. A classificação reflete o uso principal de cada fonte. Remotion é o pacote de Agent Skills da lista. As outras fontes entram como ferramentas ou referências técnicas. O GitHub identificava todos como não arquivados na consulta. O último push no TweenJS, no gifenc e no lottie-web era de 2023, 2024 e 2025, respectivamente. Trate essas datas como sinais para verificar manutenção e compatibilidade antes de adotar, e confirme a versão efetivamente usada pelo projeto.

O radar observa metadados e diffs. A análise não inclui execução de engines, benchmarks ou auditoria integral de dependências. Para adoção, verifique licença do motor, do arquivo reaproveitado e dos ativos. Se o fluxo depender de instalação, navegador de render, telemetria ou serviço pago, aplique as regras do projeto antes de ativar. [Licença do Blender](https://github.com/blender/blender/blob/main/COPYING) · [Licença do Remotion](https://www.remotion.dev/docs/license) · [Skills oficiais do Remotion](https://www.remotion.dev/docs/agents/skills)
