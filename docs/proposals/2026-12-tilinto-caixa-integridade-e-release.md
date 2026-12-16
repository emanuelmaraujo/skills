# Aprendizados do porte do caixa e da BI-002 (Tilinto) — proposta

Data: 2026-12-16. Status: **proposta, nada aplicado nas skills**. As lições estão no [ledger](../learnings/ledger.jsonl) como `proposed`, confiança `low`. São nove entradas, com ids `lrn-2026-12-16-*`. Cada uma traz a evidência de uma sessão e um plano de validação. Uma sessão não basta para promover nenhuma delas.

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
