---
name: data-protection-engineering
description: "Proteção de dados pessoais em produtos: minimização, retenção, exclusão e mascaramento em aplicações, integrações, pipelines e IA. Use ao implementar ou revisar; não para parecer jurídico."
---

# data-protection-engineering

Aplique primeiro o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Contexto de aplicação

Identifique categorias, finalidade, fontes, destinos, períodos de retenção e responsáveis. Localize dados também em logs, caches, embeddings e ambientes de teste.

## Procedimento

1. Defina minimização, controle de acesso, criptografia, segregação e mascaramento conforme o fluxo. Aplique políticas de retenção, descarte, cópias e exportação com as funções responsáveis.
2. Confirme que trabalhadores assíncronos, caches e integrações respeitam revogação, atualização e exclusão quando aplicáveis. Cubra falhas parciais, restauração e caminhos alternativos.
3. Em pedidos de exclusão com possível guarda fiscal, separe os dados operacionais que podem ser excluídos dos registros que já integram documentos fiscais ou outra guarda obrigatória confirmada. Exclua o que não foi transmitido ou incorporado quando não houver obrigação de conservar. Retenha apenas o necessário, com finalidade, fundamento, prazo e acesso restrito validados pelo responsável fiscal/jurídico. Retire esses dados do uso operacional e teste que sincronização e restauração não os reintroduzem. Informe ao titular o que foi excluído, o que permanece, motivo e prazo ou critério de descarte, sem repetir identificadores. No Brasil, confirme a exceção aplicável com o responsável competente. [LGPD, arts. 16 e 18](https://planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm)
4. Valide com dados sintéticos e evidência de ciclo de vida. Encaminhe interpretação jurídica e exceções ao responsável competente.

## Evidência de aceite

Adicione inventário de superfícies derivadas, versão de evento, expiração, confirmação por destino e verificação do que resiste à restauração.

Quando a exclusão local preceder a revogação em um provedor, verifique se a fila continua capaz de concluir após perder o vínculo local. Retenha apenas a referência opaca necessária, com acesso e prazo definidos. Teste que uma atualização já reservada não cancela a revogação mais recente e que os dados residuais saem da fila quando a revogação é confirmada.

## Deliverables

Use o relatório compartilhado. Mapa de dados, controles e testes de acesso, retenção e descarte, com exceções e dependências.
