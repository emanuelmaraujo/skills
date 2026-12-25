---
name: executive-presentation-design
description: "Apresentações, slides e decks .pptx (executivo, comercial, pitch, aula). Abra antes de começar um deck: traz a ferramenta que monta e mostra os slides. Não para relatório Word/PDF nem peça social."
---

# executive-presentation-design

Um deck vence quando os títulos sozinhos contam a história e cada slide **mostra** a sua prova. Slide de tabela atrás de slide de tabela é documento: ao vivo, uma coisa por slide; o detalhe vai para as notas ou para a versão de leitura.

**Antes de criar, veja o gosto de quem pediu.** `python ../social-content-production/scripts/creative_memory.py recall --purpose desejo --format deck --brand "Marca" --sheet memoria.jpg` traz peças parecidas que a pessoa aprovou e recusou (`--purpose`: desejo, oferta, convite, ideia, marca ou software). Abra somente a imagem indicada por `open_this_image_first` nesta resposta. Confira o que foi avaliado (`judged`): aprovar a foto não aprova a peça. Use a razão da recusa sem copiar a vencedora. Sem resultado, siga.

1. **Quem decide muda o argumento, não o número de slides.** Só o que os fatos sustentam; o que falta vira pergunta ao apresentador, nunca número inventado.
   - *Dono de negócio pequeno:* uma cena da rotina dele, as opções de verdade (inclusive continuar como está), a conta com os números dele, dois ou três recursos funcionando, preço, como sair e um passo com data.
   - *Grupo de empresa maior:* o problema que as áreas dividem, o custo de não mudar com a premissa à vista, critérios de escolha e onde a alternativa ganha, risco e integração, piloto com condição de seguir ou parar, e uma página que quem defende a ideia possa encaminhar.
   - *Investidor* é outro deck: não venda produto com ele.
   A objeção mais forte aparece no deck antes que alguém a diga.
2. **Títulos.** Frases que afirmam a conclusão, na ordem em que convencem. Respeite máximo de slides, idioma e notas pedidos.
3. **Um mundo visual do assunto**, não um template: paleta, letra e um motivo tirados dele. Três a cinco imagens do mesmo lugar, com o vão do texto previsto. `python ../commercial-image-production/scripts/imagine.py shot --out img/x.png --shape landscape --prompt "..."` gera foto ou ilustração (1 a 2 min: peça em segundo plano e adiante o layout). `open_images.py`, na mesma pasta, busca acervo livre com licença. Dado vira gráfico nativo com a série decisiva em destaque e fonte no rodapé.
4. **Construa** com `python scripts/deck.py --help`: compõe em HTML e entrega `.pptx` nativo, editável, com notas. `new PASTA` lista estruturas para desmontar, se ajudarem.
5. **Olhe** todos os slides que o `build` desenha. Corrija no máximo três coisas além do que ele reprovar. Quem fez a peça já não vê o erro dela. Se houver imagem gerada ou cena desenhada, e você puder abrir um subagente, peça uma leitura às cegas, uma vez só, com este texto e o caminho do arquivo: "Abra só estas imagens, sem ler mais nada. Escreva o que acontece em cada uma: cada objeto importante, onde está, para onde aponta, no que toca, se funcionaria de verdade; depois, o que a peça quer que se entenda e se faça. Só então leia o pedido e os fatos em [caminho] e compare. Dê no máximo três correções, a mais grave primeiro: o defeito que se vê, onde, a menor mudança que o cura. Se nada for grave, diga isso." Defeito grave se conserta na peça (gere só aquela imagem de novo, mude só aquele trecho); não se justifica nem se manda a outro parecer. Diga que falta conferir no PowerPoint.

Se uma ilustração se repete, veja os slides exportados lado a lado. Siga a silhueta da base ao topo em cada fundo. Confira onde ela encosta, o que cobre e se alguma parte desaparece. Ao corrigir, reveja a sequência inteira.

Na exportação, leia o último slide em tamanho de apresentação. Confira preço, prazo e próximo passo sobre o fundo local de cada faixa. Mantenha número e unidade juntos. Se a cor do painel mudou, confira também as legendas que herdaram a cor anterior.

## Entrega

Marca aprovada, produto real e direitos de uso não mudam. Só entra o que está na fonte: preço, data, condição e nome, literais. Nada inventado. Se falta um dado ou duas fontes se contradizem, produza o resto com esse valor marcado como pendente e pergunte uma vez. Cena gerada que pareça registro real é identificada. Texto e tabela nunca viram imagem; nada abaixo de 12 pt. Em template existente, preserve os layouts e apague os espaços de exemplo que sobrarem. Para estrutura da narrativa e detalhes do arquivo, [guia de slides](references/slide-narrative-and-visual-craft.md), só se precisar.
