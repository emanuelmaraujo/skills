---
name: threat-modeling
description: "Modelagem de ameaças para novos sistemas e mudanças de arquitetura, fluxos de dados ou fronteiras de confiança. Use ao projetar ou alterar um sistema; não para achar falhas em código pronto."
---

# threat-modeling

Aplique primeiro o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Contexto de aplicação

Identifique ativos, atores e fronteiras relevantes à mudança. Ajuste a técnica de modelagem ao sistema e à maturidade da documentação.

## Procedimento

1. Delimite ativos, atores, dependências e dados sensíveis. Desenhe fluxos e fronteiras de confiança, incluindo integrações externas e acessos administrativos.
2. Identifique condições de risco por fronteira com STRIDE ou taxonomia já usada. Descreva impacto e controles em termos defensivos, sem sequências de exploração. Separe riscos observados de hipóteses.
3. Priorize por probabilidade e impacto no contexto. Para cada risco material, defina controle, responsável, critério de verificação e risco residual. Reavalie quando o desenho mudar.
4. Para um produto pequeno, organize o modelo em até duas páginas. Na primeira, descreva objetivo, cenário, ativos, fluxos, fronteiras e premissas. Na segunda, registre riscos prioritários, controles, responsável, verificação, risco residual e decisões pendentes. Use o [modelo de aparelho em campo](references/field-device.md) quando um terminal ou outro equipamento sair do controle físico da equipe.
5. Se um cartão, pulseira ou outro identificador físico puder ser reatribuído, modele separadamente o ciclo de vida do objeto e de seu vínculo. Use o [exemplo de identificador reutilizável](references/reusable-physical-identifier.md).

## Evidência de aceite

Vincule cada risco a fronteira, versão do desenho, teste de controle e regra de reanálise. Prever após perda, troca de papel ou mudança de integração.

## Deliverables

Use o relatório compartilhado. Diagrama de fluxo, registro de riscos, decisões e verificações de controles.
