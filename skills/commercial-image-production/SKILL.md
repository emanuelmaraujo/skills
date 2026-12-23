---
name: commercial-image-production
description: "Fotografia de produto, cena, ilustração e textura como imagem pronta, criadas ou editadas. Abra antes de dizer que não há foto: traz gerador de imagem e busca em acervo aberto. Não para diagramar a peça final nem vetor."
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
3. **Direção narrativa (não lista solta de adjetivos).** Ao dirigir fotografia ou redigir prompt, descreva a cena como um diretor de fotografia: posição exata do sujeito nos terços, direção/dureza da luz, cor e textura do fundo, lente/profundidade de campo, área reservada limpa para copy e invariantes explícitos do produto. Para séries ou carrosséis, use a primeira imagem aprovada como âncora visual de luz e cor.
4. **Antes de dizer que não há gerador, rode `python scripts/imagine.py check`.** Sem gerador, sem cota ou sem autorização, não simule foto com degradê, sombra CSS ou ícone: diga e use foto aprovada, desenho autoral, tipografia, dado encenado ou acervo aberto. `python scripts/open_images.py` busca peças CC0 de museus com a licença, recorta gravura como tesoura (`cut`) e aplica retícula ou duotone (`treat`). Imagem gerada que pareça registro real precisa ser identificada como `ai-generated` na entrega e, se puder enganar, na própria peça.
5. **Conferência da cena e do produto.** Primeiro a cena: diga em voz alta quem faz o quê, virado para onde, e se aquilo funcionaria de verdade (plateia olha para a tela, mão segura o cabo, sombra segue a luz). Gerador erra isso com frequência e a beleza da luz esconde; escreva a direção de cada coisa no pedido e gere de novo se falhar. Depois compare cada candidato com a referência do produto na mesma escala. Verifique silhueta, contagem de partes, acabamento, cor, rótulos, bordas, sombras de contato e ausência de texto indesejado ou artefatos de compressão. Descarte qualquer variação que deforme o produto.

## Deliverables

Entregue as imagens aprovadas (e o plano macro/variações quando aplicável), composição editável no fluxo híbrido, registro de parâmetros/direção reprodutíveis até o limite do motor e evidência de conferência com a referência. A imagem entra na peça final pelos [cinco gates da produção criativa](references/creative-gates.md): ela precisa servir à [tese visual](references/visual-thesis.md), não só ser bonita.
