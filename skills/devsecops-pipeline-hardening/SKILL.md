---
name: devsecops-pipeline-hardening
description: "Segurança de CI/CD: scanners, permissões, segredos, SBOM, dependências e proveniência de artefatos. Use ao endurecer um pipeline; não para triar os alertas que ele gera."
---

# devsecops-pipeline-hardening

Aplique primeiro o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Contexto de aplicação

Identifique plataforma de CI, eventos confiáveis, publicação de artefatos e fronteiras de acesso. Traduza os controles para os mecanismos disponíveis na plataforma adotada.

## Procedimento

1. Mapeie eventos, origens de PR, runners, permissões, saídas e fronteiras de confiança. Use permissões mínimas, referências imutáveis para ações e credenciais de curta duração quando suportadas. Isole segredos de código não confiável.
2. Aproveite SAST, SCA e detecção de segredos já adotados. Separe sinais auditáveis de bloqueios, defina tratamento de falsos positivos e mantenha exceções com prazo. Produza SBOM e proveniência quando a cadeia de entrega exigir.
3. Verifique YAML e fluxos de PR, release e rollback em ambiente autorizado antes de promover. Registre a cobertura efetiva.
4. Antes de iniciar uma verificação longa, confira os argumentos contra as validações dos testes e subprocessos acionados pelo orquestrador. Para ambientes descartáveis, valide o formato do identificador, o vínculo com o diretório e a disponibilidade das portas. Confira se o build aceita os caminhos resolvidos das dependências. Se o empacotador restringir a resolução à raiz do projeto, instale as dependências pelo lockfile dentro da worktree. Preserve as validações de isolamento ao corrigir o ambiente.

## Evidência de aceite

Teste fronteira entre build com código não confiável e release privilegiada. Verificar confiança do artefato e do runner, inclusive quando o pipeline usa agente.

## Deliverables

Use o relatório compartilhado. Mudanças de pipeline, matriz de permissões e gates, resultados e lacunas.
