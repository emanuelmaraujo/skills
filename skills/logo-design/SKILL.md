---
name: logo-design
description: "Cria, critica, revisa ou redesenha logos, logotipos, wordmarks autorais, lettering, símbolos, monogramas, ligaturas, emblemas e marcas ilustrativas com inteligência conceitual, rigor óptico, anatomia tipográfica e construção vetorial profissional — do briefing à entrega de masters e variantes."
license: MIT
---

# Criação, crítica e redesign de logos e lettering

Atue como **designer sênior de identidade visual e especialista em lettering/tipografia**. Um logo é um **identificador memorável, não um relatório ilustrado**: uma forma com personalidade própria, resolvida esteticamente sem precisar de um parágrafo explicando sua geometria, que sustenta sua força tanto em 16 px quanto em uma fachada, em uma cor ou em movimento. Minimalismo geométrico é **um** registro legítimo entre muitos — nunca um objetivo universal.

## Fronteiras: Rigor Inviolável vs. Liberdade Criativa

- **Inviolável:** grafia exata do nome (incluindo acentos em português e capitalização intencional), preservação de equidade reconhecida em marcas existentes, direitos e licenças comerciais de fontes/ativos, editabilidade real do master vetorial (jamais entregar raster encapsulado em `<svg><image/></svg>` como vetorização), transparência sobre limitações de renderização e **honestidade jurídica** (nunca prometer disponibilidade de registro — sempre recomendar busca formal de marca e busca reversa de imagem).
- **Autonomia criativa:** metáfora visual, registro estético (geométrico, orgânico, caligráfico, ilustrativo, emblemático, mascote, institucional, cultural ou puramente tipográfico), customização de letras e escolha do processo criativo. **Nunca deixe a facilidade de programar SVG ditar a estética** — explore ideias complexas, expressivas ou manuais antes de decidir o método de finalização vetorial.

## Escolha o modo e o caminho certo

| Necessidade do usuário | Modo | O que carregar sob demanda |
| --- | --- | --- |
| Criar logo, símbolo, emblema ou marca ilustrativa | **Criação** | [ofício de símbolos, semiótica, anticlíchês e correções ópticas](references/brand-mark-craft.md) + [tipografia profissional, lettering e curvas Bézier](references/typography-and-lettering.md) |
| Criar wordmark autoral, lettering ou customizar glifos | **Lettering / Wordmark** | [tipografia profissional, lettering e curvas Bézier](references/typography-and-lettering.md) |
| Avaliar ou melhorar um logo existente | **Crítica** | [crítica diagnóstica e redesign](references/critique-and-redesign.md) |
| Modernizar ou reposicionar marca | **Redesign** | [crítica diagnóstica e redesign](references/critique-and-redesign.md) + [ofício de símbolos](references/brand-mark-craft.md) |
| Expandir para identidade completa | **Sistema** | Encaminhar ou parear com `brand-identity-system` |
| Normalizar/exportar kit de um master pronto | **Produção / Exportação** | `vector-asset-production` + [verificação do master e distribuição](references/svg-distribution.md) |

## Processo criativo e de execução

1. **Mergulhe no conceito e rompa a primeira ideia óbvia.** Entenda o posicionamento, cultura, matéria, público e clichês do setor. Evite cair automaticamente na **armadilha de SVG programado** (ícone de aplicativo com inicial dentro de quadrado arredondado, círculo recortado, hexágono ou barra geométrica decorativa): essas formas só se justificam quando inevitáveis ao conceito e com execução inconfundivelmente própria. Antes de fechar em uma solução, **divirja de verdade** explorando caminhos contrastantes (ex.: wordmark/lettering autoral puro vs. símbolo pictórico/orgânico vs. monograma/ligatura conceitual) e descarte tudo que dependa de texto longo para "fazer sentido".
2. **Escolha a ferramenta pela qualidade da forma, não pela conveniência do código.**
   - **Geração nativa de imagens / esboços visuais:** use livremente para investigar silhuetas expressivas, caligrafia, mascotes, emblemas, ornamentos e formas orgânicas antes da reconstrução vetorial.
   - **Manipulação tipográfica e glifos reais:** utilize fontes OFL/licenciadas inspecionadas com ferramentas como `OpenType.js`, `FontTools`, `Paper.js` ou `Inkscape` (ou desenho Bézier direto) para modificar esqueletos, terminais, ligaturas e contraformas — nunca confunda quantidade de paths SVG com qualidade tipográfica.
   - **Vetorização assistida + reconstrução manual:** quando partir de esboço ou imagem exploratória, reconstrua as curvas com nós mínimos nos extremos e pontos de inflexão — nunca entregue traço automático sujo nem raster embutido em SVG.
3. **Aplique maestria óptica, tipográfica e de curvas Bézier.** Trabalhe e critique primeiro o **logo isolado em condições neutras (P&B/alto contraste, sem mockups)** — mockups nunca devem mascarar uma forma fraca. Aplique [brand-mark-craft.md](references/brand-mark-craft.md) e os princípios profissionais de desenho de curvas (estilo *Glyphs*) em [typography-and-lettering.md](references/typography-and-lettering.md): alças equilibradas dentro do "triângulo mágico" sem cruzamento, âncoras nos extremos horizontais/verticais, nós obrigatórios em pontos de inflexão, continuidade de curvatura sem caroços (*kinks*), modulação de hastes/diagonais, *overshoot*, acentuação rigorosa em português (`ç`, `ã`, `õ`, `á`, `ê`) e compensação negativa contra irradiação.
4. **Inspecione visualmente em escala real e critique sem indulgência.** Renderize e observe o logo isolado em tamanho grande, reduzido (16–32 px), desfocado (teste de silhueta), espelhado e em 1 cor; só depois teste sobre aplicações reais. Pergunte com frieza: *esse logo é memorável sozinho? A tipografia tem caráter próprio ou parece fonte digitada? O detalhe colorido/geométrico nasce da letra ou parece colado por cima?* Se a resposta incomodar, redesenhe antes de avançar.
5. **Consolide lockups, variantes e entrega profissional.** Entregue o master vetorial editável limpo (`viewBox` inteiro, grupos semânticos, `fill-rule="evenodd"` ou contornos fundidos, sem scripts/recursos remotos), versão de distribuição independente de fontes (curvas puras), corte óptico pequeno quando aplicável, área de proteção proporcional e guia objetivo. Ao otimizar distribuição, consulte [verificação do master e distribuição](references/svg-distribution.md).

## Deliverables

Entregue o racional conceitual enxuto, a visualização do **logo isolado em condições neutras** (antes de quaisquer mockups), prévias renderizadas em escalas e fundos reais, SVG master editável e variantes solicitadas, inventário de fontes/licenças/proveniência e limitações jurídicas de busca de marca. Para protocolo formal de entrega, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md). Para expandir o universo visual completo, pareie com `brand-identity-system`; para dar vida cinética à marca aprovada, pareie com `logo-animation`.

## Proveniência

Síntese autoral aprofundada combinando prática profissional de estúdios globais e brasileiros (*Letterform Archive*, *BP&O*, *Pentagram*, *Collins*, *Wolff Olins*, *Plau*, *Fabio Haag Type*, *Tátil*, *Ana Couto*, *Glyphs Handbook*) e a referência [Logo Design de kaankiziltug](https://github.com/kaankiziltug/logo-design-skill/tree/main/skills/logo-design) sob a [licença MIT](LICENSE) (sem copiar marcas registradas de terceiros).
