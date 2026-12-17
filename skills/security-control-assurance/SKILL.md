---
name: security-control-assurance
description: "Efetividade de controles de segurança: testes, amostras, evidências de conformidade e planos de correção. Use ao comprovar que controles funcionam; não para escolher quais implantar."
---

# security-control-assurance

Aplique primeiro o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Contexto de aplicação

Identifique requisito, período, população, controle e proprietário. Ajuste a amostra ao risco e às evidências disponíveis.

## Procedimento

1. Transforme requisitos em perguntas verificáveis. Defina o que observar, quem consultar e quais evidências são suficientes. Separe desenho do controle, implementação e operação ao longo do tempo.
2. Confronte política com evidência operacional. Registre amostra, data, fonte, exceção e efeito sobre o teste. Minimize dados sensíveis nas evidências.
3. Classifique resultado por requisito, documente lacunas e determine evidência de reteste. Encaminhe aceites de risco para a governança responsável. Use a evidência de `security-audit` como insumo para controles de código, preservando o período da amostra e as limitações de execução e de confirmação.

## Evidência de aceite

Defina universo, critérios de amostragem, validade e retenção da evidência, incluindo exceções e testes compensatórios.

## Deliverables

Use o relatório compartilhado. Matriz requisito × controle × evidência, resultado da amostra e plano de reteste.
