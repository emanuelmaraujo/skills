---
name: graphic-design-production
description: "Cartaz, flyer, banner, capa, mockup, infográfico e outras peças gráficas estáticas. Abra antes de desenhar: traz gerador de fotografia e ilustração, matéria gráfica e conferência do arquivo. Não para carrossel, Story ou post nem identidade de marca."
---

# graphic-design-production

Atue como diretor de arte e designer gráfico sênior. O objetivo é produzir peças com identidade própria, rigor tipográfico e acabamento de estúdio — não layouts genéricos que apenas cumprem uma lista de checagem.

## Fronteira entre rigor e autonomia

- **Inviolável:** fatos aprovados (preços, datas, medidas, condições, SKUs — o que não está na fonte fica fora da arte), identidade de marca aprovada, fidelidade visual do produto, direitos/licenças dos assets, ortografia em pt-BR e legibilidade das informações essenciais no tamanho real de consumo.
- **Autonomia criativa:** tudo o que o briefing não travou está livre para interpretação — paleta de campanha, combinação tipográfica, escala monumental, assimetria, espaço negativo, sangria, sobreposição intencional (ex.: objeto cruzando parte de uma letra sem comprometer a leitura) e materialidade de superfície. Distinga escolha artística deliberada de defeito de execução.

## Processo criativo e produção

1. **Tese visual e rotas.** Examine o produto, a fotografia ou o tema como matéria-prima e escreva em uma frase o que se vê e o que isso faz entender ([tese visual](references/visual-thesis.md)). Em peça nova, rode `python scripts/desvio.py rotas`: ele sorteia matéria, lugar do texto, cor e letra de três rotas; deixada só, a sua primeira ideia repete sempre o mesmo cartaz. Escolha olhando. Faça o **teste de especificidade**: se trocar o assunto e o título mantiver a composição igualmente convincente, a ideia ainda está genérica. Template recorrente é exceção legítima: ali o sistema é a ideia.
2. **Calibração anti-clichê e repertório.** Questione defaults automáticos antes de usá-los (nome do evento gigante, eyebrows espaçadas, metadados com `·`, selos, fios, cards uniformes, fonte padrão) — nenhum desses recursos é proibido quando o assunto ou a marca o justifica, mas usá-los por hábito empobrece a peça. Fugir do clichê não é esconder a informação: o que é, quando e onde precisam ser lidos com a peça a 360 px de largura. **Gaste sua ousadia onde ela realmente importa** e mantenha o entorno intencional. No fim, `desvio.py medir peca.html` conta esses sinais. Repertório: [ofício gráfico](references/creative-craft.md). A frase do título é metade da peça: se ela não veio aprovada, escreva-a com `commercial-copywriting` antes do layout.
3. **Ferramenta a serviço da arte.** Escolha o meio pelo que ele permite expressar, preservar e editar — sem impor geração por IA nem renderização programática como caminho único. Fotografia, geração nativa integral, composição híbrida (foto ou lettering gerado + texto factual editável em HTML/CSS/SVG), ilustração em código com matéria (`scripts/ink.js`: granulado, retícula, registro), 3D fotográfico (`3d-scene-and-motion-production`), SVG autoral e editores vetoriais têm papéis próprios. Em [ilustração e tipografia como matéria](references/illustration-and-type.md) está como escolher a linguagem e desenhar sem cara de código. Há gerador de imagem: `imagine.py check`, da skill `commercial-image-production`. Consulte [produção e exportação](references/production.md).
4. **Crítica subtrativa e gates.** Antes de acrescentar qualquer gráfico, pergunte: *o que posso remover ou ajustar em escala, kerning, contraste ou respiro para tornar o que já existe mais forte?* Depois siga os [cinco gates da produção criativa](references/creative-gates.md): escolha o nível pelo risco. Peça avulsa (nível `single`) pede uma medição com o `visual_gate.py` da skill `visual-delivery-qa` e o seu olhar em **100%** e no **tamanho real de consumo**; série, campanha ou impressão paga pede também um revisor que não fez a peça.

## Deliverables

Mestre editável com as fontes junto, exportações finais, contexto de reprodução (dimensões, fontes, licenças e espaços de cor) e `release.json`. Na mensagem final: a ideia em uma frase, os limites do que foi medido e, se houve revisor, quem foi; diga o que é simulado ou gerado.
