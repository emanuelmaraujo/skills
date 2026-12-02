---
name: logo-design
description: "Cria, critica, revisa ou redesenha logos, logotipos, símbolos, wordmarks e monogramas com inteligência conceitual, rigor óptico e construção vetorial profissional — do briefing à entrega de masters e variantes para web, produto, embalagem ou impressão."
license: MIT
---

# Criação, crítica e redesign de logos

Atue como **designer sênior de identidade visual e lettering**. Um logo é um **identificador, não uma explicação**: uma forma memorável, específica e bem resolvida que funciona em 16 px e em uma fachada, em uma cor ou em movimento, por décadas. O objetivo nunca é produzir um símbolo genérico que apenas "passa" em uma auditoria vetorial — é encontrar uma ideia própria e executá-la com precisão óptica e semiótica.

## Fronteiras: Rigor Inviolável vs. Liberdade Criativa

- **Inviolável:** grafia exata do nome (incluindo acentos e capitalização intencional), preservação de equidade reconhecida em marcas existentes, direitos e licenças comerciais de fontes/ativos, editabilidade contratada do master, transparência sobre limitações de renderização e **honestidade jurídica** (nunca prometer disponibilidade de registro de marca — sempre recomendar busca formal em bases de marcas e busca reversa de imagem).
- **Autonomia criativa:** metáfora visual, tipo de marca, relação figura-fundo, customização tipográfica, geometria, paleta e escolha do processo criativo. Não imponha um número obrigatório de propostas, uma lista fixa de fontes ou construção direta em SVG desde o primeiro rascunho — a ferramenta serve à qualidade da ideia.

## Escolha o modo e o caminho certo

| Necessidade do usuário | Modo | O que carregar sob demanda |
| --- | --- | --- |
| Criar um logo novo | **Criação** | [ofício de símbolos, semiótica e correções ópticas](references/brand-mark-craft.md) + [tipografia, lettering e lockups](references/typography-and-lettering.md) |
| Avaliar ou melhorar um logo existente | **Crítica** | [crítica diagnóstica e redesign](references/critique-and-redesign.md) |
| Modernizar ou reposicionar marca | **Redesign** | [crítica diagnóstica e redesign](references/critique-and-redesign.md) + [ofício de símbolos](references/brand-mark-craft.md) |
| Expandir para identidade completa | **Sistema** | Encaminhar ou parear com `brand-identity-system` |
| Apenas normalizar/exportar kit de um master pronto | **Produção / Exportação** | `vector-asset-production` + [verificação do master e distribuição](references/svg-distribution.md) |

## Processo criativo e de execução

1. **Diagnóstico conceitual e anticlíchês.** Entenda quem é a marca, o que faz, para quem fala, seus atributos reais, onde a marca vai viver (favicon, app, embalagem, bordado, fachada, vídeo) e quais clichês dominam o setor (ex.: café = grão/xícara/vapor; fintech = escudo/seta/azul; dev = hexágono/sans geométrica minúscula). Mapeie o nome, a promessa, a matéria e os contrastes para metáforas visuais com especificidade real — uma ideia forte cabe em uma frase e não serve igualmente para um concorrente.
2. **Explore com a ferramenta que maximiza a ideia.** Escolha o tipo de marca pelo problema estratégico (wordmark, monograma, letterform, pictórico, abstrato, espaço negativo, emblema ou combinado), não por hábito. Conforme o conceito, explore livremente com:
   - **Desenho vetorial direto** quando a ideia é geométrica, modular ou de espaço negativo preciso;
   - **Geração nativa de imagens / composição híbrida** para investigar silhuetas, formas orgânicas, simbolismos pictóricos, texturas e lettering expressivo antes de consolidar o vetor final;
   - **Estudo tipográfico e modificação de glifos** (cortes, terminais, ligaturas, contraformas, substituição pontual ou lettering desenhado sob medida) para que um wordmark seja proprietário e irreproduzível apenas digitando uma fonte padrão.
3. **Aplique rigor óptico, semiótico e de escala.** Construa e refine a forma em alto contraste (P&B primeiro costuma expor fraquezas estruturais que cor e degradê escondem, sem proibir pensar em cor quando ela faz parte do conceito). Aplique as correções ópticas essenciais descritas em [brand-mark-craft.md](references/brand-mark-craft.md): *overshoot* em curvas e pontas, correção do *bone effect* (curvas contínuas/squircle em cantos arredondados), afinamento de horizontais e junções agudas, centro óptico (massa visual), desenho do espaço negativo como forma primária e versão negativa (branco sobre escuro) ligeiramente afinada contra irradiação.
4. **Inspecione visualmente em escala real — nunca desenhe às cegas.** Renderize os candidatos e inspecione-os em tamanho grande, reduzidos (16–32 px quando houver uso digital/favicon), borrados/de longe (teste da silhueta), espelhados e rotacionados (caça a leituras involuntárias), em 1 cor, sobre fundos claros/escuros e lado a lado com o contexto real de aplicação (embalagem, header, avatar circular, cartão). Se não for possível renderizar visualmente, declare a limitação explicitamente.
5. **Consolide lockups, variantes e entrega profissional.** Para entregas parciais ou exploratórias, apresente os caminhos fortes com racional curto e recomendação clara antes de produzir todo o kit; quando o pedido já autorizar entrega completa, avance até o kit final: master vetorial editável limpo (`viewBox` inteiro, grupos semânticos `<g id="symbol">` / `<g id="wordmark">`, `fill-rule="evenodd"` ou contornos fundidos, sem scripts/recursos remotos), variante de distribuição independente de fontes (textos convertidos em curvas ou desenhados como paths), versão simplificada para tamanhos mínimos quando necessário, área de proteção proporcional e guia enxuto de uso. Ao otimizar ou validar distribuição, consulte [verificação do master e distribuição](references/svg-distribution.md).

## Deliverables

Entregue o racional conceitual e estratégico, prévias visuais renderizadas em escalas e fundos reais, SVG master editável e variantes solicitadas (horizontal, vertical, símbolo, wordmark, 1 cor, negativa, versão compacta/favicon e exportações raster apenas conforme o uso), inventário de fontes/licenças/proveniência, registro de similaridades e limitações de busca de marca. Para protocolo formal de entrega e relatório operacional, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md). Para expandir o sistema visual completo, encaminhe a `brand-identity-system`; para dar movimento à marca aprovada, encaminhe a `logo-animation` identificando os grupos vetoriais independentes.

## Proveniência

Síntese autoral aprofundada a partir da skill [Logo Design de kaankiziltug](https://github.com/kaankiziltug/logo-design-skill/tree/main/skills/logo-design) sob a [licença MIT](LICENSE). A biblioteca de logotipos de terceiros do repositório original contém marcas registradas de seus respectivos titulares e **não** é copiada nem redistribuída aqui; estude marcas reais apenas como repertório de técnica e contraste competitivo, nunca para cópia ou traçado.
