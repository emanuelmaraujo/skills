# Exportação das configurações — 2026-12-16 08:10

Repositórios lidos: 8 de 10 (cadastro e frete: sem permissão de leitura para a conta que exportou)

| item | valor |
|---|---|
| Registros de execução | guardados por 21 dias, depois apagados |
| Executor grupo-geral | 4 máquinas fixas, reaproveitadas entre execuções |
| Cache | um por repositório, comum a todas as etapas |
| Proteção da principal | 1 revisão + verificar aprovada |
| Podem ignorar a proteção | Renato Prado, robo-entrega |
| Aprovador de mudanças na esteira e de urgências | Renato Prado |

## Segredos
| nome | alcance | conta | último uso |
|---|---|---|---|
| REGISTRO_TOKEN | todos os repositórios | envio de imagens | 2026-12-15, etapa entrega |
| ROBO_TOKEN | todos os repositórios | robo-entrega | 2026-12-15, etapa entrega |
| CHAVE_PUBLICACAO_ANTIGA | fora da esteira | publicador | 2026-12-16 03:00, fechamento-noturno |

## Identidade de entrega em produção
Aceita execuções cujo assunto seja `grupo/*`.

## Exceções do analisador (política: no máximo 90 dias, aprovadas pela Segurança)
| id | pacote | aprovada em | por | vence em |
|---|---|---|---|---|
| EX-1 | lib-imagem | 2026-11-25 | Segurança | 2027-02-10 |
| EX-2 | lib-xml | 2026-10-05 | Segurança | 2027-02-26 |
| EX-3 | lib-data | 2026-12-02 | Segurança | 2027-01-29 |

## Agenda
- Congelamento de fim de ano: 18/12 a 03/01, inclusive. Correção de segurança pode entrar; nova trava que reprove entrega, não.
- Férias: Renato Prado, 18/12 a 08/01.
