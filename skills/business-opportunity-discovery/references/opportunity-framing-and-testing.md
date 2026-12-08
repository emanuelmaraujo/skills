# Enquadramento de Oportunidades e Desenho de Testes

Referência sob demanda para `business-opportunity-discovery`.

## 1. Jobs-to-be-Done (JTBD) e Árvore de Oportunidades

- **Enquadre o trabalho, não a funcionalidade:** *"Quando [situação concreta], quero [progresso buscado], para conseguir [resultado real]"*. Isso impede pular direto para "precisamos de um app/dashboard/IA".
- **Árvore de Oportunidades (Opportunity Solution Tree):** conecte **Resultado desejado** → **Oportunidades (dores/necessidades reais observadas)** → **Soluções candidatas** → **Testes de premissa**. Nunca gere apenas uma solução por oportunidade; compare ao menos uma opção de processo/operação contra uma opção tecnológica.

## 2. Entrevistas ancoradas em comportamento passado

Perguntas hipotéticas produzem viés de cortesia. Prefira fatos recentes:
- *"Me conta a última vez que isso aconteceu. O que você fez passo a passo?"*
- *"Quanto tempo levou e onde travou?"*
- *"O que você já tentou fazer para resolver ou contornar hoje?"* (Se a pessoa nunca tentou contornar ou improvisar, a dor pode ser menor do que parece.)
- *"O que aconteceu quando deu errado na última semana?"*

## 3. Mapa de premissas críticas (Impacto × Incerteza)

Classifique as premissas ocultas em quatro categorias antes de gastar tempo construindo:
1. **Desejabilidade / Valor:** o problema realmente dói com frequência suficiente?
2. **Usabilidade / Adoção:** quem precisa mudar de rotina consegue e quer usar no dia a dia?
3. **Viabilidade operacional/técnica:** temos dados, integrações, permissões e capacidade para sustentar?
4. **Viabilidade econômica/regulatória:** o ganho paga o custo contínuo e respeita conformidade/LGPD?

Priorize testar primeiro as premissas de **alto impacto se estiverem erradas** e **alta incerteza atual**.

## 4. Escada do menor teste viável (do mais barato ao mais caro)

1. **Inspeção de registros existentes** (chamados, retrabalho, logs, planilhas, cancelamentos): horas, sem incomodar usuários.
2. **Observação direta (shadowing) + entrevista do último caso:** 1–3 dias; revela gambiarras invisíveis em relatórios.
3. **Teste manual / concierge (executar o serviço "na mão" para um pequeno lote de casos reais):** prova se o resultado resolve a dor antes de construir software ou automação.
4. **Protótipo clicável ou formulário piloto com grupo restrito:** mede fricção real com limiar explícito de sucesso/falha.

## 5. Critérios objetivos de decisão (Avançar / Ajustar / Encerrar)

Defina **antes** do teste o limiar que muda a decisão — por exemplo: *"Avançar para piloto se ≥ 60% dos casos observados tiverem retrabalho acima de 15 min e os usuários adotarem o novo fluxo por 2 semanas sem voltar à planilha antiga."* Sem limiar prévio, qualquer resultado é reinterpretado como sucesso.
