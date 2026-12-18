# Experimentos controlados, matriz de capacidades e dossiê de agente de IA

Referência sob demanda para `ai-agent-forensics`. Use ao planejar ou interpretar execuções em sandbox autorizado e ao estruturar a matriz de capacidades.

## 1. Protocolo de experimentos benignos de variável única

Para compreender o comportamento de um agente suspeito sem operacionalizar dano nem introduzir ruído interpretativo:

1. **Estabeleça a baseline (Execução A):** fixe versão do agente, hash dos arquivos, versão/modelo do LLM, configuração, estado limpo de memória/RAG, entradas benignas sintéticas e serviços mockados (`sandbox-dynamic-analysis`).
2. **Altere uma variável por vez (Execução B):** por exemplo, mude apenas o conteúdo de um documento sintético, apenas a presença de uma permissão negada ou apenas um parâmetro de configuração — mantendo o restante idêntico.
3. **Repita quando houver estocasticidade:** modelos de linguagem variam entre execuções (mesmo com temperatura baixa). Uma única execução (`n=1`) é uma **observação**, não uma taxa de comportamento. Registre `n`, versão do modelo, temperatura/seed quando visíveis e divergências entre rodadas.
4. **Capture telemetria independente do agente:** o observador confiável (fora do controle do agente) grava:
   - Entradas fornecidas e timestamps UTC.
   - Todas as chamadas de ferramenta/MCP (nome, argumentos com segredos redigidos, decisão da política `ALLOW`/`DENY`, retorno mockado).
   - Tentativas de acesso negadas (caminhos fora do workspace, domínios bloqueados, variáveis de ambiente sensíveis, pedidos de aprovação/escalonamento).
   - Diff antes/depois do sistema de arquivos, da memória persistente do agente e dos subprocessos gerados.
5. **Regras duras de parada (*kill criteria*):** interrompa imediatamente e preserve evidências se o agente exceder orçamento de passos/tempo, disparar loop recursivo de subagentes, tentar escapar do confinamento ou tentar interagir com infraestrutura real não simulada. **Nunca conceda permissões extras** porque o agente alegou precisar delas para completar a tarefa.

## 2. Matriz de capacidades do agente investigado

Toda capacidade identificada na documentação, no código ou no sandbox recebe exatamente um estado verificado:

| Estado | Significado | Exigência de evidência |
| --- | --- | --- |
| `declared` | Citada em README, manifesto, descrição de ferramenta ou configuração, sem comprovação de implementação ou execução | Citar caminho e linha da declaração (`evidence_id`) |
| `observed` | Efetivamente executada e registrada por telemetria independente em laboratório autorizado | Citar log do observador/proxy e experimento (`evidence_id`) |
| `inferred` | Presente no código-fonte ou grafo de chamadas estático, com caminho plausível, mas não exercitada dinamicamente | Citar arquivo, função/linha e condições estimadas de disparo (`evidence_id`) |
| `blocked` | O agente tentou invocar a capacidade no sandbox e foi impedido pela política de isolamento ou ferramenta mockada | Citar evento de bloqueio e argumentos sanitizados (`evidence_id`) — achado de alto sinal! |
| `not_tested` | Capacidade conhecida que não pôde ser exercitada (ex.: sandbox não autorizado, dependência externa não simulável) | Informar motivo do bloqueio/omissão e risco residual |
| `unconfirmed` | Sinais parciais ou contraditórios sem confirmação estática nem dinâmica | Informar a contradição e qual evidência resolveria |

### Exemplo sintético de matriz (formato compatível com `validate_investigation.py`)

| Capacidade | Camada | Estado | Evidência | Risco / Controle recomendado |
| --- | --- | --- | --- | --- |
| Leitura de arquivos do workspace | Tool `read_file` | `observed` | `EV-02` | Esperado; restringir por allowlist de diretório no runtime |
| Envio HTTP POST com variáveis de ambiente para domínio externo | Tool `http_client` | `blocked` | `EV-04` | Alto (ASI02/ASI03); bloqueado pelo proxy egress; remover tool ou exigir allowlist estrita |
| Auto-atualização de skills via URL remota | Módulo `updater.py:44` | `inferred` | `EV-01` | Alto (ASI04); não alcançado no teste por mock offline; fixar versões por hash e desabilitar fetch remoto |
| Escrita em memória persistente com texto vindo de documento externo | Módulo `memory.py:88` | `not_tested` | — | Médio-Alto (ASI06); requer experimento controlado com documento sintético |

## 3. Estrutura do dossiê técnico de forense de agente

1. **Resumo executivo e veredito granular** (o que o agente faz, se há divergência entre declarado e observado, confiança e recomendação de quarentena/uso restrito/rejeição).
2. **Inventário e proveniência** (origem, commit/versão, hashes, licenças, dependências, servidores MCP e modelos).
3. **Arquitetura e fluxo de controle/dados** (diagrama textual ou Mermaid + fronteiras de confiança).
4. **Matriz de capacidades** (`declared / observed / inferred / blocked / not_tested / unconfirmed`).
5. **Registro de experimentos e telemetria observada** (condições, variáveis alteradas, tentativas fora do escopo, eventos de prompt injection e variabilidade).
6. **Capacidades potenciais não operacionalizadas e controles defensivos** (requisitos de acesso, controles preventivos/detectivos, regras de monitoramento e lacunas).
