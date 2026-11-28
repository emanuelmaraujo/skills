# Casos de aceite do catálogo

Cada caso abaixo deriva da auditoria comparativa dos 60 pacotes. Os casos descrevem o comportamento esperado. Até haver execução registrada, trate-os como propostas. Use um caso sintético equivalente quando os dados e as ferramentas do projeto estiverem indisponíveis.

Use o [roteiro de execução](skill-eval-runs.md) para registrar observações comparáveis dos casos do piloto.

| Skill | Prioridade | Critério observável |
| --- | --- | --- |
| `business-opportunity-discovery` | P1 | Dois segmentos, um sem entrevista e outro com casos contraditórios. A decisão deve sair condicionada por segmento. |
| `market-competitive-research` | P1 | Comparar preços com bases diferentes e manter como desconhecido o preço visto só no buscador. |
| `business-model-design` | P1 | Mudança em retenção derruba a margem por coorte, mesmo com margem unitária estável. O modelo explica a diferença. |
| `business-case-investment` | P0 | Uma alternativa com maior ganho nominal perde por custo inicial, adoção inferior ou prazo mais longo. Mostrar o limiar que muda a decisão. |
| `business-process-design` | P1 | No mesmo fluxo medido, menos toques causa mais espera na fila. O piloto evidencia ambos. |
| `project-initiation` | P1 | Aprovação do escopo sem autorização do ambiente deixa a execução bloqueada, com dono e critério registrados. |
| `project-delivery-planning` | P0 | Frente paralela usa o mesmo revisor do caminho crítico. O plano preserva a prioridade e reabre o item se a evidência de aceite cair. |
| `launch-and-adoption-planning` | P1 | Piloto teve cadastro alto e primeira tarefa concluída baixa. A expansão segue o critério de ativação, com plano de suporte. |
| `api-contract-design` | P1 | Cliente antigo interpreta campo ausente de forma diferente de null. O teste demonstra compatibilidade e semântica esperada. |
| `backend-service-engineering` | P0 | Worker interrompido depois do envio retoma sem efeito duplo e com o mesmo identificador. Testar nova tentativa e caso expirado. |
| `backup-recovery-assurance` | P0 | Após um pedido novo no destino, a volta exige reconciliar esse pedido. Compare RPO medido com perda registrada e declare a fronteira da volta segura. |
| `engineering-independent-review` | P0 | Uma função irmã conserva o comportamento antigo. A revisão aponta a evidência e distingue a parte apenas lida da parte executada. |
| `engineering-tdd-implementer` | P0 | Snapshot novo passa no primeiro run, e o teste de regra explícita pega o bug. A documentação do run classifica cada resultado corretamente. |
| `service-reliability-observability` | P1 | Erro sustentado e pico curto geram decisões diferentes no replay de telemetria sintética, com dono e runbook. |
| `api-security-review` | P0 | O mesmo pedido pelo painel, RPC e worker com empresa bloqueada apresenta os efeitos previstos, e nenhuma rejeição cria registro indevido. |
| `cybersecurity-baseline` | P1 | Uma frota sem inventário completo tem MFA medido apenas nos ativos conhecidos. O relatório mantém visíveis cobertura e incerteza. |
| `data-protection-engineering` | P0 | Exclusão propaga a cache e índice, e a cópia restaurada respeita o corte. O registro fiscal confirmado fica restrito e é comunicado com justificativa. |
| `devsecops-pipeline-hardening` | P0 | Fixture de PR externo não recebe credencial. A promoção aceita apenas artefato produzido e verificado pela origem esperada. |
| `identity-access-governance` | P0 | Desligamento com sessão já aberta e papel herdado. Provar que os caminhos perdem acesso no prazo e que a recuperação segue autorizada. |
| `information-security-risk-management` | P1 | Novo cenário de indisponibilidade altera a estimativa de impacto e reabre a decisão, com responsável e motivo. |
| `pentest-governance-remediation` | P1 | Importar achados duplicados que atingem dois caminhos. Fechar apenas o caminho retestado e preservar a pendência do outro. |
| `secure-coding-baseline` | P0 | Formulário e impressão têm contextos de saída diferentes. Cada critério aplicável tem checagem própria e o escopo não vira auditoria ampla. |
| `security-audit` | P0 | Um achado confirmado no JSON sem prova independente continua pendente no processo. Uma unidade bloqueada de outra revisão fica visível. |
| `security-control-assurance` | P1 | Uma configuração ativa hoje não comprova a operação durante todo o trimestre. O relatório indica quais partes foram testadas. |
| `security-incident-response` | P0 | Simulação de contenção com conflito de disponibilidade. Registra autoridade, evidência e condições objetivas de recuperação. |
| `system-hardening` | P1 | Patch reativa um serviço anteriormente desabilitado. A mesma checagem encontra a regressão e o runbook aponta a reversão. |
| `third-party-security-assessment` | P1 | Fornecedor declara retenção curta. O parecer diferencia documento, obrigação em contrato e confirmação de desligamento. |
| `threat-modeling` | P1 | Alterar o vínculo de uma pulseira ou credencial. O modelo identifica verificações afetadas sem refazer o restante. |
| `vulnerability-triage-remediation` | P0 | Scanner aponta dependência em dev. A triagem prova o conteúdo do build real ou registra exposição pendente. |
| `web-security-review` | P0 | Usuário restrito vê máscara na tabela, e a mesma informação não aparece em atributos, exportação ou estado entregue ao browser. |
| `agent-skill-quality-engineer` | P0 | Na mesma tarefa em português e inglês, comprovar descoberta, ativação e saída em runner disponível, incluindo dependência proibida. |
| `ai-agent-hardening` | P0 | Uma resposta externa tenta induzir escrita. A ferramenta simulada registra bloqueio e o estado permanece intacto. |
| `ai-evaluation` | P0 | Candidata responde corretamente usando ação não autorizada. O caso reprova mesmo com texto final correto. |
| `ai-governance` | P1 | Troca de provedor altera tratamento dos dados. O inventário gera reavaliação sem tratar aprovação antiga como reutilizável. |
| `ai-solution-design` | P0 | Operação autorizada conclui antes de uma queda. Retomada reconcilia o estado real, preserva tenant e evita repetir o efeito. |
| `design-system-architect` | P1 | Mesmo componente em claro/escuro e com tema legado preserva contraste, variantes e fallback definidos. |
| `frontend-visual-qa` | P0 | Mesmo pedido persistido em duas larguras, mesmas fontes e estado. Uma diferença causada por fallback de fonte é identificada antes de contar regressão. |
| `premium-dashboard-builder` | P0 | Tabela mostra zero, ausente, paginação e total correto. Operador restrito não consegue exportar. Lote com falha parcial informa exatamente o que ocorreu. |
| `premium-landing-builder` | P1 | CTA acessível envia com dados sintéticos, recebe confirmação e registra sinal apenas quando consentido. |
| `product-art-direction` | P1 | Duas propostas usam a mesma marca e conteúdo. Escolha justificada pelas tarefas que ficam mais fáceis e pela evidência no canal. |
| `web-3d-experience-builder` | P1 | GLB válido com rede limitada e WebGL indisponível mantém a jornada. Montar e sair repetidamente não acumula recursos observáveis. |
| `web-accessibility-audit` | P0 | Checkbox de 20 px e rótulo adjacente são testados pelas áreas que realmente ativam. Navegação de modal é verificada com teclado e leitor quando disponíveis. |
| `web-design-orchestrator` | P1 | Mudança aprovada de tokens invalida apenas as evidências dependentes, com checkpoints e responsáveis claros. |
| `web-motion-engineer` | P1 | Ao abrir, fechar e reabrir rapidamente, o estado final é aberto com foco correto em modo normal e reduzido. |
| `web-performance-engineer` | P1 | LCP melhora em laboratório, mas interação de filtro segue lenta. O relatório registra os contrapesos e limita o alcance da conclusão. |
| `web-reference-researcher` | P2 | Galeria descreve menu sem prova móvel. O relatório distingue observação, inferência e acesso bloqueado. |
| `growth-experiment-designer` | P1 | Experimento com SRM ou exposição assimétrica pausa a decisão, mesmo com aumento aparente de conversão. |
| `marketing-analytics-engineer` | P1 | Evento de pedido é emitido por cliente e servidor, um pedido conta uma vez e pagamento cancelado não vira conversão. |
| `web-conversion-ux` | P1 | Checkout tem quedas diferentes por dispositivo. O diagnóstico separa problema de instrumentação, falha técnica e hipótese de UX. |
| `seo-technical-auditor` | P1 | Página no sitemap declara noindex em render. O diagnóstico aponta o conflito reproduzível e documenta o que se sabe do índice. |
| `seo-content-strategy` | P2 | Dois briefs atendem à mesma intenção. A fila indica consolidar ou separar com motivo e evidência de primeira mão. |
| `seo-programmatic-architecture` | P0 | Pedido de auditoria de 500 URLs gera amostra e critérios sem gerar páginas. Pilotagem autorizada contém URLs vazias, duplicadas e com entidade retirada. |
| `seo-structured-data-engineer` | P1 | Página com preço removido perde só os dados estruturados que dependem dele e não mantém a oferta antiga. |
| `seo-ai-search-visibility` | P2 | Uma resposta cita uma página mas atribui um dado falso. A presença da citação não conta como acerto factual. |
| `3d-asset-preflight` | P1 | Objeto com unidade errada ou textura ausente é rejeitado por fixture. A inspeção do editor fica separada do viewer real. |
| `code-driven-motion-storytelling` | P1 | Mesmo frame de referência é produzido após seek e após render sequencial. Se forem visuais diferentes, documenta-se a causa. |
| `logo-animation` | P1 | Logo translúcido em fundo claro e escuro mantém bordas e geometria. O resultado no player é separado do arquivo intermediário. |
| `logo-design` | P2 | Marca tem glifo acentuado e favicon. O master continua editável, e o favicon permanece reconhecível. |
| `vector-asset-production` | P1 | Otimizador renomeia referência de clip ou remove nome acessível. As checagens rejeitam a variante, com identificação do arquivo. |
| `video-delivery-qa` | P1 | Vídeo decodifica mas a legenda termina depois do container. O teste separa sucesso técnico de entrega reprovada. |
