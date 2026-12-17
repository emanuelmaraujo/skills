# Exemplo resolvido: da fila à decisão

Caso sintético: uma distribuidora que opera 24 horas, todos os dias. Os números ilustram o raciocínio; não são referência de mercado.

## 1. Quanto a expedição pode parar

Fatos informados pelo dono do processo:

- Demanda: 100 pedidos por dia. Capacidade normal: 120. Com turno extra: 150.
- Contingência em papel: 30 pedidos por dia.
- Limite aprovado pela direção: a fila precisa estar zerada até 5 dias após a interrupção.

Enquanto o sistema está fora, a fila cresce 100 − 30 = 70 pedidos por dia. A conta supõe papel desde a primeira hora e retomada já na capacidade plena; se o papel começar depois ou a volta for parcial, o RTO máximo diminui. Para uma retomada em `t` dias:

| Opção | Sobra para escoar | Fila zerada em | RTO máximo |
| --- | --- | --- | --- |
| Capacidade normal | 20 por dia | t + 70t ÷ 20 = 4,5t | 5 ÷ 4,5 = 1,11 dia (26,7 h) |
| Com turno extra | 50 por dia | t + 70t ÷ 50 = 2,4t | 5 ÷ 2,4 = 2,08 dias (50 h) |

Erro comum: ler "5 dias" como RTO. Retomando no quinto dia com capacidade normal, a fila só zeraria no dia 22,5.

## 2. O que o caminho até a retomada leva

Um único técnico executa tudo, portanto os tempos se somam.

| Ordem | Etapa | Estimado (h) | Medido (h) |
| --- | --- | --- | --- |
| 1 | Detectar, decidir e mobilizar | 4 | não comprovado |
| 2 | Rede | 3 | não comprovado |
| 3 | Identidade e acesso | 2 | não comprovado |
| 4 | Banco de dados | 6 | 14 |
| 5 | Sistema de gestão | 4 | não comprovado |
| 6 | Integração com transportadora | 3 | não comprovado |
| 7 | Validação por usuário da expedição | 2 | não comprovado |

A soma estimada é 24 h e parecia caber em 26,7 h. Trocando a única etapa medida, o caminho passa a 32 h: não cabe com capacidade normal, mas cabe com turno extra. Um segundo técnico faria a identidade em paralelo ao banco e economizaria só 2 h; 30 h ainda não bastam.

## 3. A dependência que ninguém citou

O atendimento tem RTO de 8 h e usa telefonia (1 h para subir) e validação (1 h), ambas depois da identidade. Logo, a identidade herda o prazo de 8 − 2 = **6 h**, embora ninguém a tenha declarado crítica.

Pela sequência acima, ela fica pronta em 4 + 3 + 2 = 9 h, e o atendimento volta em 11 h. Faltam 3 h. Acelerar o banco não ajuda: ele não está nesse caminho. A saída barata é uma contingência que não dependa da identidade: número alternativo, lista de clientes impressa e aparelhos fora da rede, acionados antes da oitava hora.

## 4. Nota para a direção

> **Decisão pedida:** como cobrir a diferença da expedição (32 h previstas contra 26,7 h toleráveis).
>
> **Recomendação:** deixar o turno extra pré-contratado e autorizar o coordenador da crise a acioná-lo. O limite sobe para 50 h, com 18 h de folga. Em paralelo, orçar a redução do tempo do banco.
>
> **Alternativas:** só reduzir o banco (exige baixar de 14 h para 8,7 h ou menos, sem folga) ou aceitar fila por mais tempo (32 h levam a 6 dias até zerar).
>
> **Incerteza que importa:** seis das sete etapas nunca foram medidas, e os 30 pedidos por dia em papel também não. Se o papel render zero, a fila cresce 100 por dia e o limite com turno extra cai para 40 h.
>
> **Sem decisão:** a organização segue com um plano que, pelos próprios números, não cumpre o limite aprovado.

## 5. O exercício que sai daqui

- **Objetivo que pode falhar:** expedir 30 pedidos em papel em 24 h, sem consultar o sistema, e conciliá-los depois sem diferença de quantidade nem de valor.
- **Surpresa:** o titular da expedição não participa; o suplente conduz.
- **Interrupção:** qualquer risco a pessoas, ou pedido real atrasado além do combinado com o dono.
- **Medidas:** hora de acionamento, pedidos por hora, erros de separação, tempo de lançamento na volta.
- **Se render 18 em vez de 30:** a conta da seção 1 é refeita e a nota volta à direção. O número novo substitui o antigo, com data e origem.
