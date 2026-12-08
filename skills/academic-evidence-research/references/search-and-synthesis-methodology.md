# Formulação de Perguntas, Busca Reproduzível e Verificação de Referências

Use esta referência para planejar perguntas de pesquisa, conduzir buscas auditáveis e garantir que toda citação apresentada tenha proveniência real.

## 1. Escolha do enquadramento de pergunta (sem dogmatismo clínico)

| Natureza da pesquisa | Enquadramento recomendado | Componentes |
| --- | --- | --- |
| Intervenção causal (saúde, educação experimental, políticas públicas) | **PICO / PECO** | **P**opulação, **I**ntervenção (ou **E**xposição), **C**omparador, **O**utcome (desfecho) — opcionalmente **T**empo / **S**tudy design. |
| Mapeamento amplo de campo ou revisão de escopo | **PCC** | **P**opulação, **C**onceito, **C**ontexto. |
| Pesquisa qualitativa ou mista (percepções, processos, barreiras) | **SPIDER** | **S**ample, **P**henomenon of **I**nterest, **D**esign, **E**valuation, **R**esearch type. |
| Engenharia, engenharia de software, sistemas e gestão | **CIMO** | **C**ontexto, **I**ntervenção, **M**ecanismo, **O**utcome. |
| Ciência da computação, algoritmos, benchmarks e IA | **Problema formal + hipóteses rivais** | Tarefa/ambiente, baseline comparável, métricas e condições de contorno, ameaças à validade. |

## 2. Tipos de revisão (não confunda escopo nem rigor)

| Tipo de revisão | Quando usar | Requisitos mínimos | O que NÃO pode afirmar |
| --- | --- | --- | --- |
| **Checagem pontual de evidência** | Verificar uma alegação específica ou localizar estudos-chave | Fontes primárias verificadas, data de acesso e busca por evidência contrária. | Não afirma consenso completo do campo se só examinou poucos estudos. |
| **Revisão narrativa** | Construir panorama conceitual ou histórico de um tema | Transparência sobre critério de seleção, equilíbrio entre perspectivas e limites explícitos. | Não pode ser chamada de "sistemática" nem alegar cobertura exaustiva. |
| **Revisão de escopo (*scoping review*)** | Mapear volume, conceitos, métodos e lacunas de um tema emergente | Protocolo de busca documentado, critérios de inclusão/exclusão e mapa temático (PRISMA-ScR). | Normalmente não faz síntese quantitativa nem avaliação definitiva de efeito causal. |
| **Revisão sistemática** | Responder pergunta específica com máxima transparência e mínima seleção enviesada | Protocolo prévio, busca multi-base reproduzível, triagem documentada (**PRISMA 2020**), avaliação formal de risco de viés e síntese estruturada (com ou sem meta-análise). | Nunca fabricar contagens PRISMA ou omitir exclusões em texto completo. |

## 3. Protocolo de busca bibliográfica reproduzível

Registre sempre um **Log de Busca** mínimo contendo:
1. **Bases consultadas** (escolhidas pelo domínio: PubMed/MEDLINE, OpenAlex, Crossref, Semantic Scholar, arXiv, IEEE Xplore, ACM Digital Library, ERIC, SciELO, Cochrane Library, etc.).
2. **Data exata da busca** e recortes aplicados (anos, idiomas, tipo de documento).
3. **Expressão de busca** (termos controlados como MeSH quando aplicável + palavras-chave em texto livre, operadores booleanos `AND`/`OR`/`NOT` e truncamentos).
4. **Critérios de inclusão e exclusão** explícitos antes da triagem.
5. **Reconciliação PRISMA 2020** (quando sistemática):
   - *Registros* identificados por base → duplicatas removidas → registros triados (título/resumo) → *relatórios* buscados em texto completo → relatórios não recuperados → relatórios avaliados quanto à elegibilidade (com **motivo de exclusão** por categoria) → *estudos* efetivamente incluídos (lembrando que um mesmo estudo pode gerar múltiplos relatórios/artigos).
6. **Limites de busca em ambientes de agente:** buscas web ranqueadas e trechos/abstracts **não equivalem** a triagem de texto integral em bases indexadas. Declare sempre o que foi lido em texto completo vs. apenas resumo (*abstract*).

## 4. Verificação de DOI e integridade de referências

Regras estritas para eliminar citações fabricadas ou corrompidas:
- **Nunca cite um artigo apenas porque "parece existir" na memória paramétrica.**
- Verifique ao menos: **DOI resolúvel** (ou identificador primário: PMID, arXiv ID, ISBN/URI oficial), **título exato**, **autores principais**, **ano** e **veículo** (periódico, conferência ou repositório de preprints).
- **Status obrigatório de cada referência quando o acesso for parcial:**
  - `VERIFICADA (texto completo)` — fonte primária acessada e lida integralmente;
  - `VERIFICADA (metadados/abstract)` — DOI/registro confirmado, mas análise limitada ao resumo (declarar limitação);
  - `PREPRINT (sem revisão por pares confirmada)` — sinalizar explicitamente (arXiv, bioRxiv, SSRN, OSF);
  - `NÃO VERIFICADA / BLOQUEADA` — sem acesso à rede ou atrás de paywall; **não** afirmar resultados numéricos específicos do artigo não lido.
- **Checagem de retratações e correções:** em estudos clínicos, psicológicos ou de alto impacto decisório, verifique se há retratação, expressão de preocupação ou errata conhecida quando houver acesso a bases/web.
