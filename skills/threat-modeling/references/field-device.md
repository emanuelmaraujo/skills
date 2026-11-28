# Modelo defensivo para aparelho em campo

Exemplo: um terminal de loja opera sob uma identidade própria. O operador autentica sua sessão e o terminal envia relatos de pagamento a um serviço. Modele pareamento, operação, perda, revogação, substituição e reconciliação. Mostre as fronteiras com o operador, a rede, a empresa/filial, o backend e o provedor. Registre as premissas para operação offline.

| Cenário | Controle a revisar | Evidência defensiva |
| --- | --- | --- |
| Aparelho roubado ou perdido | Identidade por aparelho, autorização por operador e escopo, revogação no servidor e política offline explícita. | Revogue um aparelho sintético. A sessão revogada perde acesso no prazo previsto e a substituição preserva a trilha. |
| Identidade clonada | Vincule credenciais ao aparelho quando suportado, limite o escopo e preveja rotação ou bloqueio para uso conflitante. | Em fixture permitida, confirme que conflito de vínculo ou credencial revogada não autoriza novo efeito. Registre o risco residual quando a plataforma não provar a identidade física. |
| Relato forjado ou incoerente | Trate relato como alegação. Confirme vínculo com a intenção, escopo, valor e estado. Use evidência do provedor ou revisão autorizada quando o desenho exigir. | Um relato sintético sem confirmação ou com dados incoerentes segue a regra de pendência ou recusa, sem baixa indevida. |
| Replay ou evento fora de ordem | Aplique idempotência persistida, transições válidas e validade do evento conforme o contrato. | Repetição e reordenação sintéticas produzem o efeito esperado uma única vez e preservam o estado final. |

Para cada linha, registre responsável, estado da verificação, risco residual e ação pendente. Use identificadores sintéticos em logs e evidências.
