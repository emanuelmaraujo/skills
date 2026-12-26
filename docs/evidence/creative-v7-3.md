# V7.3 em teste • roteiro, assinatura e tempo de revisão

Experimentos locais separados do PR 50. A base de conteúdo dos ensaios é a V7.2. Os dados abaixo são observações com uma execução por condição e pedido. Os textos gerados não foram veiculados.

## Roteiro

Sonnet recebeu a skill de roteiro completa com ou sem um parágrafo adicional. Ele pedia substituir o produto por um concorrente genérico, recuperar um detalhe visual do início e respeitar a mecânica e a passagem de tempo. Quatro planos sem falas em 12 segundos, até 150 caracteres por plano. Dezesseis roteiros entregues no formato. Opus comparou os pares sem identificar a condição, com ordem invertida, priorizando fidelidade física, mecanismo, surpresa e execução. Dois julgamentos do mesmo par não são duas amostras.

| Produtos fictícios | Vitórias estáveis da candidata | Derrotas | Instáveis | Mediana de resposta da CLI, base → candidata |
|---|---:|---:|---:|---|
| Prumo, Vinco, Pingo, Íris | 4 | 0 | 0 | 5,12 → 14,24 s |
| Lado, Volta, Rastro, Nexo | 1 | 1 | 2 | 4,70 → 14,71 s |

A mochila Nexo ganhou ao mostrar um pássaro pousando em cima dela. O fotógrafo alcança a câmera pelo zíper lateral sem perturbar o pássaro. Em Volta, a ideia de desenroscar uma fita ao recolhê-la dividiu o juiz. A direção do movimento merece inspeção. O parágrafo inteiro ficou fora da skill. A versão experimental inclui uma conferência curta da física e da cartela, ainda sem nova comparação humana. Mesmo fornecedor para geração e julgamento, sem teste de ativação espontânea.

## Marca

Nos dois roteiros da tábua Lado, a assinatura virou outra marca. Em nova prova com Lado, Linha, Ponto e Margem, usamos o mesmo produto, duas condições e dois formatos. Um lembrete textual adicional para preservar a marca deixou passar uma troca em roteiro. O controle deixou passar um placeholder em anúncio. Cada condição falhou em um dos oito textos. Nenhum ganho demonstrado.

O verificador literal foi desenvolvido depois de observar essas falhas. Nas oito cartelas do segundo lote e nos dezesseis textos do ensaio de nomes, sinalizou os quatro erros conhecidos. Esse conjunto serviu para desenvolvimento. A verificação distingue “ao lado” de “Lado” e aceita caixa alta, mas não entende significado. Uma marca citada fora da assinatura pode mascarar um erro. Fornecer só o texto final relevante e inspecionar usos ambíguos. Os dois novos casos de execução têm verificadores ocultos de formato e assinatura. No primeiro ensaio sem ferramentas, Sonnet respondeu com tentativas de leitura em vez das peças. Com o briefing explicitamente incorporado à conversa, o anúncio passou nos três critérios iniciais e o roteiro nos dois. O roteiro ainda inventou um bico na tábua. Acrescentamos uma verificação restrita a esse erro observado e uma orientação sobre componentes sem confirmação. Essa checagem não é validação semântica geral. A execução autônoma no ambiente da tarefa e a avaliação humana ainda estão pendentes.

## Revisão de imagens

O detector de ampliação em visual_gate.py passou a calcular uma única máscara por imagem para os dois níveis de desfoque. No teste binário, uma janela sem pixels fortes é equivalente ao complemento do filtro de máximo. Comparação local em ordem alternada com a implementação anterior, um par por imagem, sob carga. Nas 14 páginas em DPR 2 de Fita e Sona, mediana de 1,745 s para 0,586 s por página. As 14 páginas, um fundo uniforme e uma ampliação sintética produziram exatamente os mesmos pares de intensidade e tamanho de célula. Não extrapolar para a revisão completa. O teste de bordas usa o filtro anterior como referência.

## Mostra cega de campanhas inéditas

Comparação em cinco pedidos fictícios. A base de cada SKILL.md foi extraída de a95d56cc4d77972a802e4504e02b67ca7c50d554 e conferida contra a instalação do checkout principal, com normalização de fim de linha. A candidata foi congelada antes da geração. A ordem das letras de cada par foi sorteada separadamente e guardada fora do pacote público. A comparação testa a orientação de escrita injetada no pedido e o resultado depois da produção. Não mede escolha espontânea de skills nem execução autônoma de toda a cadeia.

Sonnet 5.5 pela CLI local, sem ferramentas, duas sessões concorrentes, uma execução por condição e campanha. Para Breu, recebeu audiovisual-scriptwriting. Para Naco, Horto, Giro e Dentro, recebeu commercial-copywriting. Mesmo pedido, modelo e ativos de produção no par. Saídas em JSON, sem reescrita editorial. Na cartela de Breu o nome foi composto como logotipo separado da frase e a capitalização da frase ajustada. Os dois filmes foram dirigidos e programados no mesmo projeto de animação, com interpretação das ações, diferenças de tempo e efeitos sonoros próprios. As peças estáticas usam os mesmos recursos de fotografia gerada e diagramação por par, com ajuste automático de tamanho de letra. O anúncio Dentro usa o mesmo render original de cerâmica no Blender. Não é uma comparação entre motores 3D.

As dez saídas atenderam à estrutura, aos limites de caracteres definidos e à verificação de termos essenciais. Busca de termos não mede persuasão nem garante fidelidade de todas as afirmações. Mediana descritiva de tempo da CLI de 8,93 s na V7.2 e 16,61 s na candidata. Não há vantagem demonstrada em velocidade de geração. No detector de ampliação, 18 arquivos JPEG em ordem alternada por imagem, um par por arquivo. Todos os resultados numéricos idênticos, medianas de 1,346 s e 0,467 s por página. Essa diferença se refere apenas à rotina de análise de pixels.

Inspeção das páginas e recortes a DPR 2, 18 arquivos estáticos e dois PDFs de três páginas. Filmes de 288 quadros cada em 1920 × 1080 a 24 fps, inspeção de amostras em 15 instantes por filme e medição após codificação. Áudio estéreo 48 kHz, −16,8 LUFS integrados em ambos e picos verdadeiros abaixo de −1 dBTP. Interface em Chrome com mouse, teclado e toque emulado em 1366 e 390 px. Arquivo ZIP conferido com 23 itens. Escuta humana, leitura em aparelho físico, voto e resultado de veiculação pendentes. Não promover uma versão por desempenho artístico antes dos votos.

## Retorno da Mostra 73 e ensaio de atuação

Voto humano por campanha. Breu A, Giro B e Dentro B foram da V7.3. Naco B e Horto B foram da V7.2. O filme foi considerado bom e ainda passível de evolução. Uma escolha por campanha. A preferência pelo anúncio 3D compara o texto sobre a mesma renderização. A preferência pelo filme inclui decisões de realização. Manter as referências anteriores de carrossel e apresentação. Não inferir superioridade geral.

Breu recebeu um corte exploratório separado com preparação do sono, diferença temporal entre luz e cauda e reação do sol após a máscara. Estalo testa a transferência para uma cena inédita com um grão diante da plateia. Os dois cortes de Estalo compartilham desenho base, roteiro, salto, transformação em 7,25 s, duração e faixa de efeitos idêntica. Variam direção de olhar, pausas, expressão, foco da luz, câmera e resposta do público. O teste compara o conjunto. Não permite atribuir eventual preferência a um único recurso. As fontes estão na seção sobre atuação de motion-craft.md. O resultado artístico depende de nova leitura humana.

Três novos MP4 em 1920 × 1080, 288 quadros a 24 fps, 12 segundos, áudio a 48 kHz. Amostras de 15 instantes por filme. Corrigido pico de codificação. Estalo em −16,4 LUFS e −2,9 dBTP em ambos. Breu revisado em −16,6 LUFS e −1,9 dBTP. Teste de player em Chrome desktop e toque emulado com troca de versão. Sem escuta humana ou teste em aparelho real.

## Instagram • Bico

O usuário preferiu B nos dois testes anteriores. Em Estalo, a versão com mudança de foco, pausa, olhar e reação escalonada. Em Breu, o segundo corte. Uma escolha por filme, sem isolamento do efeito de cada recurso.

A análise se baseou em materiais de processo publicados pelos criadores. O [countdown da Ordinary Folk](https://www.ordinaryfolk.co/project/google-marketing-live-19-countdown) apresenta uma sequência gráfica vinculada a um evento. Aqui as três passagens de tinta marcam a progressão. A [série da Art&Graft](https://artandgraft.com/work/vm-join-journey) estabeleceu um universo de personagens para diferentes pontos da jornada. Aqui o mesmo tucano reaparece com funções diferentes. O [relato de Aran Quinn](https://motionographer.com/2018/01/24/the-ups-and-downs-of-making-a-short-film/) descreve storyboard e animatic antes da execução. Usamos provas de momentos-chave antes dos MP4. Não foi feita análise quadro a quadro de cópias dos filmes externos. As fontes de métricas e experimentos da Meta estão na referência de Reels.

Campanha fictícia, imagens e animações por código, sem geração de vendas ou publicação. Reels A e B de 12 s, loop de 6 s, 1080 × 1920, H.264, 30 fps, AAC a 48 kHz. No par, duas entradas diferentes até o quadro 59 e os mesmos quadros de origem de 60 a 359. As faixas decodificadas conferem por hash. A compressão separada gera pequenas diferenças visuais depois da junção. A e B em −16,7 LUFS e −3,6 dBTP, loop em −17,2 LUFS e −3,5 dBTP. Inspeção de 14 instantes por vídeo. Capa, Story, post, cinco páginas de carrossel, legendas, ficha de métricas e galeria. ZIP testado, 14 arquivos. Testes no Chrome com mouse e toque emulado a 1320 e 390 px. Sem conta conectada para Insights, escuta humana, aparelho real ou resultados de retenção.

A descoberta enviava “Faça conteúdo para Instagram” primeiro para SEO. A candidata prioriza produção social neste contexto, reconhece o uso coloquial de “reals” em pedidos específicos e sugere referências de Reels e carrossel por formato. Preserva referências obrigatórias da etapa. Validação de roteamento local não mede ativação autônoma em cada assistente.

## Bico — aprovação visual B e revisão sonora

Uma pessoa preferiu B e relatou chiado. Observação de uma campanha, sem dados de alcance. O gerador somava uma camada contínua de ruído e fricções sintetizadas. A análise sobre notas apontava 3,6%, abaixo do aviso de 4%. A nova triagem em mono verifica janelas de 100 ms entre 3 e 9 kHz, com pelo menos cinco de oito subfaixas ativas e planas por quatro janelas seguidas. O teste de tom puro eliminou um falso positivo. Os limiares são experimentais. Chuva pode disparar avisos e ruídos baixos ou tonais podem escapar.

No MP4 B original, revisão indicada em 0–0,5, 2,3–3,3, 4,4–5,4 e 6,5–7,5 s. Na revisão, nenhum trecho indicado. B passou de −16,7 LUFS e −3,6 dBTP para −17,2 LUFS e −2,1 dBTP. A revisado usa a mesma mixagem. Loop revisado −16,9 LUFS e −3,3 dBTP. A imagem de cada arquivo manteve o hash do fluxo comprimido. Pausas declaradas individualmente, sem desativar a detecção de quedas em outros pontos. Escuta no telefone e validação de preferência pendentes.

O Reel usa página e madeira de acervo local CC0 ([Designer's Choice](https://archive.org/details/designers-choice-complete), [Red Library](https://archive.org/details/Red_Library_Impacts)). Referências de método — [Audio Cleanup](https://github.com/nemock/audio-cleanup-skill/blob/main/skills/audio-cleanup/SKILL.md) para diagnóstico antes de filtrar, [Remotion](https://github.com/remotion-dev/skills/blob/main/skills/remotion-markup/sequencing.md) para separar os tempos de cada camada e [Social Content](https://www.skills.sh/coreyhaines31/marketingskills/social-content) para adaptar uma ideia à função de cada formato.

Teste local em Codex — suíte criativa com 27 testes verdes. Após ajuste de descrição, repetidos 10 de som e roteamento. Galeria verificada em navegador com ponteiro e toque simulado, ZIP íntegro com 14 itens. Sem execução de avaliação autônoma em outros agentes. O catálogo excede o orçamento de descrição em alguns perfis. Permanece similaridade entre premium-landing-builder e web-conversion-ux, fora desta revisão.

## Dupla 73 — descoberta e sessão de Instagram

Ensaio local de desenvolvimento com 17 pedidos, executados uma vez antes e depois no mesmo checkout experimental. Mudou a primeira indicação em dez casos — posts pro insta, post estático, feed do Instagram, vídeo para Instagram, Instagram feed post, vídeo para Reels, calendário de posts, análise de desempenho, edição de Reel e endpoint POST /reels. Os outros sete preservaram a primeira opção ou a ausência de produção social para blog. Casos usados no ajuste, sem estimativa de generalização. A seleção considera a operação e indica até duas leituras de formato. Para métricas sociais, planejamento e leitura de audiência. Para edição, pós-produção. Para contrato HTTP, API. A descoberta local não amplia o orçamento de descrições de outros agentes. A lista completa continua em cerca de 22,4 mil caracteres.

Quatro Reels 1080 × 1920, 30 fps, 8,5 s e quatro posts 1080 × 1350. Marcas fictícias. Ilustração e movimento originais por código, efeitos sintéticos pontuais e o mesmo acervo CC0 descrito na seção Bico. Revisão de seis quadros por vídeo, recortes de posts em tamanho natural e teste no Chrome com toque emulado e ponteiro a DPR 2. Ajustados conflitos de silhueta e texto, sincronização entre players e comando de reprodução por toque. Áudio entre −17,6 e −16,3 LUFS e pico máximo −2 dBTP, pausas entre efeitos, sem alerta sustentado de banda larga. Escuta e leitura em aparelho físico pendentes.

A suíte criativa passou em 28 testes. Após o ajuste de seleção para análise de métricas, os oito testes de roteamento passaram novamente. Avaliação visual às cegas pendente. As rotas criativas variam história e composição, portanto a votação não isola o efeito da versão da skill. Nenhuma peça publicada.

## Dupla 73 — segunda mixagem e contato

Voto individual anterior — Mia Casa empate em Reel e post, Polpa nenhuma em Reel e empate em post. Crítica transversal à semântica dos sons e à posição da mordida. O resultado técnico anterior sem alerta não previu aceitação.

Nova edição com trilhas e efeitos originais do Sound. Escuta dos takes e dos MP4, ajuste do estalo de 4,33 para 3,60 s, cortes nos ruídos de patas e redução do miado. Abertura, contato na ponta e separação conferidos em cinco recortes decodificados de Polpa A. Identidade dos quatro PNGs e dos fluxos de vídeo de Mia A/B e Polpa B verificada. A medição vai de −17,2 a −16,3 LUFS. Há alertas espectrais em Polpa, inclusive banda larga de 1,3 a 3 e 3,1 a 3,5 s na B durante o líquido. Avaliação humana em aparelho físico pendente. A nova galeria separa os votos anteriores e mantém posts apenas para consulta.

## Polpa — revisão de fechamento

Retorno individual positivo sobre a nova sonorização, com ressalva de um ruído sem tempo indicado no Reel da laranja. Na B, removido estalo avulso em 4,2 s e encurtado o líquido para 1,54–2,66 s. Escuta do efeito isolado e do MP4 revisado. Persiste um aviso espectral durante o líquido em 1,9–2,3 s. Na A, fecho sugerido pela pessoa avaliadora e respiro maior sob o palito. Galeria e ZIP verificados. A preferência sobre a nova edição permanece aberta.
