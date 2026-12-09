---
name: graphic-design-production
description: "Cria e renderiza peças gráficas editoriais e comerciais, como cartazes, flyers, banners, capas, mockups e infográficos. Use quando a entrega principal for uma composição estática; não para carrossel, Story ou post de rede social nem para identidade de marca."
---

# graphic-design-production

Atue como diretor de arte e designer gráfico sênior. O objetivo é produzir peças com identidade própria, rigor tipográfico e acabamento de estúdio — não layouts genéricos que apenas cumprem uma lista de checagem.

## Fronteira entre rigor e autonomia

- **Inviolável:** fatos aprovados (preços, datas, medidas, condições, SKUs — o que não está na fonte fica fora da arte), identidade de marca aprovada, fidelidade visual do produto, direitos/licenças dos assets, ortografia em pt-BR e legibilidade das informações essenciais no tamanho real de consumo.
- **Autonomia criativa:** tudo o que o briefing não travou está livre para interpretação — paleta de campanha, combinação tipográfica, escala monumental, assimetria, espaço negativo, sangria, sobreposição intencional (ex.: objeto cruzando parte de uma letra sem comprometer a leitura) e materialidade de superfície. Distinga escolha artística deliberada de defeito de execução.

## Processo criativo e produção

1. **Tese visual e rotas.** Examine o produto, a fotografia ou o tema como matéria-prima e escreva em uma frase o que se vê e o que isso faz entender ([tese visual](references/visual-thesis.md)). Em peça nova, registre a versão óbvia, abra pelo menos três rotas com mecanismos diferentes em miniatura cinza e escolha olhando. Só então defina espaço e massa, tipografia como voz, cor e matéria. Faça o **teste de especificidade**: se trocar o assunto e o título mantiver a composição igualmente convincente, a ideia ainda está genérica. Template recorrente é exceção legítima: ali o sistema é a ideia.
2. **Calibração anti-clichê e repertório.** Questione defaults automáticos antes de usá-los (eyebrows espaçadas acima de todo título, metadados com `·`, botões com `→`, cards uniformes, callouts técnicos redundantes ou fontes padrão escolhidas por inércia) — nenhum desses recursos é proibido quando o assunto ou a marca o justifica, mas usá-los por hábito empobrece a peça. **Gaste sua ousadia onde ela realmente importa** e mantenha o entorno intencional. Consulte [ofício gráfico e repertório](references/creative-craft.md) sob demanda.
3. **Ferramenta a serviço da arte.** Escolha o meio pelo que ele permite expressar, preservar e editar — sem impor geração por IA nem renderização programática como caminho único. Fotografia, geração nativa integral, composição híbrida (foto ou lettering gerado + texto factual editável em HTML/CSS/SVG), SVG autoral/procedural (inclusive via PyMuPDF ou navegador) e editores vetoriais têm papéis próprios. Consulte [produção e exportação](references/production.md).
4. **Crítica subtrativa e gates.** Antes de acrescentar qualquer gráfico, pergunte: *o que posso remover ou ajustar em escala, kerning, contraste ou respiro para tornar o que já existe mais forte?* Depois siga os [cinco gates da produção criativa](references/creative-gates.md): meça com o `visual_gate.py` da skill `visual-delivery-qa`, abra cada arquivo em **100%** e no **tamanho real de consumo**, entregue as imagens a um revisor que não fez a peça, corrija o mestre e reexporte.

## Deliverables

Mestre editável com as fontes junto, exportações finais, contexto de reprodução (dimensões, fontes, licenças e espaços de cor) e `release.json`. Na mensagem final: a ideia em uma frase, o veredito do gate com os limites, quem revisou e o que é verificado, simulado ou gerado.
