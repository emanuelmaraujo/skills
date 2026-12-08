# autonomous-engineering-lead: o que preservar para o César

A skill `autonomous-engineering-lead` fica fora da biblioteca. Ela depende da plataforma César: CLI `cez`, `$HOME/cezar-platform`, IDs de execução, scoreboard e uma tabela de modelos datada de 2026-11-26. Esta biblioteca exige skills portáveis, e uma tabela de modelos envelhece em semanas.

O trabalho não foi descartado:

- A branch `origin/cezar/orquestracao` continua publicada. O último commit é `548cb06`, com 5 arquivos em `skills/autonomous-engineering-lead/`.
- Para ler: `git show origin/cezar/orquestracao:skills/autonomous-engineering-lead/SKILL.md`, além de `references/routing.md`.
- O lugar natural dela é o repositório da plataforma César, como integração mantida junto com a CLI.

Nenhum orquestrador foi implementado nesta biblioteca. Os conceitos abaixo são os que podem servir ao César, ou a qualquer orquestrador futuro. Os cinco marcados com uma entrada do ledger existem como `proposed` em [ledger.jsonl](ledger.jsonl): são candidatos, sem validação.

| Conceito | O que a skill faz | Por que importa | Estado |
| --- | --- | --- | --- |
| **Coordenação multi-provedor** | Claude, Codex e Antigravity recebem frentes ao mesmo tempo. A divisão segue contratos (renderizador, adaptador, API), e nenhum provedor fica ocioso | Evita que uma única cota seja o gargalo e diversifica os vieses de cada modelo | Verificado no César segundo a branch. Copilot não verificado |
| **Delegação com contrato** | Cada subtarefa tem dono, escopo de arquivos, critério de aceite, evidência exigida, orçamento e limite de tentativas. Contratos (APIs, schemas, eventos) são fixados antes do trabalho paralelo | Trabalho paralelo sem contrato fixo diverge na integração | Ledger: `orchestration-contracts-first` |
| **Investigações cedo** | Perguntas independentes, só de leitura, vão para modelos rápidos nos primeiros minutos, enquanto o líder planeja | Ninguém fica esperando o plano | Ledger: `orchestration-early-investigations` |
| **Revisão independente** | Quem revisa nunca é o autor, em rodízio claude → codex → antigravity → claude. Um veredito `changes` volta ao implementador e nunca é mergeado | Um modelo revisando o próprio trabalho repete os próprios pontos cegos | Ledger: `orchestration-cross-vendor-review`. É o próximo experimento natural do `independent-reviewer` |
| **Recuperação de contexto** | Handoff a cada marco e antes de um limite de uso. Ao retomar, cada parte é classificada: integrada, pronta sem integrar, em execução, falhou ou abandonada | Retomar sem refazer trabalho e sem perder o que já está pronto | Ledger: `orchestration-recovery-classes` |
| **Controle de execução** | No máximo 4 subtarefas em voo, comandos pesados numa fila de vagas, no máximo duas tentativas na mesma falha antes de reatribuir. Merge só na branch do líder, nunca na base. Paradas obrigatórias (CEZ:ASK) para produção, dados reais, pagamentos, custos novos e credenciais | Impede laços infinitos e ações irreversíveis sem uma pessoa | Ledger: `orchestration-escalation-ladder` |
| **Escolha de modelos por atividade** | Decide nesta ordem: regras duras → risco → complexidade → disponibilidade → desempenho medido. Os níveis são rápido, padrão, forte e excepcional. Com 5 ou mais tarefas fechadas de um tipo, o scoreboard medido vence a tabela | A ordem de decisão é portável; os nomes dos modelos não | A tabela datada não entra em lugar nenhum. A ordem de decisão já é coerente com o `model_tier` (`fast` / `strong` / `inherit`) dos agentes desta biblioteca |

O que **não** se transfere:

- os nomes de modelos e de planos de assinatura;
- a regra "frontend nunca no Antigravity", que é uma política daquela plataforma e não um fato sobre o modelo;
- os caminhos `$HOME/cezar-platform` e os comandos `cez`.

Para validar um conceito antes de promovê-lo:

1. Escolha uma tarefa da biblioteca com uma checagem oculta: `review-ledger`, `verify-checkout` ou `audit-notes-v3`.
2. Compare a revisão pelo mesmo fornecedor com a revisão por outro fornecedor, com n de pelo menos 3 por célula.
3. Registre o resultado na entrada correspondente do ledger, com `validation.kind` igual a `adversarial-test` ou `measurement`.
