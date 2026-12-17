# Tratamento, aceite e revisão

Conteúdo: comparação de opções, plano e residual, aceite, agregação, revisão de um registro existente, cadência e gatilhos, comunicação a quem decide e fontes.

Prazos e limites numéricos abaixo são ponto de partida por prática. Alçada, prazo e vencimento aprovados pela organização prevalecem.

## Comparar opções

| Opção | Só conta se | Armadilha |
| --- | --- | --- |
| Mitigar | Atinge um fator do cenário e alguém vai operar o controle | Comprar ferramenta sem dono; tratar o fator que já estava baixo |
| Evitar | A atividade, o dado ou o acesso realmente acaba | A atividade migra para um canal sem controle |
| Transferir ou compartilhar | O contrato ou a apólice cobre este cenário, com limite, franquia, exclusões e pré-requisitos lidos | Declarar que o risco saiu; parada, clientes e responsabilidade podem ficar |
| Aceitar | A autoridade certa decide, com prazo | Usar como nome elegante para falta de orçamento |

"Monitorar" não é tratamento: informa, mas não reduz, salvo quando dispara uma ação definida. "Conscientizar usuários" como única resposta a risco alto costuma indicar que faltou controle técnico ou mudança de processo.

Inclua sempre "não fazer nada até [data]", com a exposição correspondente. Evitar merece resposta de verdade: ainda precisamos guardar esse dado, manter esse acesso, operar esse sistema?

**Ordem de execução.** Primeiro, o que fecha exposição em dias e custa pouco (desligar acesso, reduzir privilégio, remover dado antigo); depois, a ação que traz o cenário para dentro da tolerância; por fim, a que só melhora a média. Se uma ação depende de outra, conte o efeito apenas quando as duas operarem.

**Risco criado pelo tratamento.** Pergunte o que pode piorar: bloqueio de usuários, perda do acesso de emergência, novo fornecedor com acesso, concentração, atraso operacional. Se for relevante, vira cenário próprio, ligado ao original.

## Plano e residual

- O **dono do risco** responde por mantê-lo no nível exigido. O **responsável pela ação** executa. Podem ser pessoas diferentes; nenhum dos dois é "TI".
- A evidência de conclusão é definida antes e mostra operação: "restauração completa em até 3 dias, em ambiente separado, com relatório datado", e não "backup configurado".
- O chamado concluído fecha a ação, não o risco. Refaça a análise com cobertura e resultado medidos e só então grave o residual real.
- Real acima do alvo, mesmo dentro da tolerância, volta ao dono para decidir.
- Prazo prorrogado é exposição prolongada. Peça nova decisão de quem aceitou o período original; na segunda prorrogação, suba um nível.
- Se a medida provisória falhar ou vencer, a decisão que dependia dela também vence.

## Aceite

Confira nesta ordem:

1. **Alguém daqui pode aceitar isto?** Possível descumprimento legal ou contratual e dano a terceiros pedem parecer de quem responde por essas matérias. O aceite não autoriza a descumprir.
2. **Quem tem alçada?** Compare com o limite da pessoa a perda do evento ruim, considerando o cenário conjunto dos riscos de mesma causa. Sem alçada escrita, suba a quem responde pela organização e registre a ausência.
3. **Há conflito?** Quem pede a exceção ou ganha com ela não decide sozinho. O dono que paga o tratamento pode aceitar dentro da sua alçada, com o custo evitado declarado; acima dela, sobe. Em empresa de um sócio o conflito é inevitável: registre-o e peça a leitura de alguém de fora da decisão.
4. **A pessoa entendeu?** Ela vê o nível atual, não o alvo, e o pior caso plausível em linguagem do negócio.
5. **Quando acaba?** Todo aceite vence.

| Nível | Vencimento máximo de partida | Quem decide, como partida |
| --- | --- | --- |
| Crítico | 30 dias, só com medida provisória ativa | Direção |
| Alto | 6 meses | Direção ou quem ela delegou por escrito |
| Médio | 12 meses | Dono do processo, dentro do seu limite financeiro |
| Baixo | 12 meses, na revisão anual | Dono do processo |

Na primeira renovação, exija o que mudou desde a decisão anterior. Na segunda, suba um nível: o "temporário" virou forma de operar.

> **Termo de aceite — [ID]**
> Cenário e horizonte · Nível atual, faixa de perda e confiança · Alternativas recusadas, com custo · Motivo · Condições e medida provisória · Riscos de mesma causa · Obrigações consultadas e com quem
> Autoridade (nome, cargo, limite) · Data · Vencimento · Revoga-se se [gatilhos] · Assinatura: **pendente**

Exceção a uma política e aceite de risco são registros ligados, mas distintos: a exceção diz qual regra deixa de valer, para quem e até quando; o aceite diz que perda se assume.

**Pressão para baixar a nota.** Ofereça as duas saídas legítimas: trazer fato novo (controle testado, dado de perda, escopo menor) ou aceitar no nível atual, pela alçada correspondente. Registre o pedido, a divergência e a nota baseada em evidência.

**O que dizem as fontes.** Na SP 800-37r2, voltada ao governo federal dos EUA, só o *authorizing official* pode aceitar o risco, e essa decisão não se delega. Fora dali, mapeie a ideia para a autoridade formal da organização e verifique o que ela pode delegar. Na SP 800-39, o aceite precisa caber na tolerância da organização, não na do indivíduo.

## Agregação

- Agrupe por causa comum: credencial, administrador, fornecedor, região, equipe, backup. Seis riscos "médios" do mesmo fornecedor podem ser uma única queda que para tudo: escreva esse cenário e leve-o à alçada dele.
- Não some nem tire média de notas. Dez baixos não fazem um crítico por aritmética, e a média esconde o único crítico.
- Com valores, perdas esperadas podem ser somadas se não houver dupla contagem. Perdas de pior caso, não: a soma supõe que tudo acontece junto. Mostre o cenário conjunto.
- Um controle que sustenta muitos riscos merece linha própria: quantos sobem se ele falhar?
- Contagem por cor ao longo do tempo engana quando a escala, o escopo ou a divisão de cenários mudou. Declare a quebra de série.

## Revisão de um registro existente

Trabalhe em cópia. Para cada linha, mostre valor original, valor proposto, motivo e quem precisa confirmar. Verifique totais, filtros, linhas ocultas e fórmulas antes do conteúdo.

| Procure | Por que importa | Ação |
| --- | --- | --- |
| Residual reduzido por ação aberta ou vencida | Exposição escondida; costuma ser o defeito mais grave | Voltar ao nível atual; mover a nota para o alvo |
| Residual maior que o inerente, nota fora da matriz, P ou I ausente | Erro de conta ou mudança de escala | Recalcular e mostrar a diferença |
| Impacto e probabilidade caem juntos por um único controle | Possível crédito em dobro | Pedir o mecanismo de cada redução |
| Dono é área, ex-funcionário ou sempre segurança | Ninguém decide | Propor nome e pedir confirmação |
| Aceite sem autoridade, data ou vencimento, ou já vencido | Não há decisão válida | Reabrir e escalar |
| Linha igual há vários ciclos, tudo no meio da escala, texto genérico | Preenchimento de rotina | Entrevistar o dono antes de repontuar |
| Mesma causa em várias linhas | Alçada fatiada ou dupla contagem | Ligar ou consolidar, preservando os IDs |
| Encerrado sem evidência | Risco vivo fora do radar | Reabrir até a verificação |
| Ausência de terceiros, privilégio interno, recuperação, erro humano ou sistema antigo | O registro mostra só o que alguém lembrou | Listar como lacuna, sem inventar nota |

Entregue primeiro os itens que mudam de nível ou de decisor; erros de forma vão em lista separada. Se muitas notas dependem de controle não comprovado, diga que o painel não deve sustentar decisões até a correção.

## Cadência e gatilhos

Partida: crítico mensal, alto trimestral, médio semestral, baixo anual. O gatilho vale mais que o calendário:

- incidente ou quase incidente, interno ou em organização parecida;
- mudança de sistema, fornecedor, dado, volume, acesso ou obrigação;
- teste de controle com falha, cobertura reduzida ou medida provisória vencida;
- saída do dono ou de quem assinou o aceite: o sucessor precisa reconfirmar;
- indicador que cruza o limite combinado.

Um indicador útil antecipa o problema e tem limite, leitor e ação: "mais de 5 dias sem cópia isolada válida: o dono decide em 24 h". Contagem de ataques bloqueados não mede exposição.

## Comunicação a quem decide

Uma página, nesta ordem: decisão pedida e data-limite; o que pode acontecer, em linguagem do negócio; faixa de perda e confiança; opções com custo, prazo e o que resta; recomendação; o que ocorre se ninguém decidir. Métrica técnica só entra se mudar a escolha.

- Diga "entre 10% e 30% em 12 meses", não só "provável": cada leitor dá um número diferente à palavra.
- Não apresente apenas a opção preferida contra o desastre. Mostre também a barata, a de evitar e a de aceitar.
- Registre a decisão tomada, inclusive a recusa, com as informações disponíveis naquele dia.

## Fontes

Verificado em 2026-12-16:

- [NIST IR 8286, Rev. 1 (2025-12)](https://nvlpubs.nist.gov/nistpubs/ir/2025/NIST.IR.8286r1.pdf): o dono responde pelo risco, um gestor de riscos pode conduzir a resposta, e o residual ainda alto volta ao dono para avaliar nova resposta.
- [NIST SP 800-37, Rev. 2 (2018-12)](https://csrc.nist.gov/pubs/sp/800/37/r2/final) e [SP 800-39 (2011-03)](https://csrc.nist.gov/pubs/sp/800/39/final): autoridade e tolerância no aceite.
- [Glossário do NIST, "risk response"](https://csrc.nist.gov/glossary/term/risk_response): aceitar, evitar, mitigar, compartilhar ou transferir.
