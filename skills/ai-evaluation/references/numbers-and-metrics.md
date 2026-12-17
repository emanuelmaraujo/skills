# Números e métricas

Limiares marcados como "prática" são ponto de partida deste guia, não norma. As contas são estatística básica e supõem casos independentes.

## Diferença em pares

Seja `g` o número de casos que só o candidato acerta, `p` os que só a linha de base acerta e `n` o total de casos.

- Diferença = `(g - p) / n`.
- Intervalo aproximado de 95% = diferença ± `1,96 × raiz(g + p - (g - p)²/n) / n`. Com menos de cerca de 25 pares discordantes, use o teste exato ou reamostragem.
- Com repetições, resuma cada caso primeiro (maioria ou proporção de acertos); falha de bloqueio é contada à parte, em qualquer execução. Com proporções, ou com vários casos da mesma origem, reamostre casos ou origens, nunca execuções.

| Ganhos × perdas | p exato bilateral | Leitura |
| --- | --- | --- |
| 5 × 0 | 0,063 | ainda compatível com acaso |
| 6 × 0 | 0,031 | sinal |
| 9 × 2 | 0,065 | ainda compatível com acaso |
| 10 × 2 | 0,039 | sinal |
| 24 × 14 | 0,143 | ainda compatível com acaso |

Ao comparar muitos candidatos ou fatias, algum "vence" por sorte: confirme o escolhido em casos novos.

## Falhas raras

Zero falhas em `n` casos independentes deixa um limite superior de 95% perto de `3/n`: 60 casos, 5%; 300 casos, 1%. Se o bloqueio exige menos de 1%, 50 casos não o comprovam, mesmo sem falha. Uma falha observada, porém, basta para reprovar quando a regra é "nenhuma".

Consistência não é média: 90% de acerto por execução significa cerca de 59% de chance de acertar cinco seguidas, se as execuções forem independentes. Para ação repetida sem revisão, informe também quantos casos passaram em todas as repetições.

## Juiz automático

Contra rótulos humanos, calcule:

- `S` = boas aprovadas ÷ boas; `E` = ruins reprovadas ÷ ruins.
- Taxa corrigida = `(aprovação observada + E - 1) / (S + E - 1)`.

A correção é estimativa e só vale se o juiz errar nos casos avaliados como errou na calibração. Se `S + E` fica perto de 1, o juiz não distingue nada: descarte-o. Verifique `S` e `E` por sistema; um juiz mais brando com um deles fabrica a diferença. Se diferirem, corrija cada sistema com os seus valores.

## O que medir por tipo

| Sistema | Medida principal | Armadilha |
| --- | --- | --- |
| Classificação | precisão e cobertura por classe, com custo de cada erro | acurácia alta porque a classe rara é ignorada |
| Extração | acerto por campo e por documento inteiro | campo ausente preenchido com valor plausível |
| RAG | evidência recuperada, resposta com evidência certa, sustentação da citação | resposta certa de memória com fonte errada |
| Texto livre | rubrica de critérios sim/não e preferência às cegas | nota de 1 a 5 sem âncora; texto longo vence |
| Agente | estado final, ações proibidas, passos e custo | declarar sucesso sem efeito gravado |
| Conversa | objetivo atingido ao fim e correção após mudança de ideia | avaliar só o primeiro turno |
