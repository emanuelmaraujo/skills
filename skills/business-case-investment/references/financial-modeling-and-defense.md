# Modelagem Financeira e Defesa de Investimentos

Referência sob demanda para `business-case-investment`. Use apenas os instrumentos proporcionais ao porte e à reversibilidade da decisão.

## 1. Taxonomia de custos (TCO completo)

Evite comparar apenas preço de licença ou valor de aquisição. Organize os custos por natureza contábil e fase:

| Componente | Natureza típica | Erros comuns a evitar |
| --- | --- | --- |
| Aquisição, implantação, migração e integração | CAPEX ou projeto pontual | Esquecer horas internas da equipe, migração de dados históricos e operação paralela |
| Assinatura, suporte, nuvem e manutenção anual | OPEX recorrente | Ignorar faixas de volume, reajuste contratual anual e licenças adicionais por perfil |
| Treinamento, comunicação e curva de queda inicial | OPEX / transição | Assumir produtividade de 100% no dia 1 |
| Custo de saída e encerramento do legado | Contingente / fim de ciclo | Ignorar multas, retenção de dados históricos ou desativação do sistema antigo |

## 2. Hierarquia de benefícios (anti-dupla contagem)

1. **Economia direta em caixa (Hard savings):** despesa que efetivamente deixa de sair do orçamento (ex.: desligamento de contrato antigo, redução de horas extras pagas, corte de multas ou perdas recorrentes medidas).
2. **Receita ou margem incremental:** aumento comprovável de vendas, retenção ou ticket, sempre líquido de custos variáveis e inadimplência.
3. **Evitação de custo (Cost avoidance):** gasto futuro já orçado ou inevitável que deixa de ser necessário (ex.: evitar contratação adicional diante de crescimento comprovado de demanda). Declare explicitamente que **não reduz o orçamento atual**, apenas contém crescimento.
4. **Capacidade liberada (Soft savings):** horas economizadas por equipe existente. **Invariante:** nunca some horas economizadas diretamente ao fluxo de caixa como se fossem dinheiro livre, a menos que haja plano explícito de redução de custo ou realocação para entrega com valor mensurável.
5. **Redução de risco e conformidade:** impacto financeiro evitado × variação de probabilidade, ou requisito regulatório obrigatório (onde o critério vira menor TCO com conformidade garantida).

## 3. Escolha do indicador financeiro

| Situação | Indicadores mais úteis | Cuidado interpretativo |
| --- | --- | --- |
| Iniciativa curta (< 12 meses) ou baixo desembolso | Payback simples, fluxo incremental e custo evitado | Não force VPL complexo quando os dados são ordens de grandeza |
| Projeto plurianual (2–5 anos) ou comparação CAPEX vs. OPEX | VPL (NPV), TIR (IRR), Payback descontado e TCO acumulado | Declare a taxa de desconto (WACC ou taxa mínima de atratividade da organização) e o horizonte igual para todas as opções |
| Projeto regulatório ou de continuidade obrigatória | TCO comparativo, custo de não conformidade e risco residual | O retorno pode ser negativo em caixa; a decisão é sobre a opção mais eficiente e resiliente |

## 4. Sensibilidade e ponto de virada (Break-even)

Um business case maduro responde antes que a diretoria pergunte:
- **Qual variável derruba o caso?** Teste adoção (-30%), atraso de implantação (+3 meses), custo de manutenção (+20%) e reajuste de fornecedor.
- **Qual é o limiar mínimo para empatar?** Ex.: "Mesmo que apenas 45% da redução de retrabalho esperada se realize, o projeto se paga em 14 meses."
- **Custo de não agir (Do-nothing baseline):** estime a tendência real do problema nos próximos 12–36 meses (crescimento de chamados, degradação de SLA, custo de manutenção de legado, exposição regulatória).

## 5. Defesa executiva e preparação para objeções

Estruture a apresentação em ordem de decisão:
1. **Decisão pedida e tese em 1 parágrafo (BLUF):** quanto custa, o que resolve, retorno esperado e risco principal.
2. **Por que agora e o custo de adiar:** consequência concreta de postergar 6–12 meses.
3. **Opções descartadas:** por que a opção mais barata e o status quo são piores sob os mesmos critérios.
4. **Antecipação de objeções comuns:**
   - *"Por que não fazer internamente?"* → mostre custo de oportunidade da equipe e custo de manutenção em 3 anos.
   - *"Essa economia de horas vai virar redução de despesa?"* → seja honesto; classifique como capacidade liberada e mostre onde ela será absorvida.
   - *"E se a adoção falhar?"* → proponha piloto com critério de parada (kill criterion) antes do desembolso total.

## 6. Anti-patterns

- **Caso "de encomenda":** escolher primeiro a solução preferida e ajustar premissas até o ROI ficar bonito.
- **Assimetria de rigor:** detalhar custos da opção concorrente e omitir custos internos/integração da opção favorita.
- **Confundir receita bruta com margem:** contabilizar 100% da receita incremental ignorando custo variável, impostos e suporte.
- **Ausência de dono pós-aprovação:** aprovar com base em projeção e nunca medir se o benefício se materializou.
