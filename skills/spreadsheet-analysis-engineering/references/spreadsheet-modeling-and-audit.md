# Engenharia de Planilhas, Modelagem Financeira e Auditoria de Fórmulas

Referência sob demanda para `spreadsheet-analysis-engineering`.

## 1. Arquitetura de uma planilha à prova de manutenção

1. **Separação de camadas:**
   - `00_Resumo` (visão executiva, KPIs, gráficos e checagens de controle — zero entrada manual).
   - `01_Premissas` (todos os parâmetros, taxas, câmbio, metas e cenários com fonte, data e unidade explícitas).
   - `02_Dados` (tabela bruta normalizada: 1 linha de cabeçalho único, zero linhas de subtotal no meio, zero células mescladas, colunas com tipo consistente — pronta para Tabela Dinâmica ou Power Query).
   - `03_Modelo` / `04_Conciliacao` (cálculos passo a passo com fórmulas uniformes por coluna/linha).
2. **Convenção visual clássica de modelagem financeira** (salvo quando o arquivo existente já tiver padrão próprio):
   - Texto **azul** (`#0000FF`) para entradas digitadas / alavancas de cenário.
   - Texto **preto** para fórmulas na mesma aba.
   - Texto **verde** (`#008000`) para referências a outras abas.
   - Preenchimento amarelo suave ou borda clara para células onde o usuário deve preencher.
3. **Bloco de checagens automáticas (Check Strip):** crie uma linha/célula no topo do Resumo (`=SE(ABS(Total_Detalhe - Total_Geral) < 0,01; "OK"; "ERRO")`) que valida conciliação, somas de percentuais (= 100%) e ausência de categorias não mapeadas.

## 2. Portabilidade de fórmulas e armadilhas do `openpyxl` / LibreOffice

- **Idioma interno do OOXML:** arquivos `.xlsx` armazenam nomes de funções **sempre em inglês** com vírgula como separador de argumentos (`=SUMIFS(...)`, `=IFERROR(...)`), mesmo quando o Excel do usuário está em português (`SOMASES`, `SEERRO`)! O Excel traduz automaticamente ao abrir.
- **Funções universais (funcionam em qualquer Excel, Google Sheets e LibreOffice sem surpresas):** `SUM`, `SUMIFS`, `COUNTIFS`, `AVERAGEIFS`, `INDEX`, `MATCH`, `IF`, `IFERROR`, `AND`, `OR`, `ROUND`, `SUMPRODUCT`, `NPV`, `IRR`, `PMT`, `MIN`, `MAX`, `EOMONTH`.
- **Funções pós-2007 com prefixo `_xlfn.`:** `TEXTJOIN`, `CONCAT`, `IFS`, `SWITCH`, `MAXIFS`, `MINIFS` exigem prefixo `_xlfn.` ao escrever direto em XML/`openpyxl` ou viram `#NAME?`.
- **Funções de matriz dinâmica (`XLOOKUP`, `FILTER`, `SORT`, `UNIQUE`, `SEQUENCE`):** arquivos gerados por `openpyxl` não escrevem metadados de *spill*; no LibreOffice ou versões mais antigas de Excel, falham ou preenchem só a primeira célula. Prefira `INDEX`/`MATCH` para buscas em `.xlsx` gerados programaticamente e ordene/filtre dados no Python ou Power Query antes de gravar.
- **Armadilhas críticas do `openpyxl`:**
  - `load_workbook(path, data_only=True)` lê valores em cache, mas **apaga todas as fórmulas se salvo** — nunca salve um workbook aberto com `data_only=True`.
  - Fórmulas recém-escritas ficam com cache `None` até recalcular no Excel ou LibreOffice (`soffice --headless --convert-to xlsx` em cópia/script de recálculo).
  - Nomes de abas com espaço exigem aspas simples em fórmulas (`='Premissas 2026'!$B$5`), caso contrário geram `#VALUE!`.
  - Sempre defina `number_format` em toda célula nova (datas sem formato aparecem como números seriais como `46000`; percentuais como `0.15`).
  - Em gráficos gerados via `openpyxl`, configure explicitamente `overlay = False` para título/legenda e eixos visíveis (`delete = False`) para evitar sobreposição.

## 3. Protocolo de auditoria de planilhas existentes

Ao receber uma planilha corporativa para revisar ou consertar:
1. **Mapa de erros:** varra todas as abas buscando `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`, `#NUM!`, referências circulares e células de texto parecendo números (que a `SOMA` ignora silenciosamente!).
2. **Consistência de séries:** compare a fórmula de cada linha/coluna com suas vizinhas para detectar intervalos deslocados (off-by-one), referências relativas que deveriam ser absolutas (`$`) ou números digitados por cima de uma fórmula.
3. **Integridade de conciliação:** cheque se subtotais batem com totais, se há linhas fora do intervalo da `SOMA` (ex.: `SUM(B2:B48)` quando a tabela cresceu até a linha 55!) e se percentuais ponderados foram calculados corretamente (nunca média simples de percentuais!).
4. **Rastreio de Power Query / dados externos:** quando houver etapas repetitivas de limpeza (mesclar arquivos mensais, remover cabeçalhos, padronizar datas/CPFs/códigos, despivotar colunas), documente ou estruture fluxo em Power Query (M) com tipos explícitos e tratamento de colunas ausentes.
