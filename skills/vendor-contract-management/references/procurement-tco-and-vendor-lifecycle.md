# Compras, TCO, Ciclo de Vida de Fornecedores e Estratégia de Saída

Referência sob demanda para `vendor-contract-management`.

## 1. Matriz ponderada de propostas (sem viés de preço de entrada)

Defina pesos antes de receber as cotações. Exemplo adaptável por criticidade:
- **Aderência funcional e operacional (25–35%):** resolve os casos críticos reais (incluindo exceções e integrações locais), comprovado em demo/PoC com dados sintéticos realistas — não apenas "sim" em planilha.
- **TCO em 36 meses e previsibilidade comercial (25–35%):** custo total normalizado, regra de reajuste (IPCA/IGP-M/teto), custo por novo usuário/ramal/transação e ausência de taxas surpresa.
- **SLA, suporte e confiabilidade comprovada (15–25%):** tempo de resposta e solução por severidade, atendimento no idioma/horário necessário, histórico de estabilidade e referências verificáveis.
- **Segurança, privacidade e portabilidade/saída (15–20%):** evidências verificadas via `third-party-security-assessment`, propriedade e formato de exportação dos dados, condições de rescisão.

**Armadilha comum:** dar peso baixo para implantação/migração e escolher o fornecedor mais barato na mensalidade que depois cobra caro por cada mudança, suporte ou integração.

## 2. Anatomia do TCO contratual (o que os vendedores deixam no rodapé)

Para cada proposta (ex.: telefonia corporativa, link redundante, ERP, plataforma SaaS), pergunte e normalize:
1. Taxa de setup, portabilidade, hardware/comodato e horas de implantação.
2. Licenças base + módulos "opcionais" que na prática são obrigatórios (SSO, logs de auditoria, API, ambiente de homologação, suporte prioritário).
3. Franquias e tarifas de excedente (minutos, armazenamento, chamadas de API, usuários extras).
4. **Reajuste anual e gatilho de renovação automática:** prazo de aviso prévio para cancelar (30, 60 ou 90 dias antes do vencimento) e teto de reajuste na renovação.
5. **Custo de saída:** fidelidade/multa proporcional, devolução de equipamentos, extração de dados históricos e operação paralela na migração.

## 3. Racionalização de gastos e ciclo de compras

Em auditorias periódicas de fornecedores e SaaS:
- **Pareto de categorias (80/20):** identifique os 20% de categorias que concentram ~80% do desembolso e os maiores crescimentos ano contra ano.
- **Clusters de função duplicada:** mapeie ferramentas sobrepostas (ex.: múltiplos sistemas de monitoramento, assinatura eletrônica, formulários ou comunicação). Calcule economia líquida = *gasto atual do grupo − gasto do vencedor − custo de migração*.
- **Gargalo do ciclo de compras (Teoria das Restrições):** meça tempo pedido → aprovação → revisão jurídica/segurança → contratação; geralmente 1–2 etapas travam tudo.
- **Proteção Tier-1:** nunca elimine redundância em serviços críticos (ex.: links de internet, processamento essencial) só para reduzir preço sem plano de contingência documentado.

## 4. Scorecard periódico de fornecedores (QBR)

Avalie fornecedores relevantes trimestral ou semestralmente com evidência real:
- **Cumprimento de SLA:** meta vs. realizado no último mês e trimestre, tendência (melhorando/estável/piorando) e verificação de **elegibilidade a créditos/descontos contratuais** quando houver reincidência.
- **Qualidade de suporte e entregas:** tempo de resolução real (P90, não só média), chamados reabertos e cumprimento de prazos combinados.
- **Uso de licenças e valor realizado:** percentual de licenças ativas nos últimos 60–90 dias; redimensionamento antes da renovação.
- **Veredito operacional:**
  - **MANTER:** desempenho consistente e custo competitivo — negociar proteção de reajuste na renovação.
  - **REVISAR:** degradação de SLA, suporte lento ou escalada de preço — abrir plano de ação com prazos em QBR antes de renovar.
  - **SUBSTITUIR:** falha recorrente, risco estrutural ou custo fora de mercado — iniciar pesquisa de substitutos com 4–6 meses de antecedência.

## 5. Checklist operacional de estratégia de saída (Exit Readiness)

Para todo contrato crítico, mantenha respondido antes de assinar ou renovar:
- Quem detém a propriedade legal dos dados gerados e históricos (confirmar com jurídico)?
- Em qual formato estruturado (CSV, JSON, SQL, API aberta) os dados são exportados ao encerrar — e há custo extra?
- Qual o período de assistência à transição (ex.: 30–90 dias em modo leitura/migração)?
- Como revogar credenciais, integrações, chaves e suboperadores no encerramento (LGPD)?
- Qual o tempo realista para migrar para o plano B?
