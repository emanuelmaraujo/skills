# V7.1 experimental | O que a pessoa aprovou?

Base congelada em `3846ea6da81cef21743ef4bbfce3c3939524dfb3` da linha criativa, 55 commits depois da main local. Esta rodada não altera a instalação. Para voltar à referência, use a V7 nesse commit com o mesmo conjunto de exemplos.

## Leitura das oito conversas

O critério mais útil foi a disposição de usar a peça. No caso da creperia, uma imagem inventada perdeu a identidade do produto. Uma foto real também falhou porque o corte destruiu a cena. O sinal positivo posterior se referia à foto. O story com o nome inteiro do sabor ainda exigia julgamento próprio. Na apresentação comercial, o desenho do alimento passou pela verificação técnica e foi recusado. No filme da sapataria, o problema apontado foi a emoção no tempo da cena. A resposta “nenhuma” é informação sobre a direção.

O texto pede compreensão imediata. Um título engenhoso que depende da explicação do autor perde sua função. Preservar as instruções que ajudam a escrever, testar cortes por tarefa. A [rodada das vinte ideias](../../evals/creative/studio/PROTOCOL.md) teve só três comparações e usou corpos diferentes dos atuais. Não justifica impor uma lista de ideias ou declarar a versão curta vencedora universal.

## Decisão implementada

A memória distingue o objeto julgado, restringe registros com marca e prioriza intenção de publicar em empates de relevância. Os três consumidores usam somente a folha apontada pela consulta. Não há alteração de gatilhos. Registros antigos sem `judged` continuam legíveis e não permitem inferir aprovação da peça inteira. Para preferências pessoais transferíveis, registrar explicitamente escopo pessoal sem marca. Identificadores antigos com grafia diferente podem deixar de coincidir.

## Próxima prova cega

Comparar sem skill, V7 congelada e candidata com mesmos ativos autorizados, modelo, orçamento e pedido. Isolar pastas e memória por execução. Conferir se o controle leu alguma skill e se o tratamento viu o exemplo. Invalidar contaminação e separar cota esgotada de derrota. Sortear a ordem antes da votação. Perguntar primeiro o que a pessoa entendeu, depois qual usaria, aceitando nenhuma. Registrar tempo, tentativas e custo disponível por peça.

| Pedido de teste | O que decide |
| --- | --- |
| Story de um sabor com foto aprovada e corte recusado | Produto reconhecível, nome inteiro e cena preservada no celular. A aprovação da foto não vale como voto no story. |
| Carrossel sobre uma queixa de clientes | A capa estabelece uma pergunta concreta. Cada avanço muda o que o leitor sabe. Testar leitura sem legenda. |
| Apresentação de vendas para restaurantes | Depois da abertura, o comprador consegue explicar o problema e a oferta. Não inventar prova comercial. |
| Filme curto de um conserto | Manter planos e variar apenas a duração da reação. Pedir que o espectador localize a mudança de emoção antes de revelar a intenção. |

Começar pelo story e pelo carrossel. Repetir em outra marca antes de generalizar. Se apenas o tempo aumentar ou se a preferência não se repetir, manter a mudança de ordenação experimental. O isolamento de marca independe da votação. Sem votação nova, o ganho artístico segue em aberto.

## Verificação local

Codex local, raiz da candidata, comandos do AGENTS.md e testes em tests/. Três regressões reproduzidas antes do ajuste. O quarto caso verifica pela CLI a resposta com uma folha antiga no disco.

- PASS `python -m unittest discover -s tests -p "test_creative*.py"` (47 testes).
- PASS `python scripts/validate_skills.py` (96 pacotes) e `python scripts/workflows.py validate` (6 fluxos).
- PASS `python scripts/skills.py lint-references` (41 avisos consultivos), `python scripts/skills.py lint-activation`, `python scripts/sync_skill_references.py --check` e `git diff --check`.
- SKIP avaliação artística em agentes e voto humano. Esta etapa usou registros fictícios, sem campanha ou julgamento novo.

## Rodada 01 executada

Nove gerações em Claude Code pela assinatura local, modelo claude-sonnet-5-5, ferramentas desativadas, diretórios temporários separados. Um pedido por condição e formato, n=1 por célula. Condições em ordem de execução por grupo: pedido comum, pedido com corpo V7 em 3846ea6, pedido com corpo V7.1 anterior à rodada. Avaliação de instruções injetadas, sem teste de ativação espontânea. O story recebeu a mesma foto e logo nos três casos. Nas duas condições com skill, a busca real usou o mesmo histórico sintético. Não atribuir efeito isolado à memória. Em carrossel e apresentação, o caso Canteiro é fictício. Fontes e renderizador comuns. Medições de duração do modelo em segundos arredondados por condição, sem renderização, sem apuração de custo monetário.

| Formato | Controle | V7 | V7.1 |
| --- | ---: | ---: | ---: |
| Story | 30 | 19 | 16 |
| Carrossel | 128 | 81 | 68 |
| Apresentação | 49 | 36 | 64 |

Amostra exploratória. Convergência de cores e linguagem nas apresentações. Uma versão do story excedeu o texto solicitado. Em uma tela de carrossel, 40 px no original equivalem a 13,3 px em 360 px. Piloto de correção fora da votação, sobre #F4ECDC, de #E0522F para #A63820, contraste calculado 3,30 para 5,57. Conferido o recorte em escala real. Orientação incluída em references/carousel.md. Ainda não se mediu se outro modelo seguirá a orientação.

Filme independente, animação original por código de um robô reparado. Três intervalos entre o primeiro pulso e o início da reação (0,10 / 0,62 / 1,23 s), 720×900, 30 fps, 210 quadros cada, sem faixa de áudio. Teste de ritmo, sem atribuição a versões de skill. Conferidos quadros de transição e metadados. A duração total fixa altera também o tempo restante da comemoração.

Arquivos locais ignorados em build/voto71. bench.py, render.py e film.py registram o método. Preservar a chave privada até encerrar o voto. Galeria testada em Chrome 390 e 1366 px, teclado, toque, vídeo e persistência. Sem teste em celular físico. Resultado humano pendente. Não promover uma vencedora com esta rodada isolada.

### Votação humana encerrada na mostra 01

Identidade confirmada por comparação byte a byte dos 27 arquivos com as saídas de origem. Um avaliador, uma escolha por caso. Escolha relativa, sem inferir autorização de publicação.

| Caso | A | B | C | Voto |
| --- | --- | --- | --- | --- |
| Story | Controle | V7 | V7.1 | B (V7) |
| Carrossel | V7.1 | Controle | V7 | Empate |
| Apresentação | V7.1 | V7 | Controle | A (V7.1) |
| Filme | 0,10 s | 1,23 s | 0,62 s | Empate |

Sem vencedor geral. O empate não comprova equivalência. O título e as quebras de linha variaram juntos no story. Sondagem posterior sobre a composição escolhida em build/voto71/escala.py, alterando apenas o corpo da palavra Morango e mantendo a caixa fixa. O voto anterior pode influenciar por familiaridade. Não alterar padrões de marca ou ritmo com esta amostra.

### Rodada 02 — escala do título

Voto B, 118 px, contra A, 172 px, em 1080 × 1920. Gabarito conferido em escala.json e escalaB.html. Uma comparação na mesma composição. A preferência pela V7 na rodada anterior não justifica ampliar títulos por padrão. Para este story, manter a composição da V7 com o título de B. A motivação do voto permanece desconhecida.

### Mostra 02 — comparação de direções criativas

Três carrosséis de quatro telas e três filmes silenciosos de 12 segundos para a troca de livros do Café Margem. Três apresentações de três telas sobre o piloto para hotéis. Marca, agenda e condições são fictícias. Votos separados por categoria, com empate e nenhuma. Uma única execução por proposta. Não interpretar como experimento de eficácia entre modelos ou versões. O objetivo é escolher uma direção.

A primeira execução em lote de layouts forneceu um carrossel utilizável. Interrompi o lote após o limite de seis minutos de uma execução. Produzi as demais peças por código local. Nos filmes, mudei narrativa, paleta e movimento juntos. Não atribuir uma preferência a uma única variável.

Em build/mostra02, arquivos locais fora do Git. Verificação com FFprobe de 288 quadros por filme a 24 fps, sem faixa sonora. Inspeção de folhas de contato e navegação no Chrome com toque, teclado, ampliação, persistência e reprodução exclusiva em larguras de 390 e 1366 px. Galeria em pasta e arquivo único testados. Sem validação em aparelho físico. Chave privada separada, aguardar julgamento antes de alterar as recomendações criativas.

### Mostra 02 — votos e correção

Conferência dos 24 arquivos com o gabarito, um avaliador. Carrossel A, bilhete entre leitores, venceu pela história. B, humor, também agradou. C, paisagem, foi percebido como excessivo e sem nexo. Filme B, livro que vira barco, venceu. C, sucessão de leitores, também agradou. A não recebeu crítica explícita. Apresentação A, projeto arquitetônico, venceu. B não chamou atenção pela cor. C agradou com ressalva no fechamento.

Na C original, a legenda de duração teve a mesma cor do painel (#501828). A revisão separada usa #FFDFC7, mantém número e unidade na mesma linha e simplifica o convite. Conferência do PNG e recorte 1:1. Originais preservados. Atualizadas a referência de carrossel e a revisão do fechamento comercial. A eficácia das orientações ainda requer nova produção. Não deduzir uma paleta universal ou uma preferência contra metáforas.

### Margem C, segunda correção e Mostra 03

O operador apontou que a revisão anterior ainda falhava na árvore. No PDF anterior, a copa extrapolava a moldura, o tronco terminava no ar e parte do desenho se perdia sobre o fundo vinho. Em build/mostra03/Margem-C-v3.pdf a silhueta foi refeita nos três slides, mantendo a correção de contraste. Conferência conjunta das três páginas renderizadas do PDF. A skill de apresentações agora pede comparação visual dos elementos recorrentes entre slides.

Rodada 03. Marcas e preços simulados. Três direções para cada pedido. Giro, carrossel de quatro telas para agendar revisão por R$ 90 com peças à parte. Órbita, curta silencioso de 12 s para reservar uma sessão gratuita no sábado às 20h. Fronda, três slides para marcar uma visita de 20 minutos sobre 12 vasos instalados com manutenção semanal, R$ 690 por 30 dias sem renovação automática. Ilustrações e movimento por código, fotografias sintéticas do gerador de imagens. Mesma oferta por categoria, criação dirigida, sem inferência sobre qual versão da biblioteca vence.

Corrigidas trajetórias que interferiam no título e na constelação. Revisão de vídeo passou a orientar inspeção durante cruzamentos. FFprobe, 288 quadros por vídeo, 720 × 900, 24 fps, sem áudio. Arquivo único e pasta conferidos no Chrome em 390 e 1366 px, toque, teclado, ampliação, reprodução, persistência. Os 24 arquivos correspondem ao sorteio no HTML e no ZIP. Sem teste físico. Votação pendente e eficácia das instruções ainda não medida.

### Resultado da Mostra 03

Um avaliador, um voto por categoria. Os 24 arquivos foram reconferidos com a chave. Giro A, sequência fotográfica, venceu sem justificativa explícita. Órbita A, constelação de baleia, venceu com forte elogio a B, foguete em pixel art. Fronda B, fotografia de interiores, foi a mais chamativa segundo o avaliador. A, ilustração botânica, também agradou. Ausência de comentário não é rejeição.

Hipóteses para testar em novos casos. Nos filmes das mostras 02 e 03, as escolhas envolveram transformação visual. No filme da constelação a legenda antecipa a forma. Testar o momento da legenda sem mudar a animação. Para testar o papel da fotografia, manter texto e enquadramento iguais entre foto e ilustração. A rodada variou vários fatores e não isola efeito de técnica nem de skill. Referências de carrossel, apresentação e motion atualizadas com testes de leitura. Ganho ainda não medido.

### Mostra 04 — teste de referências em três campanhas

Marcas e ofertas simuladas. Fita, quatro telas para encomenda de massa fresca. Bruma, montagem de 12 s para bebida em lata. Sona, três slides para agendar visita técnica em restaurante.

Em build/mostra04, bench.py usou Claude Code pela assinatura, modelo claude-sonnet-5-5 com ferramentas desativadas, em três diretórios temporários. Mesmo pedido em lote nas três condições. Controle sem referência, conteúdo da V7 em 3846ea6 e V7.1 local. Injeção explícita dos textos de carousel.md, slide-narrative-and-visual-craft.md e motion-craft.md. Todos retornaram JSON válido. Durações de geração respectivas de 22,4 s, 26,9 s e 26,7 s, sem contabilizar renderização. Uma resposta por condição, sem isolamento por referência. Testa o efeito conjunto no texto, ordem de planos e momento de entrada da chamada. Sem medir descoberta espontânea, uso efetivo de cada instrução ou superioridade da biblioteca.

Direção e execução comum. Fotografia sintética, tipografia e diagramação fixas entre variantes. Modelagem de embalagem e seis planos no Blender 5.2.3 Cycles. Quatro planos de 54 quadros e fechamento de 72 quadros por variante do teste. Trilha instrumental original gerada no Sound, mesmo trecho nas versões. Primeira faixa descartada por silêncio prolongado. Edições livres com composição e ritmo alternativos fora da votação.

Verificação em verify.py e qa.py. Conferência dos 24 arquivos no HTML e ZIP, reprodução, navegação, teclado, toque, ampliação e persistência no Chrome em larguras de 390 e 1366 px. Quatro vídeos H.264 1280 × 720, 24 fps, 288 quadros, AAC de 12 s. Extrações em cada corte e medição após decodificação mono de 48 kHz. Pico de −4,6 dBFS, menor RMS de um bloco de 1 s de −23,8 dBFS. Escuta humana, celular físico e preferência pendentes. Sem alteração das orientações com base em votos ainda não recebidos.

### Votos da Mostra 04

Gabarito conferido nos 24 arquivos. Um avaliador. Fita B (referências V7) venceu pela explicação mais rica e sofisticada, ainda com espaço para melhora. Sona A (controle sem referências) venceu sem motivo declarado. Bruma, nenhuma das três versões. O operador destacou a importância de realismo quando o 3D vende a aparência e elogiou a animação 2D do pernilongo. Sem voto sobre as edições livres.

Todas as montagens compartilharam a mesma renderização. Não houve teste da técnica contra 2D ou fotografia. A V7.1 não venceu nenhuma categoria nesta rodada. Revistas as orientações de roteiro, motion, 3D e carrossel. A variante Fita revisada é posterior à votação, sem julgamento. Próxima prova sugerida para Bruma, mesma duração, marca, trilha e oferta, variando a realização. Julgar apetite visual e lembrança separadamente.

### Mostra 05 — ação do produto e versões de texto

Bruma, três narrativas autorais de 16 segundos. Animação vetorial contínua, recortes digitais em passos de 12 poses por segundo e personagens animados sobre fotografia sintética da embalagem. Mesmo sabor, duração e música instrumental, efeitos específicos por cena gerados pelo Sound. Narrativa, acabamento e ação variam juntos. A escolha indica uma preferência pela peça, sem isolar a técnica. Pergunta antes do gabarito: em que história a bebida faz mais diferença? Aceitar nenhuma ou empate.

Fita e Sona preservam os textos vencedores da Mostra 04 entre duas alternativas por categoria. Mesmas fotos e composição dentro da categoria, com espaçamento comum ajustado para a extensão dos textos. Fita inclui o refinamento pós-voto. O reconhecimento dos textos pode influenciar a escolha. Ensaio de direção criativa, sem teste de seleção automática das skills.

Artefatos privados em build/mostra05. Os 24 arquivos do sorteio conferem com o HTML e ZIP. Chrome em 390 e 1366 px, reprodução individual, toque, teclado, zoom, voto e persistência. Vídeos H.264 1280 × 720 com 384 quadros a 24 fps, AAC de 16 s. Após ajuste de nível, picos reais estéreo de −9,5 a −5,5 dBFS e picos da decodificação mono abaixo de −2,5 dBFS. Amostras de transição inspecionadas. Escuta humana, celular físico e preferência pendentes.

### Resultado da Mostra 05 e decisão de versão

Conferidos 24 arquivos do ZIP com a chave. Um avaliador. Bruma, nenhuma das três versões, consideradas medianas. Não há motivo específico informado para atribuir o resultado a roteiro, desenho, áudio ou ritmo. Fita A reutilizou o texto da V7 que venceu a quarta rodada. Manter como referência. O segundo voto é uma reavaliação do mesmo texto. Sona A corresponde à terceira proposta escrita diretamente para a quinta rodada, com abertura sobre salão cheio e conversa. Superou o texto do controle anterior nesta escolha, sem comparação causal de versões de skill.

Decisão experimental. Manter a candidata isolada. As rodadas 02, 03 e 05 comparam peças e direções. Nas rodadas 01 e 04, o modelo recebeu instruções nos pedidos, sem medir ativação espontânea. Ainda não há superioridade criativa demonstrada. Não atribuir os resultados das peças à instalação. Os sete SKILL.md alterados diferem dos arquivos em ~/.agents/skills no momento desta verificação. Testes locais de ferramentas repetidos com python -m unittest discover -s tests -p test_creative_tools.py, 27 aprovados.
