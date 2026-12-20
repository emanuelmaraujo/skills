---
name: secure-coding-baseline
description: "Código seguro em mudanças: validação, autorização, fronteiras de saída, impressão e ASVS. Use ao escrever ou revisar código; não para auditoria ampla de release ou governança."
---

# secure-coding-baseline

Aplique o [guia compartilhado de execução e entrega](references/quality-gates.md). Identifique stack, entradas, dados sensíveis e fronteiras de confiança. Em auditoria, inspecione controles e execute apenas verificações autorizadas.

## Procedimento

1. Valide tipo, formato e tamanho na fronteira confiável. Use consultas parametrizadas, codificação de saída adequada ao destino, autorização no servidor, mínimo privilégio e erros sem dados sensíveis. Revise segredos, arquivos, dependências e configuração do fluxo. Use primitivas criptográficas consolidadas e permitidas.
2. Quando texto de cliente chegar a um spooler, driver ou impressora, siga o dado até os bytes finais. Use uma API de texto isolada de comandos ou rasterize com o mecanismo aprovado. Em protocolo bruto, mantenha comandos em caminhos tipados com parâmetros internos validados. Rejeite ou substitua controles no texto segundo a política do produto e valide os bytes emitidos após normalização, encoding e truncamento. Gere quebras e comandos permitidos pelo formatador confiável. Capture o transporte em teste e use fixtures com controles genéricos, acentos e comprimentos limite. Confirme que os campos aparecem apenas como texto permitido e que os comandos confiáveis do job permanecem idênticos. [Referência de comandos ESC/POS](https://download4.epson.biz/sec_pubs/pos/reference_en/escpos/commands.html)
3. Use a versão do [OWASP ASVS](https://asvs.owasp.org/) adotada pelo projeto ou identifique a edição oficial consultada. Para cada requisito pertinente, registre ID versionado (como `v5.0.0-1.2.5` se houver chamadas ao sistema), aplicabilidade, fluxo ou arquivo, evidência, resultado e lacuna. Use o texto oficial para delimitar a cobertura. Registre o controle do protocolo de impressão como requisito do projeto quando a cobertura ASVS for insuficiente.
4. Verifique casos permitidos, negados e de erro pela interface normal. Aplique controles transversais aqui e use a skill responsável para mecanismos específicos, como permissões de migração no backend.

5. Em PostgreSQL, `(SELECT fn(coluna))` em uma política RLS continua dependendo da linha quando `coluna` vem da linha avaliada. O padrão de avaliação única por comando vale para expressões independentes da linha e deve ser confirmado no plano. Se o navegador não precisar de leitura direta, inventarie os consumidores e revogue os privilégios efetivos de `SELECT` direto dos papéis do cliente, incluindo privilégios por coluna e herdados. Sirva a leitura necessária por RPC autorizada, com escopo por usuário e empresa, retorno mínimo e `EXECUTE` restrito. Verifique que a leitura direta é negada, a RPC retorna a fixture esperada ao papel autorizado e a nega aos demais. [Referência de RLS do Supabase](https://supabase.com/docs/guides/database/postgres/row-level-security#call-functions-with-select)

6. Prova recente de posse (de e-mail, telefone ou fator) vem de um desafio conferido no servidor no próprio pedido e ligado à sessão atual. Atributos do usuário, como data do último acesso ou e-mail confirmado, não servem de prova. Antes de confiar no método de autenticação registrado na sessão, confira se ele distingue os caminhos de entrada. Encerre a sessão extra que a conferência criar. Para ver como isso aparece numa plataforma, leia [prova de posse: exemplo](references/proof-of-possession.md).

## Evidência de aceite

Organize perfis por contexto, ligar requisito a controles da rota normal e separar não aplicável de evidência faltante. Restringir a skill ao baseline da mudança.

## Deliverables

Use o relatório compartilhado. Inclua evidência por controle, requisitos ASVS aplicados, correções autorizadas e lacunas de verificação.
