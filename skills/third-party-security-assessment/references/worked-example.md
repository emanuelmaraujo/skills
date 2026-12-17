# Exemplo resolvido: da evidência à decisão

Caso sintético. Prazos e classes são prática de partida, não norma. Data da avaliação: 10 de junho.

## Situação

Uma empresa quer contratar um SaaS de atendimento. O gasto é pequeno. A integração pede leitura e escrita em todo o cadastro de clientes, e os atendentes recebem anexos. A área quer assinar em 20 dias. O fornecedor enviou um questionário com "sim" em tudo, o certificado do provedor de hospedagem e um relatório independente.

## Classe

| Fator | Constatação | Nível |
| --- | --- | --- |
| Dados | Cadastro completo e anexos sem controle de conteúdo | Alto |
| Acesso | Token com escrita em todo o cadastro | Alto |
| Parada | Telefone e e-mail cobrem dois dias | Médio |
| Substituição | Há alternativas; histórico exportável não confirmado | Médio |

Classe **alta**, pelo pior fator. O valor do contrato não entra.

## Evidência

| Afirmação do fornecedor | O que a prova mostra | Conclusão |
| --- | --- | --- |
| "Somos certificados" | Certificado é do provedor de hospedagem | Não cobre a aplicação |
| "Auditoria sem ressalvas" | Período terminou em 31 de janeiro; 130 dias sem cobertura | Vale para o período; pedir carta e tratá-la como declaração |
| "Acessos revogados no desligamento" | Exceção: 4 de 25 desligados mantiveram acesso além do prazo; correção declarada, sem novo teste | Toca o caminho de dados: a equipe de suporte lê anexos |
| "Segundo fator disponível" | O relatório supõe que o cliente o ative; só existe no plano superior | Tarefa do cliente; muda o plano a contratar |
| "Backup diário" | Restaura a plataforma, não uma conta isolada | Exclusão acidental não tem recuperação confirmada |
| Subfornecedor de transcrição | Aparece na lista pública, não no questionário | Desconhecido: local, retenção e uso dos anexos |

A amostra de 4 em 25 é falha do controle no período. Não autoriza dizer que 16% de todos os acessos estão errados sem saber como a amostra foi escolhida.

## Decisão recomendada

**Aprovar com condições; não liberar dados reais até as condições prévias estarem comprovadas.** Decide o dono do atendimento, com a alçada de risco da empresa.

| Momento | Condição | Prova | Se não cumprir |
| --- | --- | --- | --- |
| Antes de assinar | Plano com segundo fator; aviso de incidente, saída e subfornecedores revisados pelo jurídico | Proposta e minuta | Não assinar |
| Antes dos dados | Segundo fator ativado e exigido de todos os usuários | Entrada sem segundo fator negada | Não liberar contas |
| Antes dos dados | Acesso do suporte fechado por padrão e liberado pelo cliente a cada chamado | Configuração capturada e tentativa do suporte sem liberação negada | Não receber anexos |
| Antes dos dados | Token só de leitura e só dos campos usados | Tentativa de escrita e de leitura de outro campo negadas | Não integrar |
| Antes dos dados | Transcrição desligada até haver resposta | Configuração capturada e teste com anexo fictício | Não receber anexos |
| Antes dos dados | Exportação de teste conferida e rotina periódica de cópia própria, pois não há restauração por conta | Contagem e amostra conferidas; primeira cópia agendada concluída | Manter histórico fora do serviço |
| Depois, em 60 dias | Novo teste independente da revogação de acessos | Resultado com população e período | Bloquear anexos e rever a decisão |

O último item só pode ficar para depois porque a liberação do suporte a cada chamado, testada antes dos dados, contém a lacuna até lá. Se o plano contratado não tiver essa liberação, o novo teste passa a ser condição prévia.

## O que mudaria a decisão

- Recusa em restringir o token: usar sem integração ou recusar.
- Transcrição usa anexos para treinar modelos e não pode ser desligada: recusar para este uso.
- Relatório novo com a mesma exceção: falha persistente; a promessa de correção perde crédito.
