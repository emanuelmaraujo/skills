# Migração e concorrência

## Migração e coexistência

- [ ] Expanda o esquema de forma compatível. Defina defaults, serialização e erros por versão. Teste leituras e escritas cruzadas, registros anteriores, campos ausentes ou inéditos e rollback do binário com o esquema expandido.
- [ ] Faça backfill em lotes retomáveis e idempotentes. Acompanhe progresso, divergências e bloqueios. Só torne o campo obrigatório ou remova o contrato antigo após confirmar cobertura do backfill, retirada dos clientes antigos e condições de recuperação.
- [ ] Revise permissões e políticas na mesma mudança que adiciona ou expõe coluna, tabela, view ou função. Confira `GRANT` efetivos de tabela e coluna, heranças e superfícies de leitura e escrita. Em PostgreSQL, RLS filtra linhas. Proteja colunas com privilégios ou interface autorizada. Revise `USING` e `WITH CHECK` conforme a operação. Exercite usuários permitidos, negados e de outro tenant com papéis equivalentes aos reais e sem bypass de RLS.
- [ ] Em PostgreSQL, defina `SET search_path` explicitamente em toda função nova ou alterada e qualifique referências de aplicação. Use schemas confiáveis com `pg_temp` por último. Prefira `SECURITY INVOKER`. Para `SECURITY DEFINER`, justifique o privilégio, revise o dono e restrinja `EXECUTE` aos papéis previstos, removendo o acesso de `PUBLIC` na mesma transação quando aplicável. [Funções no PostgreSQL](https://www.postgresql.org/docs/current/sql-createfunction.html) · [Políticas RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
- [ ] Em PostgreSQL, antes de `CREATE OR REPLACE FUNCTION`, liste as definições anteriores da função nas migrações e no catálogo. A substituição mantém os `GRANT`, mas volta a `SECURITY INVOKER` e perde `SET search_path` quando eles não são repetidos; mudar a assinatura cria uma sobrecarga em vez de substituir. Ao adicionar um discriminador a uma tabela compartilhada, procure em `pg_proc.prosrc` todas as funções que a leem e ajuste ou proteja cada uma. Funções em `CHECK` exigem `EXECUTE` para o papel que grava, e expressões de índice só aceitam funções `IMMUTABLE` (`enum::text` não é). `GREATEST` e `LEAST` ignoram `NULL` no PostgreSQL, ao contrário de outros bancos.
- [ ] Valide instalação do zero e upgrade com dados existentes quando aplicável. Registre ordem de rollout, ponto de retorno e recuperação quando reverter o esquema causaria perda de dados.

## Troca de índice parcial e ativação de modo

- [ ] Compare chaves, predicados e finalidade dos índices. Para unicidade, teste registros que entram, saem ou permanecem no predicado, dados existentes, duplicidades e clientes que fazem upsert. Para desempenho, compare planos representativos. Em PostgreSQL, valide a inferência de `ON CONFLICT` durante a coexistência e depois da retirada do índice antigo. [INSERT no PostgreSQL](https://www.postgresql.org/docs/current/sql-insert.html)
- [ ] Quando a coexistência for compatível, crie o índice novo com nome distinto, verifique a definição e a validade no catálogo, teste leituras e escritas e só então retire o anterior. Avalie o impacto dos dois índices ativos. Se as regras forem incompatíveis durante a transição, coordene as escritas afetadas com a estratégia do projeto, como uma janela de manutenção, e preserve o invariante em cada fase.
- [ ] Em PostgreSQL, use `CREATE INDEX CONCURRENTLY` fora de bloco transacional quando a versão, o objeto e o runner permitirem. Monitore duração e bloqueios. Uma falha pode deixar índice inválido e um índice único inválido ainda pode afetar escritas. Inspecione o catálogo, trate a causa e retire ou reconstrua o índice inválido conforme o plano antes de repetir. Verifique a validade mesmo que o índice já exista. [CREATE INDEX no PostgreSQL](https://www.postgresql.org/docs/current/sql-createindex.html)
- [ ] Se a implantação de uma regra foi adiada, marque a ativação do modo novo como **BLOCKED** e registre responsável e critérios de desbloqueio. Mantenha o modo desabilitado no servidor e verifique pelas entradas normais, incluindo APIs e workers quando aplicável. Habilite após comprovar regra, compatibilidade e rollback. Verifique o retorno ao fluxo antigo após escritas no modo novo ou documente a recuperação necessária.
- [ ] Se a verificação da regra foi adiada para o commit, valide estados intermediários permitidos, commit válido, reversão do commit inválido e ausência de efeitos externos antes do commit. Em PostgreSQL, um índice único parcial aplica unicidade imediatamente e restrições adiáveis não servem como árbitro de `ON CONFLICT`. [SET CONSTRAINTS](https://www.postgresql.org/docs/current/sql-set-constraints.html) · [CREATE TABLE](https://www.postgresql.org/docs/current/sql-createtable.html)

## Teste de concorrência

1. Use versão e isolamento do banco do projeto, fixture descartável e duas conexões, sessões ou workers independentes disputando o mesmo recurso. Preserve transações reais e a entrada normal.
2. Sincronize a disputa com barreira, latch ou bloqueio controlado. Confirme que o primeiro participante chegou ao ponto crítico, coordene a tentativa do segundo e libere o primeiro. Use timeout limitado e limpeza garantida. Evite sleeps arbitrários e confirme sobreposição.
3. Verifique o resultado de cada participante e o estado persistido. Para idempotência, confirme um único efeito visível mesmo após repetição. Para conflito, confirme erro ou retry previsto e ausência de escrita parcial. Varie a ordem quando ela mudar o resultado. Por exemplo, dispare o mesmo job com a mesma chave em dois workers isolados e confirme apenas um efeito depois que ambos terminarem.
4. Use o runner ou cliente já disponível. Se não houver banco ou sessões independentes, marque a verificação como BLOCKED. Evidência unitária pode cobrir a regra local.

## Configuração opcional na stack de teste

Para opções com valor padrão, valide a entrada normal com a variável ausente, vazia no arquivo de exemplo e preenchida com um valor de teste válido. Confira também como a stack descartável combina o exemplo com as substituições da suíte. Registre presença, tipo e resultado da validação em diagnóstico, sem emitir valores. Diferencie configuração inválida dos erros de autenticação ou do provedor.

## Operação em lote sobre funções existentes

- Reaproveite a função unitária já testada (pagar, fechar, lançar) dentro de uma transação só, em vez de reescrever a regra. Uma falha em qualquer item desfaz o lote inteiro.
- Trave os itens em ordem determinística (por id) e autorize cada um antes de ler saldo ou estado; dois lotes sobre os mesmos itens não podem travar um ao outro.
- Compare o total que a pessoa confirmou com a soma calculada no servidor depois das travas; se mudou, recuse sem gravar nada.
- Derive a chave de idempotência de cada item da chave do lote (por exemplo, chave + prefixo do id) e respeite o limite de tamanho da coluna. Na repetição: todos os itens com a chave devolvem o resultado anterior; só parte deles é recusa ("chave usada com outros itens").
- Grave uma linha de auditoria para o lote além do histórico de cada item. Teste a disputa com duas sessões reais pela entrada normal e confirme que só uma grava.
- Em PL/pgSQL, a variável de um `FOREACH ... IN ARRAY` deve ser escalar; não use campo de uma variável de linha como alvo do laço.

## Envelope sobre um caminho existente

Antes de embrulhar um caminho já existente (por exemplo, criar o pedido da equipe e depois ligá-lo a uma conta), leia o que esse caminho exige: papéis aceitos, marcas de sessão (`set_config` com flag local), estados e canais. Os papéis do envelope precisam ser um subconjunto dos papéis do caminho interno; papel que a tela mostraria e o servidor recusaria é promessa falsa. Teste cada papel pela entrada normal, inclusive os recusados, e confirme que a recusa não deixa pedido solto.

## Remendo de função por texto e contexto que o cliente viu

- Se a migration remenda uma função trocando um trecho da definição (por exemplo `replace(pg_get_functiondef(...), de, para)`), normalize o fim de linha nos dois lados, na definição viva e nos trechos de/para. Com `core.autocrlf=true`, o checkout grava CRLF e o trecho não é achado. Falhe alto quando o trecho não existir e teste o caso CRLF numa transação com `ROLLBACK`.
- Quando a decisão do cliente depende de um estado que pode mudar entre ler e enviar (a conta aberta da mesa, a sessão, a versão do carrinho), mande o identificador que o cliente viu e confira no servidor, com trava na linha, antes de gravar. Responda com um código próprio (ex.: 409 `table_session_changed`) e só depois da repetição por idempotência, para que repetir a mesma chave continue devolvendo o resultado original. A conferência no front sozinha não basta.
