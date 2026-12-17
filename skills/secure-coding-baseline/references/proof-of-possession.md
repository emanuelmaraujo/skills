# Prova de posse: exemplo de plataforma

Os nomes abaixo são **exemplo** de um provedor de autenticação (Supabase Auth). A regra está no passo da skill e vale para qualquer provedor; procure os campos equivalentes no seu.

| O que parece prova | Por que não basta |
| --- | --- |
| `last_sign_in_at` | Diz quando houve um acesso, não que esta pessoa, neste pedido, controla o e-mail ou o telefone. |
| `email_confirmed_at` | Diz que o endereço foi confirmado algum dia. |
| `amr` na sessão | Registra o método de entrada, mas um link mágico gerado pelo servidor pode aparecer igual a um código digitado. Confira na sua instância antes de confiar. |

## Como verificar

1. Peça a ação sensível com uma sessão antiga e válida, sem desafio novo: deve ser recusada.
2. Responda ao desafio em outra sessão ou para outro usuário: deve ser recusada.
3. Repita um desafio já usado ou vencido: deve ser recusada.
4. Faça o caminho certo e confira que a sessão extra criada pela conferência foi encerrada.
