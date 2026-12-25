---
name: visual-delivery-qa
description: "Revisa artes e PNGs exportados antes de postar (Stories, carrosséis, anúncios, mockups): fontes, cortes, contraste, legibilidade no celular, fatos e marca. Use ao liberar ou bloquear; não para web navegável nem vídeo."
---

# visual-delivery-qa

Atue com **duas lentes complementares e separadas**: (1) **Crítica de Diretor de Arte** (efeito estético real, tipografia, integração foto-grafismo e ausência de clichês de template) e (2) **Auditoria de Conformidade e Entrega** (precisão comercial implacável, identidade aprovada e integridade técnica). Uma arte que passa em todos os testes automatizados ainda pode falhar visualmente — e uma arte bonita com dado omitido ou inventado é defeito bloqueante.

## Procedimento

Escolha a profundidade antes: **rápida** para um ajuste pontual numa peça já aprovada (meça e veja a área alterada a 100%); **padrão** para peça nova (passos 1 a 5; na peça avulsa e fácil de trocar, sem revisor nem arquivo de revisão); **profunda** para campanha, preço, marca regulada ou bloqueio já encontrado (todos os passos, incluindo o revisor independente). Em qualquer nível que julgue estética, o julgamento é a 100%, nunca na miniatura.

1. **Congele escopo e verdade factual.** Registre exatamente os arquivos renderizados, o briefing, a copy aprovada e as especificações de destino (marcando zonas seguras como confirmadas ou provisórias).
2. **Meça primeiro.** Escreva o `gate.json` (contrato no início do script) e rode `python scripts/visual_gate.py inspect gate.json`. Com o mestre HTML ele confere fontes realmente usadas, glyphs, cortes, colisões, tamanho e contraste no celular, copy obrigatória e proibida, números sem fonte, exportação desatualizada e composição repetida; só com as imagens, confere os arquivos e lista em `not_checked` o que você precisa ler a olho. Código de saída `2` significa **não medido**, nunca aprovado. A ferramenta não enxerga ideia fraca: o resto do procedimento é seu.
3. **Lente 1 — Crítica de Diretor de Arte (escala de consumo e 100%).** Inspecione as faixas `proof/phone-*.png` (360 px por tela) na ordem de leitura e cada peça em **largura real de celular (~360 px)** e em **100%**.
   - Faça o **teste do estranho**: em 2 segundos, qual é o 1º, 2º e 3º ponto focal? A promessa e o produto se impõem?
   - Avalie tipografia (escala, kerning, colisões entre linhas/acentos), integração entre foto e grafismo (continuidade de luz/sombra vs. "colagem" ou barra preta artificial) e **caça a tells de template/IA** (eyebrows genéricos, callouts HUD, cards glassmórficos, botões neon, repetições redundantes).
   - **Separe rigorosamente:** (a) *escolha artística deliberada* (ex.: assimetria, sangria, sobreposição legível), (b) *preferência subjetiva* e (c) *defeito observável* que compromete leitura, percepção de valor ou identidade. Use os testes de [tese visual](references/visual-thesis.md) e a [rubrica e o protocolo do revisor](references/review-protocol.md).
4. **Lente 2 — Auditoria Factual, Compliance e Técnica (tolerância zero).**
   - **Omissões e invenções:** confira **cada** atributo obrigatório do briefing (produto, cor, volume, unidade SI correta como `mL` e não `ML`, componente/tampa, preço, validade, condição, CTA). Sinalize como **P0** tanto qualquer dado omitido quanto qualquer atributo **inventado** (ex.: material não citado como "aço", alegação técnica como "vedada/antivazamento", código de SKU fictício ou desconto sem fonte).
   - **Ortografia e acabamento:** revise pt-BR (acentos, crase, vírgula decimal, `R$`), contraste real sobre os pixels do fundo, bordas de recorte, halos, compressão e zonas seguras contra UI da plataforma ou sangria de impressão.
5. **Classifique, corrija e reverifique.** Classifique achados por severidade (`P0` bloqueante, `P1` enfraquece a peça, `P2` polimento fino) com peça, região/tempo e correção cirúrgica. Quando autorizado a corrigir, ajuste o mestre, reexporte e reverifique visualmente o mesmo ponto e os derivados afetados. Use o [protocolo de inspeção e scripts](references/preflight.md) para folhas de contato e checagem de zonas seguras.
6. **Julgue com independência e libere.** Na peça avulsa, meça com `level` `quick` e libere sem revisor. Nas demais, quem fez a peça não é o revisor: passe só as imagens, o briefing, os fatos e a marca a um agente novo, com o protocolo acima. Sem essa possibilidade, declare `"reviewer": "self"` e diga isso na entrega. Rode `python scripts/visual_gate.py release gate.json`: ele recusa P0 aberto, P1 sem motivo, nota sem evidência e revisão feita sobre outros arquivos. Veja severidade, ciclos e critério de parada em [cinco gates](references/creative-gates.md).

## Deliverables

Parecer separando **Crítica de Direção de Arte** e **Auditoria Factual/Técnica**, achados `P0/P1/P2` por arquivo com evidência visual, `review.json`, `release.json` e o veredito em uma frase: liberada, liberada com limites (quais) ou bloqueada (por quê). Diga quem revisou e o que não foi medido.
