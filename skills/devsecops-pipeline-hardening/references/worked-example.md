# Exemplo resolvido

Caso sintético. Uma equipe mantém um repositório que aceita forks e publica uma imagem em produção. Pediu "colocar um scanner de vulnerabilidades". Recebemos só os arquivos do pipeline.

## Matriz de confiança

| Job | Evento | Quem controla o código | Identidade e segredos | Executor | Grava | Gravidade |
| --- | --- | --- | --- | --- | --- | --- |
| teste | contribuição, inclusive fork | qualquer pessoa | token com escrita; chave da nuvem no ambiente | persistente, compartilhado | cache comum | Crítica |
| release | integração na principal | revisores | mesma chave da nuvem | o mesmo | imagem com tag `latest` | Crítica |
| limpeza | agendado | branch principal | token com escrita | o mesmo | apaga imagens com mais de 30 dias | Média |

**Confirmado no arquivo:** o job de teste executa código de fork com segredo ao alcance. **Não verificado:** proteção da branch, quem administra, validade e escopo da chave, uso anterior. Os registros do provedor decidem se é só fragilidade ou também incidente.

**Leitura.** Scanner não fecha nenhuma linha crítica e, instalado no job de teste, receberia a mesma chave. Ele entra na terceira onda.

## Ordem proposta

| Onda | Mudança | Depende de | Prova de aceite | Recuo |
| --- | --- | --- | --- | --- |
| 0, hoje | Nesta ordem: suspender forks e retirar o segredo do job de teste; preservar registros, recriar o executor e limpar o cache; rotacionar a chave, entregue só ao release; examinar o uso | Lista de consumidores da chave | Job de teste não encontra a variável; chave antiga recusada | Emitir outra chave para o consumidor esquecido; nunca reativar a antiga |
| 1 | Token em leitura; executor descartável para contribuições; cache separado; aprovação de ambiente | Onda 0; via de emergência escrita e ensaiada | Fork não escreve; cache do release não muda | Desfazer por job |
| 2 | Credencial federada restrita a repositório e ambiente; ações por hash; implantação por digest | Dono da conta na nuvem | Outra branch e outro repositório são negados pelo provedor | Chave temporária, com vencimento |
| 3 | Scanner em observação; SBOM da imagem final; proveniência verificada na implantação | Onda 2; lista de digests antigos aprovados | Imagem adulterada recusada; rollback ensaiado | Gate volta a aviso |

Armadilhas que o plano evitou:

- Rotacionar a chave antes de retirá-la do job de teste exporia também a nova. Por isso a onda 0 começa pela retirada.
- A limpeza agendada podia apagar a versão anterior de que o rollback depende. Ela passa a preservar as versões que o rollback usa.
- Exigir proveniência no primeiro dia barraria a versão anterior, construída sem ela. Solução: lista fechada de digests antigos, de origem conferida, com vencimento. Imagens geradas no executor exposto são suspeitas até essa conferência.
- O executor persistente rodou código de fork: é recriado na onda 0, antes da chave nova; senão o release a entregaria a uma máquina possivelmente comprometida.

## Decisão pedida

> Autorizar hoje a suspensão de execuções de forks, a recriação do executor e a troca da chave. **Recomendação: sim.** Custo: contribuições externas ficam sem teste automático até a onda 1, e entregas param durante a recriação. Sem isso, quem abrir uma contribuição continua podendo alcançar a credencial de produção. Dono da conta: a definir. Pergunta que pode mudar a ordem: a chave serve a outros sistemas?
