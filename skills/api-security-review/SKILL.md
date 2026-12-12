---
name: api-security-review
description: "Segurança de APIs: revisão defensiva de autorização por recurso, separação de tenants, exposição de dados e limites operacionais, em código e configuração. Use ao revisar uma API existente."
---

# api-security-review

Aplique primeiro o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Contexto de aplicação

Identifique protocolo, identidades, fronteiras de confiança e fonte de autorização. Ajuste a revisão aos controles e à exposição reais da API.

## Procedimento

1. Mapeie rotas, identidades, papéis, tenants e campos expostos. Trace o controle efetivo no servidor ou banco. Inclua RPCs alcançáveis, funções `SECURITY DEFINER`, grants e políticas RLS no mapa da API, e procure funções irmãs e chamadas indiretas. Use o [checklist de caminhos e consistência](references/tenant-path-review.md) para estados de empresa e efeitos persistentes.
2. Confira se permissões são verificadas no servidor por recurso, campo e ação. Revise consumo de recursos, integrações externas, proteção de segredos e consistência dos registros.
3. Reporte com arquivo, linha, condição, impacto e correção. Valide controles em testes normais com dados sintéticos e identidades de teste. Classifique como hipótese quando faltar evidência. Quando a auditoria atravessar API, agentes, CI ou outras fronteiras, use `security-audit` para unificar cobertura e confirmação dos achados.

## Evidência de aceite

Cruze identidade e tenant, objeto, campo, operação, caminho indireto e efeito pretendido. Verifique a recusa e a ausência de mutação indevida sob os mesmos dados sintéticos. Registre via assistida, RPC ou worker como caminho independente quando aplicável.

## Deliverables

Use o relatório compartilhado. Matriz caminho × estado da empresa quando aplicável, controles efetivos, achados priorizados, correções e evidência de regressão.
