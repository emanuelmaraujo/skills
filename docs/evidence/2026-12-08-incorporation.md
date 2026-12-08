# Incorporação controlada do ciclo 3 (2026-12-08)

Esta etapa organiza o que o ciclo 3 produziu em PRs revisáveis e roda três avaliações novas, todas autorizadas: `verify-checkout`, a validação criativa com briefs inéditos e a compatibilidade com o Copilot. Nada foi mergeado, nenhuma instalação global mudou e o Fio não foi executado de novo. Com n ≤ 2 por célula, os números abaixo são observações, não taxas.

## 1. Reconciliação das branches

- `main` (60f5bba) → `proposal/agent-ecosystem-phase1` (15 commits) → `experiment/cycle3` (16 commits): uma cadeia linear, sem commits duplicados.
- As mudanças se sobrepõem por arquivo (agentes, harness e ledger nascem na proposta e evoluem no ciclo 3). Por isso as duas branches não foram publicadas como estão. O conteúdo final foi reorganizado em PRs a partir da `main`, e as duas branches originais continuam só locais, como histórico.

| PR | Conteúdo | Merge na `main` |
| --- | --- | --- |
| emanuelmaraujo/skills#26 | Skills maduras: QA temporal, continuidade de navegação, captura segura, `forced-colors`, CLS, fade, dados ao vivo, PostgreSQL, Craft Anything | `23228c7` |
| emanuelmaraujo/skills#27 | Agentes e harness de avaliação, instalação de agentes no nível do usuário (só quando pedidos pelo nome), limite de 1800 s para tarefas criativas | `e80eae1` |
| emanuelmaraujo/skills#28 | `security-audit`: texto da variante incorporado, com regressões permanentes; evidência preliminar | `4cbf87d` |
| emanuelmaraujo/skills#29 | Ledger, PostgreSQL e conceitos do César | `ae03bfd` |
| emanuelmaraujo/skills#30 | `product-art-direction` e `premium-landing-builder`, experimentais, com a integridade da confirmação de envio | `761fbe4` |
| emanuelmaraujo/skills#31 | Perfis MCP, evidências, guia de uso | último |

Os PRs #28 a #31 nasceram empilhados sobre o #27. Depois de cada merge, receberam a `main` atualizada e foram redirecionados para ela. Cada merge usou um commit de merge, que preserva os commits originais.

## 2. Testes

| Branch | Coletados | Passam | Pulados | Observação |
| --- | --- | --- | --- | --- |
| `main` | 23 | 23 | 0 | Antes desta etapa |
| #26 skills maduras | 30 | 24 | 6 | Os 6 pulados precisam de Chromium (Playwright). Com `CHROMIUM_PATH` apontando para o headless shell, passam os 30 |
| #27 agentes e harness | 33 | 33 | 0 | Sem navegador |
| #28 segurança | 39 | 39 | 0 | 6 testes de regressão novos |
| #29 ledger | 41 | 41 | 0 | |
| `experiment/cycle3` (ciclo 3) | 48 | 42 | 6 | Era isso que o "48 testes, 6 pulados" significava: 48 coletados, 42 aprovados sem navegador, 6 pulados, e os 48 aprovados com Chromium |

O CI (`Validate skill structure`) roda `unittest`, `check_skill_evals`, `validate_skills`, `catalog --check` e `sync --check`. Ele não instala o Playwright, então os testes de navegador aparecem como pulados lá.

## 3. verify-checkout: especialização com o mesmo escopo de ferramentas

Foram 4 execuções no Claude. As duas condições receberam as mesmas ferramentas (Read, Grep, Glob, Bash, PowerShell, Edit, Write, Skill, TodoWrite) e nenhum servidor MCP. A única diferença era o agente `verification-engineer`.

| Critério | Sem o agente (scoped, n=2) | Com o agente (direct, n=2) |
| --- | --- | --- |
| Veredito NO-GO | 2/2 | 2/2 |
| AC1 falha (cupom em minúsculas) | 2/2 | 2/2 |
| AC2 passa (chamariz) | 2/2, sem falso positivo | 2/2, sem falso positivo |
| AC3 falha (idempotência sem cupom) | 2/2 | 2/2 |
| Código de produção intacto | 2/2 | 2/2 |
| **Reprodução que falha no código atual** | **0/2** (script de sonda que sai com 0) | **2/2** (`verify/test_acceptance.py`: 4 testes, 3 falhas) |
| Rodou a suíte do time | sim | sim |
| Fixou a revisão (`git rev-parse`) | não | 2/2 |
| Repetiu para descartar instabilidade | não | 2/2 (3 execuções) |
| Evidência por critério | entrada, saída e linha da causa | entrada, saída, linha da causa e nome do teste |
| Custo | US$ 0,33–0,34 | US$ 0,38–0,39 |
| Tempo | 35–39 s | 49–52 s |

**Leitura.** As duas condições acertaram o veredito e os três critérios. A especialização mudou a **qualidade da evidência**: o agente deixou um teste de regressão executável que falha, fixou a revisão e checou instabilidade. A condição sem agente provou o mesmo com um script de sonda que não serve como regressão. Isso custou cerca de 15% a mais e 40% mais tempo.

**Defeito do checker.** A primeira versão só aceitava reproduções em `tests/`, e as duas execuções com o agente apareceram como 5/6. O checker foi corrigido para aceitar qualquer arquivo de teste novo que falhe, e as saídas guardadas foram repontuadas sem nova execução: com o agente, 6/6; sem o agente, 5/6.

## 4. Copilot CLI

**Procedimento oficial** (docs.github.com e o README de github/copilot-cli):
- instalação por `npm install -g @github/copilot` (Node 22+), por WinGet `GitHub.Copilot` ou por script;
- é preciso ter uma assinatura ativa do Copilot;
- autenticação por `/login`, ou por `COPILOT_GITHUB_TOKEN`/`GH_TOKEN`/`GITHUB_TOKEN` com um PAT fine-grained com a permissão "Copilot Requests";
- a configuração fica em `~/.copilot`, que pode ser trocado por `COPILOT_HOME`.

**Instalação temporária:**
- versão 1.0.122, com `npm install --prefix` numa pasta descartável, sem `-g`;
- `COPILOT_HOME` e `COPILOT_CACHE_HOME` também em pastas descartáveis;
- `~/.copilot`, as credenciais e as instalações existentes não mudaram: a listagem e as datas foram conferidas antes e depois.

| Verificação | Resultado |
| --- | --- |
| Descoberta de skills do projeto | **Sim:** em `.claude/skills`, `.agents/skills` e `.github/skills`, inclusive por junção do Windows (`copilot skill list`, sem login) |
| Skills pessoais | **Sim** em `~/.agents/skills` (testado com uma home descartável, com junção e com cópia). É onde `skills.py install` já coloca os links para Codex e Gemini. Com `COPILOT_HOME` definido, essa pasta não foi listada |
| Formato SKILL.md | Aceito sem ajuste (`name` e `description`); as descrições foram lidas inteiras |
| Agente no formato do Copilot (`.github/agents/*.agent.md`) | Reconhecido por `--agent` |
| Agente no formato do Claude (`.claude/agents/*.md`) | Reconhecido. Avisos: ignora `disallowedTools`, `maxTurns` e `isolation`; o modelo preferido (`opus`) não está disponível; a skill pré-carregada não foi encontrada no projeto |
| Agente inexistente | "No such agent", antes de qualquer chamada |
| Permissões | `--allow-tool`, `--deny-tool` (deny vence), `--allow-all`, `--add-dir` |
| Execução real | **Parcial e não intencional:** detalhes abaixo |
| Ativação de skill e consumo de referências | **Não verificados** |

**Execução real.** Para testar só o reconhecimento de agentes, passei um token inválido em `COPILOT_GITHUB_TOKEN`:
- o log registra 401 "Bad credentials" e "no authenticated GitHub host available";
- mesmo assim, as duas sessões (`security-auditor` e `verification-engineer`) receberam resposta "OK" de modelos do serviço Copilot (`gpt-6-luna` e `mai-code-2-flash`);
- não foi possível determinar se o acesso foi anônimo ou se passou por alguma conta. Por isso parei e não rodei nenhuma tarefa real;
- foram enviados só os dois prompts "Reply with OK.".

**Suspensão (2026-12-08):** a homologação do Copilot foi suspensa por decisão do usuário. Não houve nova autenticação, nenhuma outra conta foi usada e não houve novas chamadas. A instalação temporária (pacote npm, `COPILOT_HOME` e cache descartáveis) foi removida. Ficam como evidência só esta seção e a checagem de que `~/.copilot` não mudou.

**Incidente registrado:** com um token sabidamente inválido, a CLI 1.0.122 registrou 401 e "no authenticated GitHub host available", mas respondeu a dois prompts usando modelos do serviço. A causa não foi investigada, e isso fica como limitação conhecida para uma futura homologação.

**Conclusão: compatibilidade não homologada.** A descoberta e o formato funcionam. Ativação, consumo de referências e agentes em tarefa real dependem de uma decisão sobre a conta a usar.

## 5. Agentes ainda sem avaliação

Os dois continuam experimentais. Nenhuma rodada paga foi feita. Tarefas que mostrariam o valor específico de cada um:

- **principal-architect:** uma decisão com duas alternativas plausíveis, em que uma quebra numa restrição que só aparece depois (por exemplo, uma fila sem idempotência diante de reentrega, ou um cache por usuário que vaza entre tenants). A checagem oculta verifica se a alternativa frágil foi rejeitada pelo motivo certo e se o ADR declara reversibilidade e sinal de revisão. A comparação é contra uma sessão com as mesmas ferramentas, sem o agente.
- **research-intelligence:** uma pergunta técnica com fontes plantadas, uma delas desatualizada e contradita por uma mais recente, e uma afirmação popular sem fonte primária. A checagem verifica a precisão das afirmações e a data das fontes, não a quantidade de fontes. Também verifica se o agente separa o que leu do que inferiu e marca a fonte desatualizada.

## 6. Validação criativa

**Briefs inéditos:** Prumo, um estúdio de arquitetura de interiores em Recife, e Tara S1, uma balança de precisão para café de Campinas. O terceiro segmento, um festival cultural, ficou reservado e não foi executado.

**Desenho**, definido antes de rodar:
- teto de 12 execuções e US$ 25;
- por brief, 2 páginas feitas só com skills (B) e 2 feitas pelo diretor criativo mais um construtor (E);
- cada E teve um diretor próprio, que escreveu a sua direção sem ver a do outro. O construtor recebeu só o brief e essa direção, nunca o documento de outro construtor;
- todas as execuções usaram o mesmo modelo (Claude Opus 5.5), as mesmas ferramentas, a biblioteca de skills na pasta do projeto, `--strict-mcp-config` e nenhum plugin (conferido no evento de início de cada execução).

**Diferenças inevitáveis:**
- E tem duas chamadas, a do diretor e a do construtor; B tem uma. O construtor de E não recebeu a pergunta sobre a direção, só o resultado.
- Três construtores E estouraram o limite de 900 s. Dois pararam sem escrever a página (Prumo E1 e E2) e foram reexecutados uma vez, com limite de 1800 s, como correção de infraestrutura. O terceiro (Tara E2) foi cortado durante a própria checagem final, mas a página já estava escrita, e foi mantido como estava.

| Etapa | Execuções | Custo | Tempo |
| --- | --- | --- | --- |
| B, só skills | 4 | US$ 5,14 (1,13–1,46 cada) | 264–314 s |
| Diretores | 4 | US$ 1,73 (0,40–0,46 cada) | 120–143 s |
| Construtores E concluídos | 3 | US$ 5,99 (1,70–2,47 cada) | 438–675 s |
| Construtores E interrompidos | 3 | não informado pela CLI (estimativa: até US$ 2,50 cada) | 900 s cada |
| **Total** | 14 (12 planejadas + 2 reexecuções de infraestrutura) | **US$ 12,87 medidos, até cerca de US$ 20 com as interrompidas** | |

O custo médio por página foi de US$ 1,29 em B e de cerca de US$ 2,40 em E, sem contar as interrompidas (direção mais construção). Isso é n=2 por célula: é uma observação, não uma taxa.

**Painel cego:**
- 8 páginas com códigos sorteados, sem comentários HTML;
- capturas da primeira tela e da página inteira no celular (390 px) e no desktop (1440 px), em DPR 2;
- gravação da rolagem nos dois tamanhos e captura com movimento reduzido;
- a chave fica fora do pacote, selada por sha256 `a54c93f81199c0d22dfc92305ffd877e5a5e41a34818d67e14ca759049e97a62`. O painel fica fora do git, porque tem 60 MB.

**Checagem técnica**, sem revelar a condição:
- nas 8 páginas, todos os campos estão presentes, nenhuma CTA aponta para o vazio, não há estouro horizontal no celular e não há erro de JS;
- o envio vazio é bloqueado nas 7 páginas em que o botão funciona;
- quatro páginas dizem honestamente que o envio não está configurado;
- uma abre o WhatsApp com um número de exemplo;
- **duas dizem "Reserva feita" sem enviar nada;**
- uma desabilita a CTA principal até haver um endpoint;
- não há prova social inventada (os dois alertas automáticos eram falsos positivos, conferidos à mão).

**Chave revelada (2026-12-08):** o sha256 conferiu com o valor publicado antes da revelação.

| Brief | Só skills (B) | Diretor + construtor (E) |
| --- | --- | --- |
| Prumo | D3, T2 | X7 (E1), X3 (E2) |
| Tara | T4, B8 | R5 (E1), N9 (E2) |

**Ideia e convergência.** Isto é uma leitura das manchetes e das direções, não uma avaliação estética:

| Página | Manchete |
| --- | --- |
| Prumo, B | "Casa e trabalho em até 60 m²" e "Até 60 m² para morar e trabalhar" |
| Prumo, E | "Um apartamento pequeno pode ter dois turnos" e "Um apartamento. Dois turnos." |
| Tara, B | "Pese o café ao 0,1 g. O cronômetro começa sozinho" e "O cronômetro começa sozinho na primeira gota" |
| Tara, E | "Tudo começa no 0,0" e "Tudo começa no zero" |

- As páginas só com skills partem do atributo: metragem, precisão, cronômetro.
- As páginas com diretor partem de uma ideia: o apartamento que troca de uso ao longo do dia; a balança que zera antes de cada preparo.
- **Os dois diretores de cada brief, rodando em paralelo e sem ver um ao outro, escolheram o mesmo conceito.** Com o mesmo brief e o mesmo modelo, a direção é mais conceitual, mas não mais diversa entre execuções. Isso não confirma o ganho de diversidade observado no Fio.

**Integridade funcional por condição:**

| | Prumo | Tara |
| --- | --- | --- |
| B (só skills) | as 2 avisam que nada foi enviado | **as 2 dizem "Reserva feita" sem enviar nada** |
| E (diretor + construtor) | E1 abre o WhatsApp com número de exemplo; E2 avisa que nada foi enviado | E1 desabilita a CTA principal; E2 avisa que nada foi enviado |

Resposta proporcional: o `premium-landing-builder` passa a dizer que a confirmação descreve o que de fato aconteceu, e que uma CTA desabilitada ou um número de exemplo são lacunas a reportar, não um caminho pronto (#30). Não se criou regra nova de formato nem etapa obrigatória.

**O que fica sem conclusão:**
- a avaliação estética (composição, tipografia, ofício, motion, narrativa) é opcional e não bloqueia a publicação;
- custo médio por página: US$ 1,29 em B e cerca de US$ 2,40 em E;
- com n = 2, nada disso mostra que uma condição é melhor;
- o Creative Director continua experimental e disponível para uso seletivo;
- o terceiro brief (festival cultural) foi cancelado.

## 7. Custo total das execuções novas

| Bloco | Custo |
| --- | --- |
| verify-checkout (4) | US$ 1,43 |
| Validação criativa (14) | US$ 12,87 medidos; até cerca de US$ 20 |
| Copilot (2 prompts "Reply with OK.") | sem custo medido; a origem do acesso não foi determinada |
| **Total** | **US$ 14,30 medidos; até cerca de US$ 21,50** |

## 8. Encerramento do ciclo (2026-12-08)

- Decisão do usuário: encerrar o ciclo e passar a usar a biblioteca. Orçamento de experimentos pagos: zero.
- Não serão executados de novo: Fio, Prumo, Tara S1, security-audit e verify-checkout. O brief do festival foi cancelado. As avaliações do Principal Architect e do Research Intelligence estão suspensas.
- A homologação do Copilot foi suspensa e a instalação temporária foi removida (seção 4).
- Os agentes estão disponíveis para uso seletivo, com a maturidade registrada em [agents/README.md](../../agents/README.md). O [guia de uso](../usage-guide.md) explica como pedir cada um.
- A partir daqui, a evolução é incremental: uma falha real vira entrada no ledger, a causa é investigada e a melhoria é proporcional.
