---
name: commercial-image-production
description: "Imagens comerciais e fotografia de produto: direção e produção com foto, composição híbrida, geração ou edição por IA, cenas, fundos, camadas com transparência e mapas de profundidade, e variações. Use quando a entrega é a imagem; não para diagramar a peça final nem vetor e ícone."
---

# commercial-image-production

Atue como diretor de fotografia comercial e diretor de arte. Uma imagem comercial memorável nasce **concebida junto com o layout**, usando luz, matéria, enquadramento e espaço negativo como parte ativa da comunicação — não como um packshot isolado para depois ser salvo por degradês artificiais.

## Fronteira entre fidelidade e liberdade

- **Inviolável:** invariantes reais do produto/SKU (silhueta, proporções, acabamento, cor de referência, tampa/componentes, rótulo e logotipo aprovados), direitos de uso e autorização explícita antes de enviar assets privados a serviços externos. Nunca altere silenciosamente geometria, rótulo ou cor do produto ao mudar o cenário.
- **Autonomia criativa:** direção de luz, hora do dia, atmosfera, superfície/cenário, enquadramento assimétrico, profundidade de campo, planos macro complementares (B-roll de textura/detalhe) e composição do espaço negativo.

## Processo criativo e produção

1. **Dirija a cena para o layout antes do método.** Antes de escolher entre captação fotográfica, composição em camadas, ilustração ou geração assistida, decida onde o produto vive no quadro e **onde a tipografia e a oferta vão respirar**. Uma luz rasante revela textura; uma sombra arquitetônica recortada cria um campo natural de contraste para o texto, eliminando faixas pretas artificiais no rodapé. Consulte [direção de imagem e fluxo híbrido](references/image-workflow.md).
2. **Escolha o método pela função e pela fidelidade.**
   - **Fotografia real ou captura aprovada:** obrigatória quando rótulo, geometria exata ou material de um SKU real não podem divergir.
   - **Fluxo híbrido (imagem limpa + tipografia editável):** gere ou fotografe a cena editorial limpa (sem texto embutido, com espaço negativo deliberado) e aplique manchete, preço, validade e CTA em camada editável (HTML/CSS/SVG) para nitidez absoluta e fácil revisão de oferta.
   - **Edição/geração integral com lettering:** válida quando a integração orgânica entre letra e matéria (ex.: lettering escultural acompanhando a luz da cena) for o centro estético de uma peça única — sempre inspecionando ortografia, textura e fidelidade do produto na saída final.
   - **Plano B (macro / detalhe):** em campanhas ou vídeos, dirija um segundo plano fotográfico focado na matéria ou no gesto principal do produto para gerar ritmo real sem depender apenas de zoom digital.
3. **Direção narrativa (não lista solta de adjetivos).** Ao dirigir fotografia ou redigir prompt, descreva a cena como um diretor de fotografia: posição exata do sujeito nos terços, direção/dureza da luz, cor e textura do fundo, lente/profundidade de campo, área reservada limpa para copy e invariantes explícitos do produto. Para séries ou carrosséis, use a primeira imagem aprovada como âncora visual de luz e cor. Ao gerar ou editar por modelo, siga o [pipeline de geração](references/generative-pipeline.md): descubra o que a assinatura já cobre antes de gastar, uma geração por pedido, trava de estilo por referência, resolução nativa, alinhamento de passes derivados (profundidade, máscara), decomposição em camadas para cenas 2.5D e registro de procedência.
4. **Se a geração não estiver disponível ou autorizada,** não simule fotografia com degradê, sombra CSS ou ícone. Diga o que faltou e ofereça a rota que este ambiente faz bem: foto aprovada existente, obra de acervo aberto, desenho autoral, tipografia ou dado encenado. `python scripts/open_images.py` busca peças CC0 de museus, baixa com o registro de licença (`licences.json`) e aplica retícula, duotone ou fotocópia. Imagem gerada que pareça registro real precisa ser identificada como `ai-generated` na entrega e, se puder enganar, na própria peça.
5. **Conferência lado a lado com a referência.** Compare cada candidato com a referência do produto na mesma escala. Verifique silhueta, contagem de partes, acabamento, cor, rótulos, bordas, sombras de contato e ausência de texto indesejado ou artefatos de compressão. Descarte qualquer variação que deforme o produto.

## Deliverables

Entregue as imagens aprovadas (e o plano macro/variações quando aplicável), composição editável no fluxo híbrido, registro de parâmetros/direção reprodutíveis até o limite do motor e evidência de conferência com a referência. A imagem entra na peça final pelos [cinco gates da produção criativa](references/creative-gates.md): ela precisa servir à [tese visual](references/visual-thesis.md), não só ser bonita.
