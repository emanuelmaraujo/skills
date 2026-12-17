# Cenários e análise

Conteúdo: redação do cenário, escala de partida, probabilidade, impacto, crédito de controles, uso de números e fontes.

Faixas, prazos e tabelas deste arquivo são prática profissional, não exigência de norma. O método aprovado da organização prevalece.

## Redação do cenário

> Nos próximos **[horizonte]**, **[agente ou evento]** pode **[ação]** por causa de **[condição verificável]**, atingindo **[processo ou informação]** e causando **[consequência medida em parada, dinheiro, pessoas ou obrigação]**.

Testes antes de pontuar:

- Daqui a um ano, dá para dizer se aconteceu? Se não, falta evento ou consequência.
- A condição é fato verificado ou palpite? Marque.
- O texto só diz "ausência de X"? Então é uma solução disfarçada de risco.
- O agente inclui erro, falha e indisponibilidade de terceiro, ou só atacante? Muitas perdas não têm atacante.
- O cenário serve para qualquer empresa ("ataque cibernético causa prejuízo")? Está genérico demais para ter dono ou tratamento.

| Recebido | O que é | Para onde vai |
| --- | --- | --- |
| "Falta política de senhas" | Fragilidade ou não conformidade | Condição de um cenário, se houver caminho até uma perda |
| "Servidor com falha crítica no scanner" | Vulnerabilidade | Triagem; vira risco se a correção não couber no prazo ou a causa se repetir |
| "Perdemos dados em março" | Evento ocorrido | Incidente e lições; o registro guarda a chance de repetição |
| "Risco de a auditoria reprovar" | Consequência | Procure o evento de segurança; a reprovação pode ser outro cenário, com outro dono |

Para achar o que o registro não tem, percorra os processos que pagam as contas e pergunte: quem pode parar isto sozinho? Que acesso externo ninguém revisa? De que dependemos sem nunca ter testado? Que sistema só uma pessoa entende? O que mudou desde a última rodada? Comece com 5 a 10 cenários que disputam decisão, não com um catálogo de cem ameaças.

## Escala de partida

Só para quem não tem escala. Escreva "provisória, aguardando aprovação de [nome]". Ancore o impacto perguntando à direção: que perda estraga o mês? Qual exige cortar, tomar empréstimo ou avisar clientes? Qual fecha a empresa?

| Probabilidade do desfecho em 12 meses | Faixa |
| --- | --- |
| Rara | abaixo de 5% |
| Baixa | 5% a menos de 20% |
| Média | 20% a 50% |
| Alta | acima de 50% |

| Impacto | Rara | Baixa | Média | Alta |
| --- | --- | --- | --- | --- |
| **Extremo:** ameaça a continuidade da empresa ou causa dano grave a pessoas | Alto | Alto | Crítico | Crítico |
| **Grave:** exige cortar, captar dinheiro ou perder cliente relevante | Médio | Alto | Alto | Crítico |
| **Moderado:** compromete o resultado do mês | Baixo | Médio | Médio | Alto |
| **Leve:** absorvido na rotina | Baixo | Baixo | Baixo | Médio |

**Critério provisório de ação:** Crítico e Alto exigem tratamento ou aceite da direção; Médio, tratar se o custo compensar ou aceitar; Baixo, acompanhar. No mesmo nível, priorize pelo pior evento, pela rapidez com que o dano ocorre e pela exposição fechada por custo e por semana.

A tabela é consulta, não multiplicação. Em escala ordinal, 4 não é o dobro de 2, e 1×5 e 5×1 dão o mesmo produto para situações que pedem decisões opostas. Se o método da casa multiplica, use o produto só para achar a faixa dele, mostre o par (P, I) ao lado e destaque todo impacto máximo, qualquer que seja a nota.

## Probabilidade sem falsa precisão

1. **Comece pela frequência de casos parecidos**, internos ou de fonte datada, e só então ajuste pela exposição local. Partir da história mais vívida infla; partir de "aqui nunca houve" reduz.
2. **Decomponha quando travar:** tentativas por ano × chance de passar pelos controles × chance de chegar à consequência. Exemplo: 4 tentativas sérias × 20% × 25% = 0,2 evento por ano. Cada chance supõe que a etapa anterior ocorreu.
3. **Trate a ausência de histórico com cuidado.** Zero eventos em *n* anos comparáveis ainda é compatível, com 95% de confiança, com até cerca de 3/*n* por ano. Em três anos, isso chega a um evento por ano. E só conta como zero o que alguém teria detectado.
4. **Não confunda frequência com probabilidade.** 0,2 por ano dá cerca de 18% de chance em 12 meses; 2 por ano não dá 200%, dá cerca de 86% (1 − e^−frequência, supondo eventos independentes e ritmo constante).
5. **Colha estimativas em separado antes da reunião.** Quando divergirem, pergunte que fato cada pessoa viu; não tire a média nem siga o cargo mais alto.

Severidade técnica de vulnerabilidade não é probabilidade nem impacto no negócio.

**Confiança é outro campo.** Alta: dado local recente e verificado. Média: relatos coerentes ou dado externo comparável. Baixa: opinião ou dado antigo. Confiança baixa com impacto alto pede dado ou medida provisória, nunca nota menor. Um "3×3" muitas vezes quer dizer "não sei"; nesse caso, escreva isso.

## Impacto

- Avalie por dimensão (operação, dinheiro, pessoas, obrigação, confiança) e use a pior aplicável, não a média. Perda financeira baixa não compensa dano a pessoas.
- Conte parada, recuperação, horas extras, multa contratual e cliente perdido, mas não o mesmo valor duas vezes: receita e margem perdidas se sobrepõem; venda adiada não é venda perdida.
- Considere quando ocorre. A parada no fechamento ou na safra pode valer várias vezes a de um dia comum.
- Estime o pior caso plausível, não o pior imaginável, e diga em que ele difere do mais provável. A probabilidade registrada tem de ser a do caso pontuado.

## Crédito de controles

| Pergunta | Se a resposta for não |
| --- | --- |
| Age neste cenário e neste caminho? | Crédito zero, mesmo que seja um bom controle |
| Está operando hoje? | Crédito zero; aparece só no alvo |
| Cobre todo o caminho? | O atacante usa a parte descoberta: 95% das contas protegidas não significa 95% menos risco |
| Há evidência recente de operação (teste, registro, amostra)? | Crédito parcial ou zero e confiança baixa |
| Continua de pé no próprio evento? | Crédito zero: backup acessível pela mesma conta de administrador cai junto |

| Controle | Costuma alterar | Não altera |
| --- | --- | --- |
| Segundo fator, correção, filtragem | Probabilidade | Impacto depois que o agente entrou |
| Segmentação, privilégio mínimo | Alcance e impacto; às vezes probabilidade | Falha do sistema central |
| Monitoramento | Duração, se alguém responde no horário | Nada muda se o alerta não tem leitor |
| Backup com restauração testada | Parada e perda de dados | Vazamento |
| Seguro | Parte da perda financeira | Probabilidade, parada, reputação, responsabilidade |
| Treinamento | Parte da probabilidade de erro | Caminhos que não dependem da pessoa treinada |

Dois controles com a mesma falha (mesma credencial, equipe ou fornecedor) contam quase como um. Se a nota depende de um único controle, registre isso: perdê-lo é gatilho de reavaliação.

**Termos.** O NIST IR 8286r1, citando o COSO ERM, define: inerente é o risco na ausência de ações diretas ou focadas em alterar sua severidade; residual-alvo é a quantidade que a entidade prefere assumir; residual real é o que permanece depois da ação e deve ficar no alvo ou abaixo. O mesmo documento usa "risco atual" para o risco já parcialmente tratado; aqui, conta só o controle que opera hoje. A SP 800-30r1 não usa o termo "inerente"; não lhe atribua esse conceito.

## Quando usar números

Use valores quando a escolha envolver dinheiro relevante, duas opções parecerem iguais na matriz ou o nível não convencer quem decide. Faixas mínima, provável e máxima bastam. Sobre um palpite único e não conferido, não monte perda esperada: informe o palpite, quem o deu e o que falta medir.

- Perda esperada anual = frequência × perda média por evento. Serve para comparar opções, não para prever o ano nem reservar caixa.
- Mostre ao lado a perda do evento ruim. A perda esperada pode caber no orçamento e o evento, não.
- O benefício do controle é a perda esperada antes menos a de depois, contra o custo de operação todos os anos, não só a compra.
- Arredonde. "R$ 487.312" sobre palpites engana; "entre 300 mil e 700 mil" informa.
- Teste a suposição mais fraca: se a recomendação só vale na ponta favorável da faixa, diga.

## Fontes

Verificado em 2026-12-16:

- [NIST IR 8286, Rev. 1 (2025-12)](https://nvlpubs.nist.gov/nistpubs/ir/2025/NIST.IR.8286r1.pdf): inerente, residual-alvo e residual real.
- [NIST SP 800-30, Rev. 1 (2012-09)](https://csrc.nist.gov/pubs/sp/800/30/r1/final): avaliação de riscos; ausência do termo "inerente".

Textos não lidos, sem conteúdo atribuído a eles aqui: ISO 31000:2018 e ISO/IEC 27005:2022 (confirme a edição antes de citar) e Open FAIR, O-RT 3.1 e O-RA 2.1 (2025-05).
