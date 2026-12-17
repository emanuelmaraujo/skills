---
name: api-contract-design
description: "Contratos de API e integrações: esquemas, erros, paginação, idempotência e compatibilidade. Use ao definir ou revisar a interface; não para procurar falhas de segurança."
---

# api-contract-design

Aplique primeiro o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Contexto de aplicação

Identifique consumidores, protocolo e contratos de compatibilidade. Adapte os exemplos ao transporte e ao esquema adotados pelo projeto.

## Procedimento

1. Identifique consumidores, recursos, operações e requisitos do contrato existente. Use o formato do projeto, como OpenAPI para HTTP, esquema de RPC ou contrato de eventos. Documente entradas, saídas, erros e regras de evolução.
2. Defina semântica de erros e, conforme aplicável, status de transporte, paginação estável, limites, campos opcionais, idempotência e evolução sem quebra. Para webhooks, especifique assinatura, versão, retries e deduplicação.
3. Quando o contrato distingue rota inexistente de rota protegida, faça o roteamento reconhecer caminho inexistente e devolver `404` antes do desafio de autenticação da rota. Teste caminho ausente com e sem credencial, rota protegida existente sem credencial e rota existente com acesso permitido. Preserve a política explícita de ocultação de recursos dentro de rotas válidas.
4. Revise exemplos e prove via testes de contrato em casos válidos, inválidos, vazios e legados. Encaminhe a revisão de autorização para api-security-review.

## Evidência de aceite

Torne compatibilidade verificável por matriz cliente × versão, incluindo mudanças semânticas, payloads existentes, cursor e concorrência.

## Deliverables

Use o relatório compartilhado. Contrato, exemplos, análise de compatibilidade e relatos de teste.
