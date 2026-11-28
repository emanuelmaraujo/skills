# Exemplo de identificador físico reutilizável

Uma pulseira identifica a comanda ativa de um cliente. A operação encerra a comanda, retorna a pulseira ao estoque e depois a vincula a outra comanda. Modele as fronteiras entre pulseira, leitor, terminal com sessão de operador, serviço de vínculo e histórico.

| Condição | Controle e verificação defensiva |
| --- | --- |
| Pulseira perdida ou entregue a outra pessoa | Permita suspender e revogar o vínculo. Use o identificador como referência de busca e autorize a ação no servidor. Confirme que uma pulseira revogada deixa de resolver uma comanda ativa. |
| Terminal ainda tem a atribuição anterior | Resolva o vínculo vigente no servidor e vincule cada ação ao seu contexto e à versão da atribuição conforme necessário. Confirme que eventos antigos não alteram a nova comanda nem expõem seus dados. |
| Dois terminais tentam atribuir a mesma pulseira | Aplique a regra de um vínculo ativo por identificador no escopo pertinente. Verifique com tentativas concorrentes e estado persistido. |
| Operação offline ou sincronização atrasada | Defina quais ações exigem confirmação online. Para ações permitidas offline, valide contexto, prazo e versão na sincronização. Confirme que o evento de um vínculo encerrado não é aplicado após a reatribuição. |
| Consulta da atribuição anterior | Isole a consulta corrente do histórico. Restrinja o histórico aos papéis autorizados e registre atribuição, revogação e reatribuição com mínimo de dados pessoais. Confirme que o atendimento atual não vê dados da comanda anterior. |

Registre proprietário de cada controle, critério de verificação e risco residual no relatório compartilhado. Este exemplo descreve verificações propostas.
