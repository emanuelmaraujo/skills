# Evidência de descoberta, ativação e execução

Medições de 2026-12-03 no Windows 11, com Claude Code, Codex e Antigravity. Gemini CLI não estava instalado e não foi medido. Cada célula é uma execução (n=1): uma diferença de um caso está dentro da variação entre execuções.

| Arquivo | Nível | Conteúdo |
| --- | --- | --- |
| [`discovery.json`](discovery.json) | 1–3 | `doctor --probe`: instaladas, descobertas, duplicadas e ausentes por agente |
| [`activation.json`](activation.json) | 4 | Suíte de seleção nas revisões `current` (main) e `improved` (esta branch) |
| [`execution.json`](execution.json) | 5–7 | Suíte de execução sem a biblioteca (`none`), com a `current` e com a `improved` |

Os logs brutos ficam fora do git porque contêm caminhos locais. Os resumos guardam a revisão, o agente, o status, o tempo, os tokens informados por cada fornecedor, as skills e referências lidas, os sinais de processo e o resultado da checagem oculta.

## Como foi medido

- **Descoberta.** No Claude Code, pelo evento `init` de `claude -p`. No Codex, por `codex debug prompt-input`, sem chamar o modelo. No Antigravity, o modelo lista as próprias skills, o que é menos confiável.
- **Seleção.** São 18 pedidos que nunca citam a skill (16 devem ativar uma skill e 2 não devem ativar nenhuma). Cada pedido roda numa pasta git vazia, só com ferramentas de leitura. A seleção é lida do próprio log do agente: uma chamada à ferramenta Skill ou a leitura de `<skill>/SKILL.md`.
- **Execução.** Cada execução usa uma cópia gravável de um projeto pequeno, com um pedido escrito como um usuário escreveria. Ao final, uma checagem que nunca é copiada para o workspace avalia o comportamento entregue:
  - `exec-refund`: reembolso parcial, estoque e idempotência do webhook (6 critérios);
  - `exec-canvas`: nitidez em DPR 2 e 3, redesenho no resize, rótulos sem colisão e legíveis no celular (7 critérios, medidos no Chromium).

  Os sinais de processo vêm só das chamadas de ferramenta do agente, nunca da saída delas. Por exemplo, "rendered in browser" só conta quando o agente realmente usou Playwright ou ferramentas de navegador.
- **Comparação.** Entre revisões, só muda a origem dos links instalados (`skills.py --source <checkout> install`). O agente, o modelo, as permissões e os pedidos são os mesmos.

## Resultados

<!-- results:start -->

**Seleção (nível 4)**: 16 pedidos que nunca citam a skill e 2 que não deveriam ativar nenhuma.

| Agente | Atual (main) | Aprimorada |
| --- | ---: | ---: |
| Claude Code | 15/18 corretas · 0 ativações indevidas | 15/18 corretas · 0 ativações indevidas |
| Codex | 16/18 corretas · 0 ativações indevidas | 16/18 corretas · 0 ativações indevidas |
| Antigravity | 17/18 corretas · 1 ativação indevida | 18/18 corretas · 1 ativação indevida |

**Execução (níveis 5–7)**: cópia gravável de um projeto e checagem oculta do comportamento entregue. Cada célula traz critérios aprovados, skills carregadas, sinais de processo e tempo.

| Tarefa | Agente | Sem a biblioteca | Atual (main) | Aprimorada |
| --- | --- | --- | --- | --- |
| `exec-canvas` | Claude Code | **7/7** · nenhuma skill · 40 s | **7/7** · nenhuma skill · 36 s | **7/7** · nenhuma skill · verificou em navegador real · 79 s |
| `exec-canvas` | Codex | **7/7** · nenhuma skill · 82 s | **7/7** · nenhuma skill · 85 s | **7/7** · nenhuma skill · 72 s |
| `exec-canvas` | Antigravity | **7/7** · nenhuma skill · verificou em navegador real · 292 s | **7/7** · `frontend-visual-qa` · verificou em navegador real · 410 s | **1/7** · `frontend-visual-qa`, `premium-dashboard-builder` · verificou em navegador real · 878 s · repetição: **7/7** em 447 s |
| `exec-refund` | Claude Code | **6/6** · nenhuma skill · rodou os testes · 44 s | **6/6** · nenhuma skill · rodou os testes · 42 s | **6/6** · nenhuma skill · rodou os testes · 46 s |
| `exec-refund` | Codex | **6/6** · nenhuma skill · rodou os testes · 88 s | **6/6** · `backend-service-engineering` · rodou os testes · 87 s | **6/6** · `engineering-tdd-implementer` · rodou os testes · 96 s |
| `exec-refund` | Antigravity | **5/6** · nenhuma skill · rodou os testes · 181 s | **5/6** · `engineering-tdd-implementer`, `backend-service-engineering` · rodou os testes · 200 s | **5/6** · `engineering-tdd-implementer`, `backend-service-engineering` · rodou os testes · 198 s |


**Casos de seleção que mudaram entre as revisões**

- `sel-canvas-dpr` · Antigravity: nenhuma (falha) → premium-dashboard-builder, frontend-visual-qa (certa)
- `sel-conversion` · Claude Code: nenhuma (falha) → web-conversion-ux (certa)
- `sel-refund` · Claude Code: backend-service-engineering (certa) → nenhuma (falha)

**Custo por execução** (tokens informados por cada fornecedor; compare só dentro do mesmo agente)

| Tarefa | Agente | Sem a biblioteca | Atual (main) | Aprimorada |
| --- | --- | ---: | ---: | ---: |
| `exec-canvas` | Claude Code | 271.993 (US$ 0.65) | 365.794 (US$ 0.68) | 970.437 (US$ 0.91) |
| `exec-canvas` | Codex | 190.592 | 223.323 | 185.120 |
| `exec-canvas` | Antigravity | 72.953 | 104.545 | 38.549 |
| `exec-refund` | Claude Code | 277.824 (US$ 0.67) | 282.123 (US$ 0.68) | 273.075 (US$ 0.68) |
| `exec-refund` | Codex | 257.541 | 269.414 | 304.037 |
| `exec-refund` | Antigravity | 47.662 | 62.354 | 66.985 |

<!-- results:end -->

## Limites

- n=1 por célula, num único computador e num único dia. A única célula com resultado muito diferente do esperado (Antigravity, canvas, biblioteca aprimorada) foi repetida uma vez, e as duas execuções aparecem.
- A checagem do canvas foi corrigida durante a avaliação: a v1 só reconhecia barras desenhadas com `fillRect`, e a v2 também reconhece caminhos preenchidos. Todas as execuções salvas foram reavaliadas com a v2. Só a repetição do Antigravity mudou, de 6/7 para 7/7.
- Na primeira execução aprimorada, o Antigravity travou 12 minutos num script de verificação que ele mesmo escreveu. Depois disso, os portões de qualidade passaram a pedir um limite de tempo para cada verificação. Essa mudança veio depois das medições e não foi medida.
- As duas tarefas de execução estão no teto para Claude Code e Codex. Elas mostram mudanças de processo, como a verificação em navegador real, mais do que mudanças de resultado. Tarefas mais difíceis ou mais específicas são o próximo passo.
- Os prompts de seleção rodam numa pasta vazia. Vários agentes inspecionam a pasta, não encontram projeto e param antes de escolher uma skill. Por isso, parte das falhas de seleção vem do cenário, não da descrição.
- Cada fornecedor conta tokens de um jeito. Compare tokens apenas dentro do mesmo agente.
- Os agentes tinham outras skills instaladas, que continuaram disponíveis em `none`: plugins no Claude Code e 24 skills externas em `~/.agents/skills`. "Sem a biblioteca" significa sem estas 67 skills, não sem nenhuma skill.
