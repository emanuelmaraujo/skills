# Evidência e contenção: consulta rápida

Prática profissional, não requisito de norma. Adapte ao ambiente e às autorizações.

## O que coletar, do mais volátil ao menos

| Situação | Primeiro | Depois | Armadilha |
| --- | --- | --- | --- |
| Conta comprometida | Sessões ativas, entradas com origem e dispositivo, tokens | Regras de encaminhamento, segundo fator, consentimentos, mensagens enviadas, arquivos abertos | Encerrar sessões antes de exportar a lista delas |
| Estação ou servidor | Memória, processos, conexões, usuários conectados | Imagem de disco, tarefas agendadas, serviços, logs locais | Cópia instantânea de disco costuma não incluir memória |
| Nuvem ou contêiner | Estado da instância, suspensão da recriação automática | Trilha de auditoria, papéis, chaves, imagem de origem | A instância substituída leva a prova junto |
| Aplicação ou API | Logs de acesso antes da rotação, sessões | Versão publicada, consultas ao banco, segredos acessíveis | Log sem corpo ou sem usuário não prova o que foi lido |
| Ransomware | Isolamento da rede, memória se viável, nota de resgate, amostra de arquivo cifrado | Contas administrativas, estado das cópias, saída de dados anterior | Tratar só a cifragem; a cópia dos dados pode ter ocorrido antes |
| Segredo exposto | Registros de uso da chave desde a exposição | Onde foi publicada, quem copiou, permissões | Apagar do repositório e não revogar |
| Fornecedor | Pedido escrito de preservação, com período e fontes | Acessos e integrações dele no seu ambiente | Aguardar o relatório final dele para agir |

Registro de cada item: identificador, descrição, origem, hora da coleta com fuso, quem coletou, método, hash, local de guarda e quem acessou depois.

## O que cada contenção faz e não faz

| Ação | Corta | Não corta | Custo para a prova | Verificação |
| --- | --- | --- | --- | --- |
| Isolar da rede, ligado | Comando remoto e movimento lateral | Processo local já em execução | Baixo; conexões ativas caem | Sem tráfego além do canal de gestão |
| Desligar | Cifragem em curso | Outras máquinas afetadas | Alto: perde memória | Máquina fora e escopo revisto |
| Trocar senha | Nova entrada com a senha | Sessões, tokens, chaves, aplicativos autorizados | Baixo | Tentativa antiga recusada |
| Encerrar sessões e tokens | Acesso atual | Persistência por regra, aplicativo ou conta nova; alguns tokens valem até expirar | Médio: exporte antes | Nenhuma atividade após o corte |
| Bloquear endereço ou domínio | Aquele caminho | Troca de infraestrutura pelo invasor | Baixo | Tentativas bloqueadas no log |
| Revogar chave de serviço | Uso da chave | Dados já obtidos | Baixo | Uso recusado; integração legítima migrada |
| Parar o serviço | Exploração em curso | Acesso obtido por outra via | Médio | Serviço inacessível por todas as rotas |

Se nenhuma ação reversível corta o dano, leve a irreversível a quem decide, com a perda estimada por hora de espera e a base da estimativa.

## Passagem de turno

Incidente longo falha na troca de pessoas. Passe por escrito: estado atual, ações em andamento com responsável, decisões pendentes e prazo, hipóteses descartadas e por quê, próximo comunicado. Quem recebe repete o entendimento antes de assumir.
