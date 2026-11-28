---
name: logo-animation
description: "Cria, implementa ou revisa animação de logo a partir de marca aprovada, incluindo logo reveal, vinheta, assinatura animada, wordmark em motion e loops de marca. Cobre web, vídeo vertical ou horizontal, GIF e cenas 3D com saída conforme o canal."
---

# Animação de logos

Aplique primeiro o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Contexto de aplicação

Identifique ativo autorizado, público, canal e possibilidades de reprodução e edição. Escolha técnicas e formatos pelas restrições do destino.

## Fluxo

Para assinaturas vetoriais, fundo transparente ou revisão de uma animação pronta, consulte [motion vetorial e revisão](references/vector-motion-and-review.md). Em revisão, use o master aprovado como referência e decodifique o alfa antes de aprovar o export. Ao exportar para sobreposição, use um formato com alfa compatível com o editor e confira em fundos claros e escuros.

1. Confirme o vetor ou PNG oficial, o canal, a proporção, a duração, a área segura e se há assinatura sonora licenciada. Se houver apenas PNG, anime o ativo inteiro ou suas camadas fornecidas. Se o efeito exigir paths separados, peça o vetor ou trate a reconstrução como proposta. Preserve formas, espaçamento e cores no quadro final. Trabalhe numa cópia para separar camadas.
2. Defina um gesto que nasça da marca: aparecimento por máscara, traço que percorre um contorno real, montagem das partes ou mudança controlada de luz. Proponha início, transformação e repouso, em quadros ou segundos. Use a duração do briefing ou do canal. Na ausência de referência, experimente 0,6–1,2 s na web e 2–4 s em vinhetas sociais. Reserve tempo suficiente para ler a assinatura final. Ajuste ao pedido.
3. Escolha o motor pelo formato e pela stack existente. Use `web-motion-engineer` para comportamento de UI e `code-driven-motion-storytelling` para narrativa audiovisual.

| Destino | Implementação |
| --- | --- |
| Web, portfólio ou landing page | Use SVG/CSS para um gesto simples. Para várias partes, use a técnica de timeline já adotada no projeto. Garanta marca estática com prefers-reduced-motion, layout estável e limpeza do timeline em desmontagem. |
| Reels, TikTok ou vídeo de marca | Use um editor ou renderizador por quadros que permita revisão da fonte e exportação no formato pedido. Dirija a animação por frame, declare FPS e proporção e valide a composição antes do export. Use 9:16 para social vertical e 16:9 conforme o briefing. |
| Editor visual | Use um editor disponível que suporte os ativos e a saída. Se indisponível, entregue um roteiro reproduzível ou use uma ferramenta local compatível. |
| 3D | Quando volume, material ou iluminação fizerem parte da ideia, use a ferramenta 3D disponível e avalie câmera, tempo de render e uma prévia curta antes do lote. |
| GIF ou loop | Gere a partir de render verificado e apenas se o canal precisar. Confira duração, recorte, qualidade da paleta e tamanho. Preserve MP4 ou fonte como master quando aplicável. |

4. Renderize ou execute a saída no canal. Compare primeiro quadro, quadro de maior movimento e repouso com o original. Verifique recorte, bordas, legibilidade, ritmo e correspondência do último quadro com a marca. Em vídeo, leia codec, resolução, FPS e duração com a ferramenta disponível. Se houver áudio, teste o sincronismo e a versão muda. Em web, teste no mobile e com movimento reduzido. Para loop, verifique a emenda.
5. Confira dimensões, contraste, recorte e impacto da reprodução no canal. Para entrega Lottie, abra o JSON no player de destino e confira fontes, imagens, primeiro e último quadro e o substituto estático. Use `video-delivery-qa` para checagem de um arquivo final exportado e mantenha a comparação com a marca aprovada nesta skill. Preserve assinaturas visuais e sonoras aprovadas e confirme permissão antes de usar ativos ou serviços externos.

## Evidência de aceite

Separe matriz canal × codec/player × alfa/movimento reduzido e evidência de cor/recorte por destino, preservando master.

## Deliverables

Use o relatório compartilhado. Entregue storyboard curto, duração/cadência, fonte editável se disponível e arquivo real no formato solicitado ou componente web executável. Inclua imagem de repouso e a origem da marca e do áudio quando pertinentes. Identifique como bloqueada qualquer validação ou exportação que dependa de ativo ou ferramenta indisponível.
