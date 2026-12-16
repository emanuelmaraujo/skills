# Aprendizados do porte do caixa e da BI-002 (Tilinto) — proposta

Data: 2026-12-16. Status: **proposta, nada aplicado nas skills**. As lições estão no [ledger](../learnings/ledger.jsonl) com ids `lrn-2026-12-16-*`. Foram registradas dezenove: nove do porte, seis da segunda rodada e quatro da integração. Depois da [curadoria](#curadoria), quatorze continuam `proposed`, todas com confiança `low`, e cinco estão `superseded`: três foram fundidas em outra entrada e duas já estavam cobertas por texto de skill. Cada entrada traz a evidência de uma sessão e um plano de validação. Uma sessão não basta para promover nenhuma delas.

## Contexto

Numa sessão de engenharia, uma branch antiga de gestão de caixa foi levada para `main`. Nesse meio-tempo, `main` passou a exigir caixa aberto para registrar um recebimento. Na mesma sessão, um relatório financeiro passou a usar uma base única. Algumas lições valem para outros projetos com a mesma tecnologia (PostgreSQL, PostgREST/Supabase, git, testes de navegador), e o motivo não é a sessão: elas se apoiam em comportamento documentado ou reproduzido. As outras são regras de negócio ou de ambiente do Tilinto e ficam com escopo nesse projeto. A [curadoria](#curadoria) separa os dois grupos.

## Candidatas genéricas, para depois da validação

Texto curto que poderia entrar no procedimento das skills. Nada disso foi aplicado: a promoção é um PR revisado, depois que o plano de validação da entrada rodar.

| Alvo | Proposta | Lição |
| --- | --- | --- |
| `backend-service-engineering` (checklist de migração) | Em PostgreSQL, antes de um "dry run", procure `BEGIN`/`COMMIT` no arquivo. Se houver, rode numa cópia descartável do banco e nunca dentro de `BEGIN … ROLLBACK`: o `COMMIT` interno encerra a transação de fora. | dry-run-inner-commit |
| `backend-service-engineering` | Em APIs PostgREST/Supabase com `max_rows`, um `.limit(N)` maior que o limite é cortado em silêncio. Pagine com `range()`, ordenando por uma chave única, e teste com mais linhas que o limite. | limit-above-max-rows |
| `backend-service-engineering` | Some e compare dinheiro em centavos inteiros ou em decimal exato. Converta só na exibição. | money-in-integer-cents |
| `backend-service-engineering` (item "upgrade com dados existentes") | Quando o upgrade precisa preservar números financeiros, tire retratos somente de leitura antes e depois de cada lote de migrations. Toda diferença precisa corresponder a uma decisão escrita. | upgrade-snapshot-diff |
| `engineering-independent-review` | Antes de aprovar um merge, rode `git diff --check` e procure com `git grep` linhas que comecem com `<<<<<<<` ou `>>>>>>>`, documentação inclusive. Não procure `=======` sozinho, porque é Markdown válido. | conflict-markers-after-merge |
| `frontend-visual-qa` | Um texto lido com `innerText` segue o `text-transform` e o rótulo que muda com a largura da tela. Use frase específica sem diferenciar maiúsculas e cubra o rótulo curto e o longo antes de aceitar um FAIL. | qa-text-transform-selectors |
| `frontend-visual-qa` (passo 6, servidor local) | Suba o servidor de desenvolvimento no seu próprio grupo de processos e encerre o grupo inteiro. Depois confira que nada continua ouvindo na porta. | kill-process-tree |
| `backend-service-engineering` | Aguarda um segundo porte antes de virar texto. Para portar uma branch longa, renumere as migrations não aplicadas e crie uma migration de conciliação explícita. | port-long-branch-reconcile |

## Específico do Tilinto, sem mudança em `SKILL.md`

Estas entradas ficam no ledger com `scope.projects: ["tilinto"]`, para quem trabalhar no Tilinto encontrar com `python3 scripts/learnings.py find --project tilinto`. O lugar natural do procedimento é a documentação do próprio Tilinto (`AGENTS.md`, `docs/estado/REGRAS.md`), não uma skill genérica.

- **Fiado e dinheiro com o entregador** (`credit-is-not-money-received`, que absorveu `ledger-reversal-vs-refund-row` e `same-number-two-panels`). Esses valores ficam fora de "recebido" e aparecem à parte: vendido a prazo, quitações pelo dia do pagamento e saldo em aberto. Os cancelamentos vêm do razão de reversões. O ticket médio precisa bater entre o servidor e o painel.
- **Acerto de rota do entregador** (`unpaid-order-settlement`): o acerto recusa pedido sem pagamento registrado.
- **Release congelada** (`frozen-release-new-candidate`): é política do dono. Os manifests congelados nunca são regenerados. Veja também `lrn-2026-11-29-release-freeze-ff-ancestry`.
- **Stacks locais do Supabase** (`edge-runtime-stale-code`, que absorveu `docker-after-reboot`): depois de mudar uma função ou reiniciar a máquina, sincronize a cópia, reinicie só a stack da frente pelo `--workdir` e sonde a versão servida.
- **Suítes pesadas** (`concurrent-suites-false-red`): rode a suíte de volume sozinha naquela máquina.
- **Stack compartilhada entre agentes** (`shared-stack-lock`): use `flock` só quando não houver uma stack por frente.

## Como validar antes de promover

Cada entrada do ledger tem um plano. A ordem sugerida, da mais barata para a mais cara:

1. `limit-above-max-rows`, `money-in-integer-cents` e o comportamento do banco em `dry-run-inner-commit`: teste automatizado com fixture.
2. `conflict-markers-after-merge`: passo de CI ou pre-commit, contando acertos num trimestre.
3. `dry-run-inner-commit` (parte do agente): caso adversarial com um agente guiado pela skill.
4. `qa-text-transform-selectors` e `kill-process-tree`: rodar a QA em 390 e 1280 px e conferir as portas depois de parar.

As demais dependem de um segundo caso real.

## Limitações

- As lições vêm de uma sessão só, num único projeto (Next.js 16, Supabase, Postgres 17).
- Nenhuma foi medida com agentes nas evals da biblioteca.
- Na curadoria, só foram reproduzidos a soma em ponto flutuante e o `git diff --check`. Os dois registros estão como evidência nas entradas.
- O texto proposto acima não foi aplicado nos `SKILL.md`. A promoção é um PR revisado, como manda `scripts/learnings.py`.

## Curadoria

Revisão de 2026-12-16, feita contra as entradas anteriores do ledger, os `SKILL.md` e referências das skills citadas e o `docs/quality-gates.md`. "Removida" quer dizer `status: superseded`, com o motivo em `notes`: a entrada continua no ledger para rastreio. Todas as que continuam `proposed` passaram para confiança `low`.

| Entrada (`lrn-2026-12-16-…`) | Decisão | Motivo |
| --- | --- | --- |
| `dry-run-inner-commit` | manter (redação restrita a PostgreSQL) | Semântica documentada do PostgreSQL, que não tem transação aninhada. O plano ganhou um teste automatizado barato, além do caso adversarial. |
| `edge-runtime-stale-code` | reescrever (Tilinto) e absorver `docker-after-reboot` | A causa provável é a cópia da stack em `supabase/.temp`, mas não foi isolada (pode ser cache do runtime). A parte genérica já está no `quality-gates.md` (confirmar o ambiente, função desatualizada conta como erro de setup) e o procedimento já está no `AGENTS.md` do Tilinto. |
| `worktree-symlinked-node-modules` | remover (duplicada) | O passo 4 de `devsecops-pipeline-hardening` já diz para instalar pelo lockfile dentro da worktree quando o empacotador restringe a raiz, e o conselho de lá é melhor que copiar a pasta. |
| `concurrent-suites-false-red` | reescrever (Tilinto) | n=1 numa máquina. A regra genérica, repetir antes de declarar vermelho, já está no `quality-gates.md`. Sai a proposta para o agente `verification-engineer`. |
| `validate-stack-identity-first` | remover (duplicada) | Já coberta pelo passo 4 de `devsecops-pipeline-hardening` ("valide o formato do identificador…"). A correção útil é um teste que falhe cedo no harness do Tilinto. |
| `limit-above-max-rows` | manter (redação restrita a PostgREST/Supabase) | O limite é configuração documentada do servidor e não peculiaridade do Tilinto. |
| `money-in-integer-cents` | manter | Aritmética IEEE 754, reproduzida na curadoria (10.49999999999982). Escopo reduzido a `backend-service-engineering`. A proposta não mistura mais as regras de fiado. |
| `frozen-release-new-candidate` | reescrever (Tilinto) | Política do dono num só projeto. `devsecops-pipeline-hardening` trata de segurança de CI, não de política de release, e saiu do escopo. |
| `port-long-branch-reconcile` | reescrever (condicional) | Não editar migrations aplicadas já é prática estabelecida. A parte nova tem n=1. O ajuste de asserção por regra aprovada já está no passo 1 de `engineering-tdd-implementer`. Aguarda segundo porte. |
| `conflict-markers-after-merge` | reescrever | Procurar `=======` acusaria Markdown válido. A redação passou a usar `git diff --check`, verificado num repositório de teste. O escopo ficou em `engineering-independent-review`, porque resolver merge não é passo de TDD. |
| `credit-is-not-money-received` | reescrever (Tilinto) e absorver duas entradas | Guardar o recebível como linha de pagamento é escolha de modelagem do Tilinto. Procurar todos os cálculos irmãos já está no passo 3 de `engineering-independent-review`, em `pg-proc-discriminator-sweep` (validada) e no passo 1 de BI. |
| `ledger-reversal-vs-refund-row` | fundir em `credit-is-not-money-received` | É a mesma mudança de fiado vista no cancelamento. |
| `docker-after-reboot` | fundir em `edge-runtime-stale-code` | O arquivo de pid é coisa do sandbox, e "só as suas stacks, nunca `--all`" já está no `AGENTS.md` do Tilinto. A evidência não mostra falha evitada. |
| `shared-stack-lock` | reescrever (Tilinto) | Não houve rodada sem trava para comparar. O padrão continua sendo uma stack por frente. O tema é orquestração, não TDD, e por isso saiu `engineering-tdd-implementer`. Tem relação com as entradas `orchestration-*` do César. |
| `unpaid-order-settlement` | reescrever (Tilinto) | Um só fluxo, o acerto de rota, não sustenta a regra estendida a "qualquer lote" (turno, conta). |
| `qa-text-transform-selectors` | reescrever (condicional a `innerText`) | O `toHaveText` do Playwright usa `textContent` por padrão. As três falhas vieram de um só script. A confiança caiu de medium para low. |
| `kill-process-tree` | reescrever (outra skill, confiança menor) | O mecanismo é POSIX padrão, mas a frequência entre agentes não foi medida, e a confiança caiu de high para low. A skill passou a ser `frontend-visual-qa`, cujo passo 6 sobe o servidor local. |
| `upgrade-snapshot-diff` | reescrever | Refina um item que já existe em `backend-service-engineering`. `backup-recovery-assurance` trata de RPO/RTO e restauração, e saiu do escopo. A divisão em lote congelado e lote novo é do Tilinto. |
| `same-number-two-panels` | fundir em `credit-is-not-money-received` | A divergência do ticket médio veio da mesma redefinição do fiado. A parte genérica é o passo 3 de `engineering-independent-review`. |

### Genérico × específico do Tilinto

- **Genéricas, candidatas a skill depois da validação (8):** `dry-run-inner-commit`, `limit-above-max-rows`, `money-in-integer-cents`, `conflict-markers-after-merge`, `qa-text-transform-selectors`, `kill-process-tree`, `upgrade-snapshot-diff` e `port-long-branch-reconcile`. A última só depois de um segundo caso. A generalidade de cada uma se apoia em comportamento documentado ou reproduzido (PostgreSQL, PostgREST, IEEE 754, git, DOM, POSIX), não na sessão do Tilinto. Mesmo assim, `scope.projects` continua `["tilinto"]` até a validação mostrar que a lição se transfere.
- **Específicas do Tilinto, sem proposta de `SKILL.md` (6):** `credit-is-not-money-received`, `unpaid-order-settlement`, `frozen-release-new-candidate`, `edge-runtime-stale-code`, `concurrent-suites-false-red` e `shared-stack-lock`. São regras de negócio, política do dono ou detalhes do ambiente local. O melhor lugar para elas é a documentação do Tilinto.
- **Fora do ledger ativo (5):** duas duplicavam texto que já está em `devsecops-pipeline-hardening` e três foram fundidas.
