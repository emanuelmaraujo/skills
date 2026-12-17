# Controles mínimos: evidência, denominador e armadilha

Consulta para o passo 2. A seleção e os prazos são prática desta skill, não exigência de norma. Se a organização já adota um framework, mantenha os nomes e identificadores dele.

| Controle | Evidência que basta para "verificado" | Denominador | Armadilha comum |
| --- | --- | --- | --- |
| Posse de domínio, DNS e contas principais | Titular, meio de recuperação e renovação vistos no painel | Todos os domínios e contas raiz | Conta no e-mail pessoal de quem saiu |
| Inventário | Duas fontes cruzadas, com data e diferença explicada | União das fontes | Contar só o que tem agente instalado |
| MFA | Exportação da política efetiva e tentativa de login sem segundo fator recusada | Contas que conseguem entrar, por tipo | Cadastrado não é exigido; exceções antigas |
| Privilégio | Lista de administradores, inclusive por grupo herdado | Todas as contas com poder de administrar | Conta de uso diário com privilégio |
| Desligamento | Data de saída × data do bloqueio, com sessões e tokens | Saídas do período, incluindo terceiros | Bloquear o e-mail e esquecer SaaS com login próprio |
| Atualização | Versão instalada e idade da correção pendente | Ativos do inventário, não só os gerenciados | Equipamento sem suporte fora do relatório |
| Exposição à internet | Verificação externa autorizada × lista do que deveria estar exposto | Endereços e domínios da organização | Acesso remoto de fornecedor esquecido |
| Proteção de equipamentos | Agente ativo e comunicando; alerta de teste recebido | Estações e servidores do inventário | Instalado, mas parado há semanas |
| Backup | Restauração com data, tempo e conteúdo conferido por quem usa | Sistemas e SaaS críticos | "Concluído com sucesso" sem restaurar |
| Isolamento da cópia | O administrador do ambiente principal não consegue apagá-la | Cópias dos sistemas críticos | Mesma credencial nos dois lados |
| Registros e alertas | Evento de teste localizado e alerta atendido por pessoa | Identidade, e-mail, administração, acesso remoto | Retenção menor que o tempo até descobrir |
| E-mail e pagamentos | Autenticação do domínio aplicada; alteração bancária confirmada por outro canal | Domínios que enviam; alterações do período | Política só em monitoramento, para sempre |
| Terceiros com acesso | Lista, dono interno, prazo e bloqueio quando fora de uso | Fornecedores com credencial | Conta genérica do prestador |
| Resposta | Ensaio com data, participantes e pendências | Funções da página de resposta | Plano guardado no sistema que caiu |

## Como graduar

- **Verificado** vale para o escopo e a data da evidência. Sem nova evidência em 90 dias, volta a "declarado" (prática; encurte para contas de administrador).
- **Parcial** traz n/total e a exceção mais perigosa, não só o percentual.
- Não calcule uma nota média do baseline: um administrador sem MFA não é compensado por treinamento em dia.
- Quando a evidência só puder vir do fornecedor, peça o relatório ou a tela, registre quem enviou e mantenha "declarado" até ver.

## Adaptação por contexto

- **Sem escritório ou sem servidor próprio:** identidade, SaaS, equipamento pessoal e recuperação de conta pesam mais que rede.
- **Operação com equipamento industrial, médico ou legado:** pode não aceitar agente nem atualização. Use isolamento, acesso controlado e janela combinada com quem responde pela operação física.
- **TI terceirizada:** a organização continua dona das contas raiz, do inventário, das cópias e da decisão de desligar. Inclua a devolução dos acessos na saída do contrato.

## Referências para conferir cobertura

[CIS Controls](https://www.cisecurity.org/controls/v8-1) 8.1 (2024-06) e [NIST CSF](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) 2.0 (2024-02); edições verificadas em 2026-12-16. Use-os para procurar omissões depois de montar o plano, não como ordem de execução. A tabela acima não é um mapeamento oficial de nenhum dos dois.
