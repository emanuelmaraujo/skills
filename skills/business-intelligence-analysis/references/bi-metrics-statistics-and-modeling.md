# KPIs, Diagnóstico Estatístico e Modelagem Semântica (BI)

Referência sob demanda para `business-intelligence-analysis`. Os princípios aplicam-se igualmente a Power BI/Fabric, SQL, Python, Looker, Metabase ou Excel analítico.

## 1. Desenho de KPIs, OKRs e Balanced Scorecard

### Critérios de seleção de um KPI
Um indicador só entra no painel principal se passar em seis testes:
1. **Reflete o objetivo real** (se for proxy, explicite onde pode enganar).
2. **Muda uma decisão concreta** na cadência em que é revisado (diária, semanal, mensal ou trimestral).
3. **Tem sinal na velocidade certa** (retenção anual não serve para revisar um piloto semanal sem indicadores antecedentes / leading indicators).
4. **É influenciável** (ou está ligado a drivers operacionais concretos que a equipe controla).
5. **É calculável de forma repetível** sem retrabalho manual frágil todo mês.
6. **Possui guardrail contra manipulação:** todo KPI de volume/velocidade precisa de contrapeso de qualidade/custo/margem.

### Dicionário mínimo por métrica (evita "dois números diferentes na reunião")
- Nome oficial e dono de negócio.
- Fórmula exata (numerador, denominador, tratamento de nulos/zeros e janela temporal).
- Grão e fonte canônica (tabela/sistema de origem).
- Exclusões obrigatórias (ex.: contas de teste, cancelamentos no mesmo dia, transferências internas).
- Cadência de atualização e guarda de reconciliação (como confere com o financeiro/ERP).

## 2. Diagnóstico de variação de métricas (por que mudou?)

Siga esta sequência antes de propor hipóteses de negócio:
1. **Reconcilie definição e frescor:** a queda aconteceu mesmo, ou houve atraso de carga, mudança de filtro, duplicação de join ou mudança na regra de cálculo?
2. **Fixe a linha de base:** compare com mesmo período do ano anterior (YoY) ou média móvel de 4 semanas para isolar sazonalidade (dia da semana, fechamento de mês, feriados).
3. **Decomponha matematicamente:**
   - Em taxas ($A / B$), verifique se variou o numerador, o denominador ou ambos.
   - Teste **Efeito Mix vs. Efeito Interno (Paradoxo de Simpson):** uma taxa agregada pode cair mesmo quando *todos* os segmentos melhoraram, simplesmente porque cresceu a participação de um segmento com taxa-base menor.
   - Rankeie os maiores contribuidores (Pareto: quais 3 unidades, produtos, canais ou clientes explicam >70% da variação?).
4. **Inspecione a distribuição, não só a média:** sempre compare média, mediana (p50), IQR (p25–p75) e cauda (p90/p99). Um único cliente ou evento extremo desloca a média e engana a gestão.

## 3. Armadilhas estatísticas comuns em dados corporativos

- **Viés de sobrevivência:** analisar apenas clientes ativos ou projetos concluídos ignorando quem cancelou ou falhou.
- **Comparações múltiplas (p-hacking acidental):** cortar uma tabela em 40 segmentos até achar um "estatisticamente diferente" por puro acaso.
- **Significância estatística ≠ relevância prática:** com 500 mil linhas, uma variação de 0,1% dá $p < 0{,}01$, mas pode ser irrelevante financeiramente.
- **Falácia ecológica:** atribuir uma média de agência/região ao comportamento de cada indivíduo.

### Interpretação de evidências estatísticas e resultados científicos
Ao interpretar estudos empíricos, relatórios técnicos ou experimentos para embasar decisões analíticas:
- **Exija tamanho de efeito e intervalo de confiança (IC 95%), nunca apenas *p*-valor:** um *p*-valor isolado não informa magnitude, precisão nem probabilidade de a hipótese nula ser verdadeira. Avalie se os extremos do IC ainda justificam a decisão prática.
- **Verifique poder estatístico e tamanho amostral:** ausência de significância em amostra pequena ($p > 0{,}05$) não prova ausência de efeito; inversamente, amostras enormes tornam irrelevâncias "significativas".
- **Traduza mudanças relativas para escala absoluta:** *"queda de 50%"* pode significar ir de 40% para 20% ou de 0,2% para 0,1%.
- **Questione validade externa e confundidores:** resultados obtidos em amostra ou contexto restrito não se generalizam automaticamente para outra operação. Para revisões bibliográficas sistemáticas, avaliação formal de ensaios/meta-análises e verificação de DOIs, encaminhe para `academic-evidence-research`.

## 4. Modelagem dimensional e semântica (Power BI / Fabric / SQL)

Princípios transferíveis de modelagem analítica de alta qualidade:
- **Esquema Estrela (Star Schema):** separe tabelas **Fato** (eventos/medições numéricas no menor grão necessário) de tabelas **Dimensão** (quem, o quê, onde, quando — usadas para filtrar e agrupar). Evite tabelões únicos desnormalizados (flat tables) em modelos reutilizáveis ou relacionamentos muitos-para-muitos bidirecionais sem justificativa rigorosa.
- **Tabela Calendário dedicada:** sempre use uma tabela de datas contínua marcada como tabela de data para cálculos de inteligência temporal (YTD, MoM, YoY, dias úteis).
- **DAX e SQL limpos:**
  - Prefira **medidas explícitas** (`DIVIDE(numerador, denominador, 0)` em DAX; `NULLIF(denom, 0)` em SQL) em vez de colunas calculadas pesadas ou agregações implícitas.
  - Mantenha transformações estruturais o mais próximo possível da fonte (SQL / Power Query com query folding) para reduzir memória e tempo de atualização.
- **Segurança (RLS) e validação:** teste permissões em nível de linha com perfis reais ou simulados, confira totais do modelo contra o sistema de origem (reconciliação de controle) e verifique se subtotais batem com o total geral.
