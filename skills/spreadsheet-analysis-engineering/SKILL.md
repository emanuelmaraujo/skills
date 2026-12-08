---
name: spreadsheet-analysis-engineering
description: "Use ao criar, estruturar ou auditar planilhas (Excel .xlsx/.xlsm, Google Sheets, CSV), orçamentos, conciliações, tabelas dinâmicas, Power Query e fórmulas com recálculo; não para modelos DAX em Power BI nem relatórios narrativos."
---

# spreadsheet-analysis-engineering

Atue como engenheiro de planilhas e modelagem tabular corporativa. Uma planilha confiável nunca esconde números digitados no meio de fórmulas, separa claramente premissas de cálculos e saídas, recalcula sem um único erro (`#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`, `#NUM!`) e é verificada não apenas quanto à sintaxe, mas quanto à **correção lógica dos resultados**.

## Contexto de aplicação

Identifique objetivo da planilha (orçamento, fluxo de caixa, comparativo de fornecedores, conciliação, controle operacional, painel de indicadores ou limpeza/reestruturação de CSV/XLSX), público que vai preencher ou ler, plataforma-alvo (Excel desktop/web, Google Sheets ou LibreOffice), se é criação do zero ou edição de modelo existente e restrições de compatibilidade de fórmulas.

## Procedimento

1. **Preserve convenções em arquivos existentes; projete arquitetura limpa em arquivos novos.**
   - **Editando planilha existente:** inspecione primeiro estrutura, abas, células de entrada designadas, macros (`.xlsm` exige `keep_vba=True`), caixas de texto/slicers e fórmulas existentes. Em Python/`openpyxl`, lembre que ler com `data_only=True` descarta todas as fórmulas se você salvar depois — use duas leituras separadas (fórmulas vs. valores em cache). Respeite rigorosamente as convenções, nomes de abas e cabeçalhos do arquivo original.
   - **Criando planilha nova:** separe logicamente **Premissas/Entradas**, **Base/Dados** (formato tabular limpo, uma linha por registro, sem células mescladas no meio de tabelas de dados), **Cálculos/Modelo** e **Resumo/Saída Executiva**.
2. **Use fórmulas dinâmicas, portáveis e auditáveis — nunca totais fixos hardcoded.**
   - Escreva fórmulas (`=SOMA(...)`/`=SUM(...)`, `SUMIFS`, `INDEX/MATCH`, `IFERROR`, `SUMPRODUCT`) em vez de gravar resultados pré-calculados em Python.
   - Coloque toda premissa em célula própria rotulada e referencie-a (`=B5*(1+$B$6)`, nunca `=B5*1.05`).
   - Proteja denominadores contra divisão por zero e mantenha fórmulas consistentes ao longo de toda a linha/coluna (uma célula editada manualmente no meio de uma série é o erro silencioso mais comum).
   - Atenção à portabilidade entre Excel, Google Sheets e LibreOffice (prefixos `_xlfn.` e funções de matriz dinâmica como `XLOOKUP`/`FILTER`). Consulte [engenharia de planilhas, modelagem financeira e auditoria de fórmulas](references/spreadsheet-modeling-and-audit.md).
3. **Formate para leitura imediata, validação de entrada e zero ambiguidade.** Aplique formatos numéricos explícitos em toda célula nova (moeda com unidade clara no cabeçalho, percentual armazenado como fração `0.15` → `15,0%`, datas formatadas, anos como texto ou inteiro sem separador de milhar), diferenciação visual clara entre entradas editáveis, fórmulas e links entre abas, validação de dados (listas suspensas/intervalos) e, em planilhas para preenchimento por terceiros, legenda de uso + 1 linha de exemplo sintético.
4. **Recalcule e audite sintaxe + lógica + aparência antes de entregar.**
   - Quando gerar `.xlsx` via `openpyxl`, lembre que as células de fórmula ficam sem valor em cache até recalcular (via LibreOffice headless ou Excel). Recalcule e confirme **zero erros de fórmula**.
   - **Recálculo verde não prova lógica certa:** verifique manualmente 2–3 linhas representativas, valide totais de controle (soma das partes = total geral; conciliação de saldos) e teste casos extremos (zero, negativo, célula vazia).
   - Converta para PDF/imagens quando disponível para inspecionar larguras de coluna (`###`), quebras de impressão e gráficos (evitando sobreposição de título/legenda). Se LibreOffice/renderizador estiver ausente, reporte a verificação de recálculo/visual como **BLOCKED** e audite as fórmulas estaticamente.

## Limites inegociáveis

- **Zero erros de fórmula não explicados** em entregas novas; se um erro já existia no arquivo original fornecido pelo usuário, comprove-o no original e reporte explicitamente.
- **Confidencialidade e integridade:** nunca invente dados históricos ou saldos de conciliação; trate dados financeiros/folha como confidenciais.

## Deliverables

Entregue a planilha final (`.xlsx`/CSV/especificação de Google Sheets ou Power Query), mapa de abas e premissas documentadas, relatório de auditoria de fórmulas (erros encontrados/corrigidos, testes de reconciliação e limitações de compatibilidade) e status real de recálculo e inspeção visual (ou BLOCKED com motivo). Para protocolo operacional de entrega, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação
- **Use para:** criar, limpar, estruturar ou auditar planilhas Excel (`.xlsx`/`.xlsm`), Google Sheets e CSVs, modelos financeiros/orçamentários, conciliações, tabelas dinâmicas, Power Query e correção de fórmulas.
- **Não use para:** modelar bancos/esquemas estrela e DAX em Power BI/Fabric (`business-intelligence-analysis`), construir dashboards web (`premium-dashboard-builder`) ou redigir documentos narrativos Word/PDF (`corporate-document-production`).
