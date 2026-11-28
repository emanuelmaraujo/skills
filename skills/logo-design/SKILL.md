---
name: logo-design
description: "Cria, revisa ou redesenha logos, logotipos, símbolos e monogramas, do briefing a variantes vetoriais. Ativa para conceitos de marca, ajustes de wordmark, lockups, avatares, favicons e kits de logo para web, redes sociais, embalagem ou impressão."
license: MIT
---

# Criação de logos

Aplique primeiro o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Contexto de aplicação

Identifique público, aplicações, escala, contraste e ativos da marca. Use as restrições de produção para decidir quais variantes precisam existir.

## Fluxo

1. Defina nome escrito, oferta, público, três atributos, concorrentes, aplicações críticas e restrições. Para marca existente, solicite ou localize o vetor aprovado e o manual no projeto ou kit da marca. Use o Adobe Express quando o kit correto estiver de fato disponível. Confirme a proveniência da paleta, tipografia e símbolo. Se o kit estiver indisponível, explicite a lacuna e trate qualquer nova proposta como rascunho.
2. Escolha o modo: criação, revisão, redesenho ou exportação. Para revisar, encontre a menor mudança que resolve o problema e preserve o reconhecimento. Para exportar, parta do master e pule a fase de conceito.
3. Em criação, mapeie oferta, promessa e atributos para metáforas visuais. Compare concorrentes para identificar clichês e semelhanças. Gere ideias curtas em pelo menos dois tipos de marca. Desenvolva até três rotas distintas em preto e branco, como wordmark, símbolo combinado e monograma. Compare clareza, distinção, pertinência e leitura. Use imagem gerada para explorar conceitos quando fizer sentido e construa ou refine a geometria final em vetor editável.
4. Renderize e inspecione os SVGs. Revise curvas, junções, espaços internos, alinhamento óptico e leitura das letras. Veja o símbolo a 16 e 32 px quando houver uso como favicon ou ícone. Teste a assinatura no tamanho real de uso, em fundos claros e escuros e em uma cor. Compare com concorrentes lado a lado sem reaproveitar suas formas.
5. Mostre os conceitos lado a lado e recomende um com base nas aplicações. Quando a tarefa for exploração, aguarde a escolha antes de finalizar. Quando o pedido já autorizar uma entrega completa, avance com a direção escolhida ou com a hipótese declarada. Para normalizar um kit vetorial que já tem direção aprovada, use `vector-asset-production`.
6. Produza as variantes solicitadas com área de proteção, tamanho mínimo verificado e cores do projeto. Preserve um master editável e faça a versão de distribuição independente de fontes externas. SVGs finais devem ter viewBox válido, transparência quando aplicável e geometria sem scripts ou recursos remotos. Confirme licença de fontes e registre similaridades que mereçam revisão, sem prometer disponibilidade de registro. Se normalizar, otimizar ou converter o SVG, aplique a [verificação do master e da distribuição](references/svg-distribution.md).

## Aplicações típicas

| Projeto | Provas prioritárias |
| --- | --- |
| Identidade profissional | Logo aprovado do kit da marca, navegação do portfólio em mobile, favicon e contraste sobre a paleta oficial. A estética do portfólio pode orientar a apresentação sem alterar o símbolo. |
| Marca com comunidades ou subprodutos | Avatar recortado em círculo, identificação entre grupos e leitura sobre fundos claros e escuros. Preserve a lógica das variantes aprovadas da marca e de suas frentes. |
| Marca de produto físico | Assinaturas de linha e monograma em área pequena, placa física e versão monocromática. Use especificações do fornecedor para impressão ou gravação. |
| Alimentação e varejo | Leitura no cardápio, avatar circular, selo e assinatura sobre fundos da marca. Faça prova no tamanho físico quando houver impressão. |

## Evidência de aceite

Defina grade de decisão de variantes e validação de glifos, direitos e independente de fonte apenas no formato que exige.

## Deliverables

Use o relatório compartilhado. Prévia visual e rationale em português, SVG master e variantes contratadas. Exporte PNG transparente, favicon ou PDF apenas conforme o uso. Registre origem dos ativos, resultados observados, lacunas e limitações de renderização. Para animar uma marca aprovada, encaminhe à skill `logo-animation` e informe quais grupos do SVG podem mover de forma independente.

## Proveniência

Adaptação da skill [Logo Design de kaankiziltug](https://github.com/kaankiziltug/logo-design-skill/tree/main/skills/logo-design) sob a [licença MIT](LICENSE). O fluxo é autocontido. A biblioteca de logotipos, os scripts e os templates do upstream podem ser consultados na origem conforme a necessidade e a licença aplicável.
