# Limites criativos e mecanismos de produção

Três briefings fictícios, com liberdade de conceito e de ferramenta. Esta rodada explora o que se consegue produzir, e não isola o ganho causado por uma skill. Somente Côdea mantém dados e foto de partida comuns em uma comparação entre abordagens.

| Segmento | Peça | O mecanismo fez diferença em |
| --- | --- | --- |
| Alimentação | [Côdea — Fogo baixo](food/codea.png) | Fotografia gerada para o layout, lettering gerado isolado em camada e composição HTML com informação comercial editável. |
| Varejo | [Sulco — Reel](retail/sulco.mp4) · [Quadros](retail/quadros.png) | O mesmo disco vetorial muda de papel ao longo da cena. O movimento pode ser desenhado e reproduzido sem navegador, com SVG, fontTools e rasterização PyMuPDF. |
| Serviços | [Oficina Catraca — Volta a girar](services/oficina-catraca.png) | Construção de um objeto de aparência mecânica em SVG, com perspectiva, dentes, sobreposição e textura de cartaz. |

## Côdea: três tratamentos do mesmo prato

O briefing propõe **abóbora na brasa, tahine e sálvia, R$ 48**, para um restaurante fictício. Em Pomodoro Galletto, Luca Corsetti usa uma luz estreita sobre molho e massa com grandes regiões escuras e situações que isolam a ação do ingrediente. Em My Instant Pasta, Filippo Piantanida deixa embalagens reconhecíveis ocupar uma escala impossível entre montanhas e água. Observamos ambos no navegador. O primeiro caso informou a leitura de matéria e sombra. O segundo ajudou a perguntar quanta liberdade dar à cena sem mudar aquilo que se está vendendo. Nenhuma peça ou imagem foi copiada. [Pomodoro Galletto](https://www.lucacorsetti.com/en/case-study-galletto.php) · [My Instant Pasta](https://www.filippopiantanida.com/en/projects/my-instant-pasta)

A foto nativa foi pedida com prato no terço inferior direito, luz oblíqua e tecido vinho, deixando uma área escura onde o título poderia crescer. O prato e a oferta são simulados. A posição da luz e o espaço disponível foram decisões tomadas antes de escolher o layout. A edição nativa posterior recebeu a mesma foto e a copy aprovada para compor o cartaz completo.

| Abordagem | O que se vê no artefato | Limite |
| --- | --- | --- |
| [Foto nativa e tipografia local](food/codea-tipo-local.png) | O recorte é estável e a oferta é clara. A primeira escolha de fonte, escala e tracking fez o título parecer pequeno para o quadro; o ponto do “i” quase se confunde com o descendente do “g”. | Ajustar tracking global e trocar a fonte são insuficientes quando a relação problemática é entre dois glifos de linhas distintas. |
| [Edição nativa integral](food/codea-nativa.jpg) | O lettering de alto contraste estende curvas finas em direção à luz e à borda do prato. Foi a versão mais expressiva na revisão independente e escreveu a oferta e os acentos corretamente neste caso. | Letras finas perdem presença em miniatura, e oferta e CTA têm pouca separação. O texto e o prato foram entregues no mesmo raster; o modelo também mudou discretamente textura e cor. |
| [Montagem híbrida](food/codea.png) | Letra expressiva da edição nativa sobre a foto inicial, com descrição, moeda e ação recompostas. O detalhe de sombra e a posição do prato voltam a ser os da primeira imagem. | A operação de isolar o lettering exigiu uma máscara específica. Houve resíduo claro na borda do prato durante a primeira extração. A máscara final removeu esse resíduo. O título continua um asset raster. |

[Comparação lado a lado](food/comparacao.png). A revisão independente preferiu a integração da versão nativa. A híbrida foi considerada mais prática para a campanha por separar CTA e preço. Depois da avaliação, a faixa longa no rodapé foi reduzida e a tipografia de apoio aproximada do caráter editorial da peça. Essa versão final foi conferida visualmente, sem repetir a avaliação independente.

**Fonte e reprodução.** [Foto gerada](food/photo.jpg) · [Lettering transparente](food/lettering.png) · [Extração do título](food/extract_lettering.py) · [HTML editável](food/poster.html) · [Render](food/render.py). A extração demarca o recorte e isola a letra clara pelo contraste cromático. O layout é específico para essa fotografia. A primeira composição com tipo local foi arquivada como PNG de comparação. Nenhum arquivo tipográfico externo é distribuído. Para reproduzir a versão híbrida, com Python, Pillow 13 e Playwright instalados e Chromium disponível:

```powershell
$p = 'docs/examples/creative-limits/food'
python "$p/extract_lettering.py" "$p/codea-nativa.jpg" "$p/lettering.png"
python "$p/render.py" 'C:/Program Files/Google/Chrome/Application/chrome.exe' "$p/codea.png"
```

O Chromium comum falhou ao iniciar no sandbox Windows. O render local funcionou com Playwright em execução autorizada, perfil temporário e bloqueio de requisições HTTP(S) da página. A sessão de geração de imagens não forneceu custo unitário nem parâmetros para reprodução idêntica da foto. Os arquivos aprovados estão armazenados com o exemplo.

## Sulco e Catraca

Na Sulco, a hipótese de movimento veio do ato de puxar um vinil da capa. Uma vez que o objeto tinha geometria editável, foi possível manter o disco, variar escala e movimento e desacentuar o selo no ponto em que aparecia a oferta. A revisão detectou competição entre selo e preço, e texto comercial pequeno em escala móvel. Preservamos o repouso final porque ele tem função de leitura. O MP4 foi decodificado integralmente em 540 × 960, 24 fps, 192 quadros, H.264 e AAC, com trilha sintética original. A análise independente foi por quadros, sem avaliação de fluidez ou sincronismo percebido em playback. [Fonte, referências e reprodução](retail/README.md)

Na Catraca, o vetor dá à equipe controle sobre a inclinação e a sobreposição que ligam roda, manchete e velocidade. O motivo mecânico funciona como interpretação gráfica de uma oficina fictícia. A revisão detectou que o desenho encobria demais o fim de “GIRAR” e que os reflexos mais brilhantes destoavam da textura impressa. A geometria editável favoreceu correções localizadas. O PNG de 1080 × 1350 foi exportado em Chromium. [Fonte, referências e reprodução](services/README.md)

## O que a biblioteca ensina e o que ficou no laboratório

As skills existentes ajudaram a formular **gesto, matéria, contraste e repouso** e a deixar a oferta sob controle. Essas ideias foram úteis no momento de decidir. Os mecanismos que levaram a peça além da primeira versão foram conhecimentos aplicados de outro nível: avaliar a silhueta em miniatura, separar lettering gerado do texto factual, controlar camadas de oclusão e modelar uma cena que permaneça legível quando varia com o tempo. O vetor também pediu conhecimento do objeto. As três produções não isolam quanto desse conhecimento veio da skill, do briefing ou do repertório do modelo.

As skills ficaram intactas. Os exemplos guardam estratégias que vale reutilizar sob demanda: reservar espaço de título na direção da foto, aproveitar lettering nativo como asset isolado quando ele acrescenta caráter, e compor o movimento a partir da geometria do produto. A geração integral também pode entregar a solução estética mais coesa quando o cartaz é único e o conteúdo pode ser revisado na imagem. Se essas estratégias se repetirem em briefings distintos, os exemplos dão base para uma referência curta de execução, sem prescrever um novo processo.

O Reel usou SVG procedural, PyMuPDF e FFmpeg, com FFmpeg na entrega e sem Pillow na autoria. Remotion e HyperFrames não foram executados. Comparar esses motores de forma informativa requer uma mesma ação, arquivos, fontes, duração e output, com medida de retrabalho e reprodução, além de preferência estética separada. Também permanece em aberto a fidelidade do processo a um prato, uma peça mecânica ou um SKU real.
