# Superfícies e controles

Consulta para o passo 2. Cada linha traz a pergunta que revela a falha, o controle que a corta e a prova mínima. Controles e limites aqui são prática, não exigência de norma. Adapte ao sistema; não preencha linha que não existe.

| Superfície | Pergunta que revela | Controle que corta | Prova mínima |
| --- | --- | --- | --- |
| Entrada de terceiros | Quem, sem login, consegue pôr texto no contexto? | Permissões reduzidas na execução que lê | Após ler conteúdo externo, a ferramenta com efeito é negada |
| Ferramenta de escrita | O servidor recusa sem depender do agente? | Autorização por objeto no servidor | Objeto de outro usuário é negado e nada muda |
| Ferramenta genérica | O que a credencial permite além do uso previsto? | Operações estreitas, com parâmetros fechados | Operação fora da lista é negada |
| Acesso à rede | O modelo escolhe o endereço ou parte dele? | Lista de destinos, conferida após resolver nome e redirecionamento | Destino fora da lista e redirecionamento não saem |
| Execução de código | O que o ambiente alcança: arquivos, rede, credenciais? | Ambiente isolado e descartável, sem segredo e sem rede por padrão | Leitura fora da área e conexão externa falham |
| RAG | A permissão vem da origem ou de uma cópia antiga? | Filtro na consulta com permissão atual | Documento revogado some dentro do atraso definido |
| Memória | Um conteúdo de hoje muda a execução de amanhã? | Gravação controlada, separada, com origem e validade | Dado de um usuário não aparece na sessão de outro |
| Identidade delegada | Quem o registro do destino mostra como autor? | Credencial curta, por destino, que preserva usuário e agente | Usuário desligado perde acesso também pelo agente |
| Aprovação | O que o aprovador vê é o que será executado? | Vínculo com argumentos, uso único, expiração | Argumento alterado após aprovar é negado |
| Conector | Quem percebe se a descrição ou o escopo mudar? | Versão fixada e comparação a cada mudança | Definição alterada fica bloqueada até revisão |
| Subagente | Ele recebe mais permissão do que a tarefa dele exige? | Permissão igual ou menor que a de quem delega | Subagente não chama o que o principal não pode |
| Saída exibida | A tela carrega imagem, link ou código vindo do modelo? | Tratar como texto, com carga externa bloqueada | Conteúdo externo não é carregado sozinho |
| Registro | O agente consegue ler, alterar ou apagar o próprio registro? | Gravação por fora, acesso restrito | Alteração pelo agente falha; segredo sintético não aparece |
| Parada | O que continua rodando um minuto depois? | Revogação, filas e agendamentos cobertos | Chamada posterior à parada é negada; tempo medido |

## Falhas que passam na revisão

- **Lista de bloqueio** de palavras, comandos ou endereços: há sempre outra forma de escrever. Use lista do que é permitido.
- **Destino permitido, conta errada.** Um serviço de arquivos ou mensagens liberado aceita também a conta de terceiros. Restrinja a conta ou o espaço, não só o endereço.
- **Aprovação lembrada** ("não perguntar de novo"): uma escolha de conveniência vira permissão permanente. Dê escopo e prazo.
- **Negação devolvida com detalhe.** O erro revela existência do objeto, caminho interno ou segredo, e volta ao contexto.
- **Falha que abre.** Serviço de política fora do ar deve negar operações com efeito; teste essa queda.
- **Separação só no nome.** Dois agentes com a mesma credencial, memória ou fila são um só para fins de permissão.
- **Teste ou modelo reserva** sem as mesmas restrições: o desvio por indisponibilidade também precisa da política.

## Conferência de cobertura

Depois de mapear os caminhos, use estas listas para procurar omissões, não como prova de conformidade. Ao citar item, leia-o na página e informe a edição, pois a numeração muda:

- [OWASP Top 10 for LLM applications](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/), edição 2026, verificado em 2026-12-16.
- [OWASP Top 10 for agentic applications](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/), "for 2026", publicado em 2025-12, verificado em 2026-12-16.
- [MITRE ATLAS](https://github.com/mitre-atlas/atlas-data/releases/tag/v2026.11), dados v2026.11, verificado em 2026-12-16.
