# Síntese de Conhecimento, Deduplicação e Organização Documental

Referência sob demanda para `professional-productivity-management`.

## 1. Síntese confiável a partir de múltiplas fontes

Ao consolidar informações vindas de documentos, atas, e-mails, planilhas ou anotações fornecidas pelo usuário:

### Regras de deduplicação
Quando o mesmo assunto aparece em várias fontes, mescle em um único ponto citando todas as fontes e dando precedência nesta ordem:
1. **Mais autoritativa:** documento/política aprovada ou contrato > e-mail formal de confirmação > ata > mensagem informal de chat.
2. **Mais recente:** para status ou decisões que evoluíram ao longo do tempo.
3. **Mais completa:** a que preserva condições, exceções e números exatos.

### O que NUNCA deduplicar silenciosamente
Mantenha visível como itens distintos ou histórico explícito quando:
- Duas fontes apresentam **números, prazos ou conclusões contraditórias** (aponte o conflito e indique qual fonte precisa confirmar).
- Uma decisão mudou entre versões (mostre a linha do tempo: *em março decidiu-se X; em maio mudou para Y por motivo Z*).
- Pessoas/áreas diferentes registraram perspectivas ou ressalvas divergentes.

### Atribuição e confiança
Marque cada afirmação relevante com origem (tipo de fonte, título/documento, autor quando pertinente e data). Sinalize explicitamente:
- **Confirmado e atual:** fonte oficial recente.
- **Desatualizado / requer checagem:** documento antigo em tema volátil (ex.: preços, políticas, arquitetura em mudança).
- **Inferido / lacuna:** informação ausente nas fontes fornecidas.

## 2. Organização prática de arquivos e base de conhecimento

Bases de conhecimento morrem por dois motivos opostos: caos total ou taxonomia profunda demais com 8 níveis de subpastas. Use princípios simples e duráveis:
- **Estrutura rasa (máximo 3 níveis)** orientada por área/iniciativa ou ciclo de vida (ex.: `01_Governanca`, `02_Projetos`, `03_Operacao_ITSM`, `04_Fornecedores`, `99_Arquivo`).
- **Convenção de nomes ordenável e legível:** `AAAA-MM-DD_Area_Tema_v1` ou `Tema_Status_AAAA-MM` — nunca `final_v2_definitivo_AGORA_VAI.docx`.
- **Fonte única de verdade por artefato:** evite 5 cópias do mesmo procedimento circulando por anexo; aponte link para o documento canônico e mova versões obsoletas para arquivo morto.
- **Metadados mínimos em documentos vivos (wiki/procedimentos):** `Dono`, `Última revisão`, `Próxima revisão ou gatilho de atualização` e `Classificação (Interno / Confidencial)`.
- **Mapa de dependências documentais:** para documentos críticos (ex.: mudança de política, SLA ou preço), anote quais 3–5 documentos/templates relacionados precisam ser atualizados em cascata quando o documento-mãe mudar, evitando deriva silenciosa.
