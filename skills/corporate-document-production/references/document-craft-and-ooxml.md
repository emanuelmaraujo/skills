# Ofício Documental, Gêneros Corporativos e Engenharia DOCX/PDF

Referência sob demanda para `corporate-document-production`.

## 1. Anatomia por gênero documental

| Gênero | O que precisa estar impecável | Erro clássico a evitar |
| --- | --- | --- |
| **Relatório gerencial / técnico** | Resumo executivo (BLUF) na página 1, metodologia/fontes, achados com evidência, riscos e recomendações numeradas | Enterrar a conclusão na página 14 depois de páginas de histórico |
| **Parecer técnico / gerencial** | Objeto da consulta, fatos verificados, critérios de análise, avaliação de riscos/alternativas, conclusão objetiva e ressalvas (ex.: escopo não jurídico) | Misturar fato verificado com opinião ou deixar recomendação ambígua |
| **Política ou norma interna** | Objetivo, abrangência (a quem se aplica), regras obrigatórias vs. diretrizes, papéis/responsabilidades, processo de exceção, vigência e dono da revisão | Escrever texto vago sem dizer o que é obrigatório, quem aprova exceções e quando vence |
| **Manual / Procedimento** | Pré-requisitos, passos numerados com telas/campos exatos, tratamento de erros/exceções e contatos de suporte | Texto corrido sem etapas claras nem o que fazer quando algo foge do padrão |
| **Ata de reunião / Comitê** | Data, participantes, pauta, **decisões tomadas**, **ações com dono e prazo**, riscos/pendências em aberto (não transcrição literal!) | Transcrever conversa inteira onde ninguém encontra o que foi decidido |
| **Proposta comercial / técnica** | Problema do cliente, escopo e exclusões explícitas, entregáveis e prazos, premissas, investimento/condições, validade e critérios de aceite | Escopo aberto que gera disputa posterior sobre o que estava incluído |
| **Material didático / apostila / guia de estudo** | Objetivos de aprendizagem explícitos, progressão lógica, exemplos resolvidos destacados, quadros de síntese, exercícios com gabarito separado e acessibilidade tipográfica | Bloco denso de texto corrido sem sinalização, sem exemplos concretos ou com respostas coladas ao enunciado |
| **Documento acadêmico / artigo / monografia** | Estrutura científica clara (resumo, introdução, método, resultados, discussão, limitações), tabelas/figuras numeradas e referências rigorosamente verificadas no padrão exigido (ABNT/APA/IEEE) | Formatar citações ou DOIs não verificados; misturar desenho instrucional (`instructional-design`) ou metodologia científica (`academic-evidence-research`) com simples diagramação |

## 2. Coautoria em 3 etapas (para documentos de alto impacto)

1. **Coleta de contexto:** permita que o autor despeje contexto bruto (anotações, atas, e-mails, números), identifique apenas as lacunas que realmente mudam o documento e alinhe estrutura antes de escrever páginas inteiras.
2. **Refinamento iterativo por seção:** valide a espinha dorsal (títulos + tese de cada seção) antes de detalhar texto longo; preserve terminologia e convenções da organização.
3. **Teste do leitor frio (Blind-spot check):** releia o documento pronto como alguém que não participou da discussão — verifique se as perguntas mais prováveis do leitor estão respondidas sem ambiguidade, se toda tabela tem unidade e fonte e se não há contradição entre o resumo e os detalhes.

## 3. Boas práticas técnicas de `.docx` (OOXML) e `.pdf`

### Geração e edição de `.docx`
- **Tamanho padrão no Brasil:** A4 (`210 × 297 mm` = `11906 × 16838 DXA`), salvo se a organização usar Carta (`12240 × 15840 DXA`).
- **Tipografia e paginação:** defina estilos explícitos (`Heading 1/2/3`, corpo, legenda, tabela), ative `keep_with_next` em todos os títulos (evita título sozinho no fim da página) e `cantSplit` / repetição de cabeçalho (`tblHeader`) em linhas de tabelas longas.
- **Tabelas portáveis:** declare larguras explícitas em DXA/cm na tabela e nas células (larguras percentuais frequentemente quebram ao abrir no Google Docs/LibreOffice); use sombreamento limpo (`ShadingType.CLEAR` em `docx-js`) e contraste legível.
- **Listas e quebras:** use numeração/bullets nativos do estilo, nunca caracteres `•` soltos; use quebra de página nativa em vez de dezenas de linhas em branco (`Enter`).
- **Edição de `.docx` existente:** `python-docx` altera texto de parágrafos, mas atribuir `paragraph.text = "..."` apaga formatação mista de runs; altere `run.text` preservando estilos. Ao editar OOXML cru em redlining, nunca reformate/indente XML arbitrariamente e valide que nenhum `<w:ins>`/`<w:del>` ficou fora de esquema. Ao recompactar o ZIP, remova entradas vazias de diretório e nunca use `unzip` inseguro em arquivos de terceiros (prefira extração controlada em Python validando path traversal).

### Geração e inspeção de `.pdf`
- **HTML + CSS `@page` → PDF** (via Chromium headless / Playwright / WeasyPrint) oferece controle tipográfico superior para relatórios executivos, tabelas limpas, gráficos SVG vetoriais e cabeçalho/rodapé consistentes.
- **Inspeção visual obrigatória quando houver renderizador:** converta `.docx` → `.pdf` (LibreOffice headless) e `.pdf` → imagens (`pdftoppm` ou `pymupdf`) e verifique visualmente: margens, alinhamento numérico à direita em tabelas, gráficos nítidos, ausência de overflow horizontal e páginas finais quase vazias.
- **Leitura de PDFs existentes:** se a extração de texto vier vazia ou embaralhada, o PDF pode ser digitalizado (exigindo OCR) ou multicoluna — sempre confirme tabelas extraídas conferindo totais de linhas e colunas.
