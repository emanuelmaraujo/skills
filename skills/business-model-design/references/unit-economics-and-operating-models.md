# Economia Unitária e Modelos Operacionais

Referência sob demanda para `business-model-design`.

## 1. Cinco perguntas que testam qualquer modelo de negócio

1. **Por que o cliente escolhe isso em vez de não fazer nada ou usar o substituto atual?** (Proposta de valor real vs. incrementalismo.)
2. **Quanto sobra após pagar o custo direto de entregar mais uma unidade?** (Margem de contribuição positiva antes de escalar!)
3. **Quanto custa trazer um cliente e em quantos meses ele se paga?** (CAC payback e risco de capital de giro.)
4. **O que acontece com o custo e a qualidade quando o volume dobra?** (Gargalos de operação, suporte, fraude/inadimplência ou fornecedores.)
5. **O que protege o modelo contra cópia ou compressão de margem?** (Vantagem real: distribuição, custo de troca, dados/processos, escala local, confiança institucional.)

## 2. Economia unitária por arquétipo

| Arquétipo | Métricas críticas | Armadilhas típicas |
| --- | --- | --- |
| **SaaS / Assinatura** | ARPA, margem bruta, churn de receita (GRR/NRR), CAC, payback em meses, LTV/CAC | Calcular LTV com churn de 2 meses de histórico; ignorar custo de suporte/IA/infraestrutura variável |
| **Serviços / Consultoria** | Margem por projeto/hora, taxa de utilização faturável, custo de pré-venda, dependência de sócio/especialista | Vender hora abaixo do custo real de ociosidade + gestão; escalar receita destruindo margem operacional |
| **Comércio / Operação física** | Margem de contribuição por SKU, giro de estoque, capital de giro, taxa de devolução, custo logístico | Olhar markup bruto e esquecer frete, taxas de meio de pagamento, perdas e desconto promocional |
| **Cooperativas / Serviços financeiros** | Margem financeira líquida, custo de servir por cooperado/conta, inadimplência, retenção/relacionamento, eficiência operacional | Crescer carteira sem precificar risco de crédito ou custo de atendimento presencial/digital |
| **Área interna / Centro de serviços** | Custo por solicitação/usuário, tempo de atendimento, autosserviço vs. escalonamento, disponibilidade | Tratar orçamento de TI/operações como custo fixo opaco sem vincular ao consumo e ao valor por área |

## 3. Alinhamento do modelo operacional (Operating Model)

Um modelo de negócio fracassa se a estrutura interna não o sustenta. Verifique coerência entre:
- **Fluxos de valor (Value streams):** como o pedido vira entrega ponta a ponta.
- **Capacidades críticas (Build vs. Partner vs. Buy):** o que precisa ser diferencial interno vs. o que deve ser comoditizado/contratado.
- **Estrutura de governança e incentivos:** se a equipe comercial é premiada por volume bruto sem olhar margem/retenção, o modelo operacional sabota o modelo de negócio.
- **Plataforma e dados:** sistemas e controles necessários para operar sem heroísmo manual.
