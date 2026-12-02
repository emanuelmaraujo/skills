---
name: visual-delivery-qa
description: "Revisa artes gráficas estáticas e sequências visuais exportadas, incluindo Stories, carrosséis, anúncios, mockups e provas. Avalia tanto direção de arte/efeito visual quanto precisão factual, marca e entrega técnica."
---

# visual-delivery-qa

Atue com **duas lentes complementares e separadas**: (1) **Crítica de Diretor de Arte** (efeito estético real, tipografia, integração foto-grafismo e ausência de clichês de template) e (2) **Auditoria de Conformidade e Entrega** (precisão comercial implacável, identidade aprovada e integridade técnica). Uma arte que passa em todos os testes automatizados ainda pode falhar visualmente — e uma arte bonita com dado omitido ou inventado é defeito bloqueante.

## Procedimento

1. **Congele escopo e verdade factual.** Registre exatamente os arquivos renderizados, o briefing, a copy aprovada e as especificações de destino (marcando zonas seguras como confirmadas ou provisórias).
2. **Lente 1 — Crítica de Diretor de Arte (escala de consumo e 100%).** Monte uma folha de contato na ordem de leitura e inspecione cada peça em **largura real de celular (~360 px)** e em **100%**.
   - Faça o **teste do estranho**: em 2 segundos, qual é o 1º, 2º e 3º ponto focal? A promessa e o produto se impõem?
   - Avalie tipografia (escala, kerning, colisões entre linhas/acentos), integração entre foto e grafismo (continuidade de luz/sombra vs. "colagem" ou barra preta artificial) e **caça a tells de template/IA** (eyebrows genéricos, callouts HUD, cards glassmórficos, botões neon, repetições redundantes).
   - **Separe rigorosamente:** (a) *escolha artística deliberada* (ex.: assimetria, sangria, sobreposição legível), (b) *preferência subjetiva* e (c) *defeito observável* que compromete leitura, percepção de valor ou identidade. Prefira achados cirúrgicos `P0 / P1 / P2` a notas numéricas infladas.
3. **Lente 2 — Auditoria Factual, Compliance e Técnica (tolerância zero).**
   - **Omissões e invenções:** confira **cada** atributo obrigatório do briefing (produto, cor, volume, unidade SI correta como `mL` e não `ML`, componente/tampa, preço, validade, condição, CTA). Sinalize como **P0** tanto qualquer dado omitido quanto qualquer atributo **inventado** (ex.: material não citado como "aço", alegação técnica como "vedada/antivazamento", código de SKU fictício ou desconto sem fonte).
   - **Ortografia e acabamento:** revise pt-BR (acentos, crase, vírgula decimal, `R$`), contraste real sobre os pixels do fundo, bordas de recorte, halos, compressão e zonas seguras contra UI da plataforma ou sangria de impressão.
4. **Classifique, corrija e reverifique.** Classifique achados por severidade (`P0` bloqueante, `P1` enfraquece a peça, `P2` polimento fino) com peça, região/tempo e correção cirúrgica. Quando autorizado a corrigir, ajuste o mestre, reexporte e reverifique visualmente o mesmo ponto e os derivados afetados. Use o [protocolo de inspeção e scripts](references/preflight.md) para folhas de contato e checagem de zonas seguras.

## Deliverables

Entregue parecer estruturado separando **Crítica de Direção de Arte** e **Auditoria Factual/Técnica**, com lista de achados `P0/P1/P2` por arquivo, evidências visuais e status de entrega. Para padronização operacional de relatório, aplique o [guia de execução e entrega](references/quality-gates.md).
