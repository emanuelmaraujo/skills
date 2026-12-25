# Estúdio criativo • Experimento V7.2

Base V7 em 3846ea6da81cef21743ef4bbfce3c3939524dfb3. V7.1 local congelada antes do ensaio. As seções compactas V7.2 ficaram no laboratório. As correções pontuais posteriores nas três skills ainda precisam de teste humano. Nenhuma mudança nos gatilhos.

## 1. Por que o pernilongo funciona

Leitura do MP4 original de 370 quadros a 24 fps, da cena, das poses e das 51 entradas do mapa sonoro. SHA-256 do MP4 DDC2C4DC71FF054FFAC9E3F138E9A2AFA66094AC9EF840513CF2E5C3FFF84A85. A cena arquivada confere com a original, assim como as poses e as deixas. O auxiliar de movimento confere após normalizar finais de linha. O arquivo arquivado sozinho falhou ao carregar recurso no navegador. Extraí os eventos da pasta de produção original.

| Tempo | Decisão observada | Hipótese de efeito |
|---|---|---|
| 2,50–5,20 s | O olhar acompanha o inseto com cerca de 60 ms de atraso. As poses mudam em degraus e a câmera se move continuamente. | Lemos a intenção antes do esforço. |
| 6,02 s | Palma rápida com rastros. Copo e rádio reagem cerca de 30 e 50 ms depois. O zumbido some. | O ambiente dá peso ao contato. |
| 6,95–9,75 s | Ele confere as mãos, abre, o som retorna e o inseto pousa no nariz em close. | A pausa permite acreditar na vitória e então descobrir o engano. |
| 11,15–12,35 s | O escuro isola os olhos. Outra tentativa falha. | O personagem esgota a própria solução. |
| 12,95 e 14 s | A malha rebate o inseto, com amplitudes relativas 1 e 0,55. | A piada final demonstra a função da tela sem explicação. |

Na Bruma com o sol, o ventilador, o canudo, o gole e os óculos apontam na mesma direção. Quase qualquer bebida gelada serviria. A execução geométrica também deixou de usar o repertório de corpos e expressões pintados disponível na referência. A diferença envolve direção e adesão ao processo. Um caso não isola técnica, causalidade ou gosto por 2D. Não obrigar todo roteiro a ter duas batidas. Testar se a ação perde sentido ao trocar o produto, se a intenção muda entre duas poses e se a consequência física aparece. Escolher 3D quando material, volume ou mecanismo justificarem o custo e o quadro de prova convencer.

## 2. Referências aplicadas

O [comparador da Anthropic](https://github.com/anthropics/skills/blob/main/skills/skill-creator/agents/comparator.md) orientou ocultar a origem. Acrescentamos inversão da ordem. A [avaliação de agentes](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) orientou separar verificações objetivas e julgamento. O [guia da OpenAI](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf) motivou comparar modelos por tarefa. A [sequência no Remotion](https://github.com/remotion-dev/skills/blob/main/skills/remotion-markup/sequencing.md) e a [entrevista da Animation Mentor](https://www.animationmentor.com/blog/ilm-animator-erik-morgansen-on-what-type-of-animator-should-i-be/) serviram para analisar tempos relativos. As referências de [copywriting](https://github.com/coreyhaines31/marketingskills/blob/main/skills/copywriting/SKILL.md) e [direção visual](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) serviram para contrastar especificidade e intenção. Nenhuma dessas fontes comprova desempenho local.

## 3. Ensaio controlado de pré-produção

Dois lotes (Trava, Caco, Turno e Pé Seco, Dobra, Volta), dois modelos Claude 5.5 (Haiku e Sonnet), uma execução por célula, ferramentas desativadas. Cada pedido produziu quatro planos, quatro telas e três pares de título e texto. Controle sem referência, V7 e V7.1 com três referências completas, candidata apenas com três orientações curtas. Volume e conteúdo mudam juntos. Sem teste de descoberta. Tempos da CLI com até três chamadas concorrentes. Medianas descritivas.

| Condição | Caracteres do pedido | Segundos | Tokens de saída | JSON direto por lote |
|---|---:|---:|---:|---:|
| Controle | 1146,5 | 13,99 | 2360,5 | 1/4 |
| V7 | 15432,5 | 15,28 | 2526 | 4/4 |
| V7.1 | 18098,5 | 17,40 | 3055 | 2/4 |
| Compacta | 3438,5 | 22,30 | 4011,5 | 2/4 |

Após retirar cercas Markdown, as 48 peças passaram em contagem, limites e busca simples de termos. Isso não valida sentido. Sonnet passou de 17,01 para 23,40 s e Haiku de 18,06 para 22,04 s entre V7.1 e compacta. Não houve disputa direta de qualidade entre modelos.

Opus da mesma família avaliou os mesmos lotes em duas ordens. Vitórias / derrotas / sem decisão estável da compacta, quatro comparações por célula. Inverter ordem não cria uma réplica.

| Contra | Filme | Carrossel | Apresentação |
|---|---|---|---|
| Controle | 2/2/0 | 4/0/0 | 1/1/2 |
| V7 | 1/2/1 | 2/1/1 | 0/1/3 |
| V7.1 | 2/1/1 | 4/0/0 | 2/0/2 |

Exploração com esforço baixo na compacta e pedidos idênticos acrescentou 12 peças. Mediana 15,95 s, só um lote em quatro com JSON direto. Contra esforço padrão, 2/1/1 em filme, 1/3/0 em carrossel e 2/1/1 em apresentação. Não aplicar globalmente.

Validação em oito carrosséis novos com Sonnet, quatro pares contra V7, limite de 85 caracteres respeitado em todos. Compacta venceu em café e luminária, oscilou em reparos e perdeu em passeio fotográfico, onde inventou unidade de preço. Medianas de 6,22 s para V7 e 7,10 s para compacta. Falhou o critério de fidelidade. Preservadas as referências completas. A avaliação humana local traz esses quatro pares e os dois lotes Sonnet de roteiros e apresentações contra V7.1.

## 4. Mudanças e comprovação

- Filmagem por código exige conferir a mudança de expressão em duas poses e marcar contato e consequência. Controle de oferta no carrossel exige conferir unidades. Revisão do deck compara o fechamento aos vizinhos e inspeciona elementos indevidos no mestre. São precauções motivadas por falhas observadas, ainda sem ganho artístico demonstrado.
- film.py evita abrir um navegador redundante no modo de um processo e reutiliza os dados já lidos em make. Ensaio render de 5,50 a 6,50 s, 960 × 540, 24 fps, três pares alternados por configuração. Medianas com um processo de 6,08 para 3,88 s e com três de 5,84 para 5,09 s, com uma repetição mais lenta nesta última configuração. Os doze trechos decodificados em RGB24 tiveram SHA-256 2e8181d3b043120a44a42fd3ad94dd415efa4c2f4ead5e20e7a6a30f8a64ebda. Não extrapolar para o filme inteiro.
- A folha de make reserva metade da grade para visão geral e inclui os eventos. No original, os primeiros quadros em ou após as dez marcações passaram de zero coincidências exatas para dez em 24 lugares. A grade anterior ainda mostrava momentos próximos. A medida avalia localização temporal. strip avulso segue uniforme. Um teste cobre vídeos curtos, eventos repetidos e fora do intervalo. Outro compara pixels entre um e dois processos.
- 49 testes criativos aprovados após corrigir uma conversão de caracteres no arquivo de testes. Validação de skills, workflows e lints de referência e ativação executados. HTML local em Chrome a 390 e 1280 px com DPR 2. Sem escuta humana, leitura em aparelho real, novas peças finais renderizadas, métricas de público ou avaliação humana da candidata. Próximo teste artístico deve manter a mesma história e mudar só a atuação antes de investir em um filme acabado.

## Sessão cega de execução V7.2

Produzidos quatro cortes da mesma cena original do pernilongo. Uma base renderizada novamente e três variações isoladas de atuação, ritmo com áudio retemporizado e acabamento. Mesma fotografia de origem, roteiro, oferta e duração. As letras ficam fora deste registro até a escolha humana. Para Fita e Sona foram mantidos os textos vencedores da Mostra 05 e fotografias, com duas direções visuais por formato. O teste visual mede um conjunto de decisões de composição, tipografia e cor. Reconhecer uma campanha anterior pode influenciar a escolha.

Conferência dos quatro arquivos finais em 1920 × 1080 a 24 fps, 370 quadros cada, áudio AAC 48 kHz. Amostragem de transições e inspeção de quadros. Um pico excedeu 0 dBTP após codificação inicial. Nova codificação a 384 kb/s resultou em −14,2 a −13,8 LUFS e picos de −1,3 a −0,3 dBTP. Conferir novamente caso haja transcodificação para veiculação. Verificados player em Chrome, mudança de corte, voto, toque emulado, 14 páginas estáticas em DPR 2 e integridade do ZIP de 19 arquivos. Sem escuta humana ou teste em dispositivo físico. Aguardar escolha antes de recomendar uma variação como padrão.

### Voto humano recebido

Filme em empate entre A (base), B (ritmo e áudio retemporizado), C (luz e efeitos de contato) e D (atuação). Não promover os acréscimos por padrão. A comparação não mede tempo de produção nem comprova equivalência. Carrossel Fita A e apresentação Sona B mantêm as direções da Mostra 05. Os textos e as fotos permaneceram iguais entre alternativas. Preservar as referências anteriores para essas marcas, sem generalizar paleta ou composição. Uma avaliação de uma campanha por formato. Falta demonstrar que a direção escolhida funciona em um roteiro inédito.
