# Caminhos, estados da empresa e efeitos

Localize os caminhos que executam a mesma operação por handler, função chamada, tabela alterada e chamadores. Inclua RPCs públicas e internas alcançáveis, workers, webhooks e rotas legadas. Considere o papel efetivo, o dono, os grants e a aplicação de RLS quando a função usa `SECURITY DEFINER`.

| Caminho e papel | Ativa | Somente leitura | Bloqueada | Evidência |
| --- | --- | --- | --- | --- |
| Rota, RPC ou worker e operação real | Resultado, leitura e efeito esperado | Resultado, leitura e efeito esperado | Resultado, leitura e efeito esperado | Assertiva, estado persistido ou limite da revisão |

Preencha pelo contrato do projeto. Por exemplo, recebimento de saldo existente e venda nova podem ter regras distintas. Inclua isolamento entre empresas, prazo dentro e fora da tolerância, respostas e ausência de escrita em cada recusa. Distinga inspeção de verificação executada.

- **Conferir e gastar.** A leitura da disponibilidade e a baixa precisam de garantia sob concorrência. Verifique transação com trava ou atualização condicional equivalente. Confirme saldo final sem gasto duplicado.
- **Efeito fora da transação.** Persista a intenção com a mudança principal, por exemplo em outbox, e só publique após commit. Revise falha antes do commit, falha após o envio e retry. Use reconciliação quando a API externa não puder participar da transação.
- **Idempotência.** Para retomar a mesma operação, use chave estável derivada da identidade da linha/operação persistida no escopo correto. Confirme que retry, concorrência e novo processo mantêm a chave e que outra operação recebe outra chave.
- **Credencial de provedor.** Resolva o provedor e sua credencial pelo escopo de empresa e filial confirmado no servidor. Verifique com empresas sintéticas distintas e ausência de credencial. Se houver uma credencial de plataforma intencional, confira autorização e escopo explícitos para cada conta de destino, sem fallback silencioso.

Use dados sintéticos e papéis equivalentes aos reais no ambiente autorizado. Registre síntese dos controles e resultados sem dados pessoais ou credenciais.
