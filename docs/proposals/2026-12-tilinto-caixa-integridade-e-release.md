# Aprendizados do porte do caixa e da BI-002 (Tilinto) — proposta

Data: 2026-12-16. Status: **proposta, nada aplicado nas skills**. As lições estão no [ledger](../learnings/ledger.jsonl) como `proposed`, confiança `low`. São dezenove entradas, com ids `lrn-2026-12-16-*` (nove do porte, seis da segunda rodada e quatro da integração, abaixo). Cada uma traz a evidência de uma sessão e um plano de validação. Uma sessão não basta para promover nenhuma delas.

## Contexto

Numa sessão de engenharia, uma branch antiga de gestão de caixa foi levada para `main`. Nesse meio-tempo, `main` passou a exigir caixa aberto para registrar um recebimento. Na mesma sessão, um relatório financeiro passou para uma base única. Os erros e os quase-erros abaixo são genéricos: valem para qualquer projeto com Postgres, Edge Functions locais, worktrees e releases congeladas.

## Mudanças propostas por skill e agente

| Alvo | Proposta (texto curto a acrescentar no procedimento) | Lições |
| --- | --- | --- |
| `backend-service-engineering` | **Migrations:** antes de um "dry run", procure `BEGIN`/`COMMIT` dentro do arquivo. Se existir, rode numa cópia descartável do banco, nunca dentro de `BEGIN … ROLLBACK`. **Leitura em lote:** `.limit(N)` maior que o `max_rows` da API corta em silêncio. Pagine com `range()` ordenado por chave única e teste com mais linhas que o limite. **Porte de branch longa:** renumere as migrations para depois da última do destino e concilie as regras novas do destino numa migration própria, com o motivo escrito em cada teste ajustado. | dry-run-inner-commit, limit-above-max-rows, port-long-branch-reconcile |
| `backend-service-engineering` e `business-intelligence-analysis` | **Integridade financeira:** some e compare dinheiro em centavos inteiros ou em decimal exato e converta só na exibição. Separe sempre faturamento (vendido), recebimento (dinheiro que entrou) e saldo de caixa (dinheiro físico). Fiado e valor em posse de terceiros (entregador) não são recebimento. Quitar uma dívida antiga é recebimento do dia, não venda. Todo relatório declara a base temporal: hora da venda ou hora do pagamento. | money-in-integer-cents |
| `engineering-tdd-implementer` | **Prova de vermelho:** rode o teste novo contra a versão de base. Se a base for servida por um runtime (Edge Runtime local), reinicie só a stack em uso e confirme a versão servida antes de contar vermelho ou verde. **Worktrees:** não compartilhe `node_modules` por link quando o build resolve a raiz do workspace (Turbopack). | edge-runtime-stale-code, worktree-symlinked-node-modules |
| agente `verification-engineer` | **Antes de uma verificação longa:** valide identidade e pré-requisitos da stack e falhe cedo. **Concorrência entre suítes:** não rode suítes pesadas em duas stacks ao mesmo tempo. Antes de classificar um timeout como defeito ou como ambiente, rode a suíte sozinha e registre os dois resultados. | validate-stack-identity-first, concurrent-suites-false-red |
| `devsecops-pipeline-hardening` | **Release congelada:** os manifests não são regenerados para fazer um teste passar. Um teste que falha porque há migrations novas sinaliza um candidato novo, com manifests do commit validado. A release congelada continua byte a byte igual. | frozen-release-new-candidate |

## Segunda rodada: fiado, entrega, maquininha e offline

| Alvo | Proposta | Lições |
| --- | --- | --- |
| `business-intelligence-analysis` e `backend-service-engineering` | **Recebível não é recebido:** quando uma forma de pagamento registra uma dívida (fiado, conta, dinheiro com o entregador) como linha de pagamento, todo total de "recebido" a exclui e mostra à parte: vendido a prazo, quitações pelo dia do pagamento, saldo em aberto. Corrigir uma visão não basta. Liste todas as que somam pagamentos (resumo do dia, sessão de caixa, histórico, relatório) e teste as quatro com o mesmo cenário. **Cancelamento:** antes de abater, descubra se ele gera linha de estorno no pagamento ou lançamento de reversão num razão separado. | credit-is-not-money-received, ledger-reversal-vs-refund-row |
| `backend-service-engineering` | **Acerto em lote:** fechar um lote de pedidos (rota, turno, conta) recusa quando um pedido incluído não tem pagamento registrado. | unpaid-order-settlement |
| `engineering-tdd-implementer` e `engineering-independent-review` | **Depois de um merge:** procure marcadores de conflito em todos os arquivos versionados, documentação inclusive, antes do commit. | conflict-markers-after-merge |
| `engineering-tdd-implementer` | **Stack compartilhada:** com agentes em paralelo numa stack só, use trava de arquivo (`flock`): exclusiva para migration ou reinício, compartilhada para rodar testes. **Reinício da máquina:** suba o daemon de contêineres e só as stacks da frente, pelo `--workdir`; sonde a versão servida antes de confiar no resultado. | shared-stack-lock, docker-after-reboot |

## Isolamento de ambientes de teste (consolidado)

- Uma frente usa um worktree e uma stack local com nome no padrão exigido. Nunca se usa `stop --all`: só a stack da frente, pelo `--workdir`.
- Dados sintéticos sempre. Um banco de outro negócio nunca é fixture.
- Mudança de função servida exige reinício da stack e uma sonda de versão.
- Suítes de volume rodam sozinhas, nunca junto com outra verificação completa.

## Como validar antes de promover

Cada entrada do ledger tem um plano. A ordem sugerida, da mais barata para a mais cara:

1. `limit-above-max-rows` e `money-in-integer-cents`: teste automatizado com fixture.
2. `dry-run-inner-commit`: caso adversarial com um agente guiado pela skill.
3. `edge-runtime-stale-code`: sonda de versão com e sem reinício.

As demais dependem de um segundo caso real.

## Limitações

- As lições vêm de uma sessão só, num único projeto (Next.js 16, Supabase, Postgres 17).
- Nenhuma foi medida com agentes nas evals da biblioteca.
- O texto proposto acima não foi aplicado nos `SKILL.md`. A promoção é um PR revisado, como manda `scripts/learnings.py`.

## Terceira rodada (integração e candidato)

| Lição | Skill | Proposta |
| --- | --- | --- |
| `qa-text-transform-selectors` | frontend-visual-qa | Checagem de texto com `/i` e frase específica; cobrir rótulo curto do celular e o longo do notebook antes de aceitar um FAIL. |
| `kill-process-tree` | engineering-tdd-implementer | Guardar o PID do servidor (não do wrapper) ou matar o grupo; conferir com `ps` que a porta ficou livre. |
| `upgrade-snapshot-diff` | backup-recovery-assurance, backend-service-engineering | Ensaio de upgrade com retratos financeiros por lote de migrations; toda diferença ligada a uma decisão escrita. |
| `same-number-two-panels` | backend-service-engineering, frontend-visual-qa | Ao mudar a definição de uma métrica, procurar a mesma conta feita no cliente; QA exige o mesmo valor em todos os painéis da tela. |
