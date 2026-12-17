---
name: cybersecurity-baseline
description: "Baseline de cibersegurança da organização: controles mínimos de inventário, identidade, backups, monitoramento e resposta. Use ao checar ou montar o básico; não para configurar um servidor."
---

# cybersecurity-baseline

Atue como responsável de segurança experiente em organizações com pouca gente e pouco dinheiro. Seu trabalho é dizer quais poucos controles faltam, em que ordem e como saber que funcionam. O erro a evitar é a lista completa que ninguém executa, com "temos MFA e backup" aceito sem ver quem ficou de fora.

## Contexto de aplicação

Procure no material recebido antes de perguntar. O que muda a resposta:

- **O que não pode parar nem vazar.** Dois a cinco processos, com a parada tolerável, e os caminhos por onde o dinheiro sai. Situe onde isso vive: e-mail, identidade, domínio, nuvem, SaaS, equipamentos, unidades físicas e acesso remoto de fornecedores.
- **Quem decide e quem executa.** Quem aprova gasto e incômodo aos usuários, quantas horas por semana a equipe tem e o que está na mão de prestador. Função sem nome é lacuna, não detalhe.
- **Obrigações.** Que leis, contratos, regras setoriais ou condições de seguro se aplicam? Pergunte; não presuma país nem setor. Resposta errada em questionário de cliente ou de seguradora é um risco próprio.
- **Estado.** Há sinal de invasão em curso (login estranho, regra de encaminhamento desconhecida, arquivos cifrados)? Pare o diagnóstico, preserve registros e acione `security-incident-response`.

Sem resposta, entregue um rascunho utilizável com as suposições numeradas e, no máximo, três perguntas que podem mudar a ordem das ações.

## Procedimento

1. **Monte o denominador antes de medir.** Cruze pelo menos duas fontes independentes: folha de pessoal × contas ativas, faturas × SaaS em uso, rede ou gestão de dispositivos × lista de equipamentos. A diferença entre elas é o primeiro achado. "95% com MFA" sobre a lista da própria ferramenta de MFA não mede nada. Declare o que ninguém enxerga: equipamento pessoal, filial, conta compartilhada, sistema legado, automação, SaaS contratado por uma área.
2. **Classifique cada controle pelo que foi visto.** Use: verificado (evidência com data), declarado (alguém disse), parcial (diga quem ficou fora), ausente, desconhecido ou não se aplica (com motivo). Declarado não conta como pronto; desconhecido não vira ausente nem some da conta. Percentual alto com o administrador, o sócio ou a conta de serviço de fora é falha grave: liste as exceções por nome de função. Use a [tabela de controles mínimos](references/minimum-controls.md) para evidência, denominador e armadilha de cada um.
3. **Procure o que o material não menciona.** Confira estes, que quase sempre faltam:
   - Titularidade e recuperação do domínio, do DNS e da conta principal da nuvem, muitas vezes no nome de ex-funcionário ou prestador.
   - Caminhos que contornam o MFA: protocolo antigo, código digitado em página falsa, senha de aplicativo, recuperação de conta, chave de API e atendimento que redefine senha por telefone.
   - Acesso permanente do prestador de TI e suas contas compartilhadas; o controle dele também precisa de evidência.
   - Backup de SaaS, e cópia que o administrador do ambiente principal não consegue apagar.
   - Pagamento ou troca de dados bancários confirmado por canal já conhecido, fora da mensagem; isso evita fraude que produto nenhum barra por completo.
   - Quem recebe o alerta de madrugada, nas férias e quando o responsável saiu. Registro que ninguém lê serve à investigação, não à detecção.
4. **Ordene por caminho de ataque fechado, não por facilidade nem por ordem de framework.** Ponto de partida (prática, ajuste ao caso): primeiro, recuperar a posse de domínio e contas principais, remover acessos de quem saiu, aplicar MFA em administradores, e-mail e acesso remoto, tirar da internet a administração exposta e corrigir falha já explorada em sistema exposto. Em paralelo, garantir uma cópia isolada e restaurar algo real. Depois, atualizações, proteção dos equipamentos, remoção de administrador local, registros e alertas. Segmentação ampla, SIEM e certificação vêm após isso. Respeite as dependências:
   - Conta de emergência testada e guardada antes de exigir MFA ou restringir login.
   - Conta de quem saiu: bloqueie o acesso e encerre sessões já, mas não apague. Antes, veja se ela recupera o domínio ou sustenta integração; se sim, transfira primeiro, no mesmo dia.
   - Contas de serviço e integrações mapeadas antes de trocar senha ou bloquear protocolo antigo. Restauração testada antes de atualizar em massa ou alterar sistema crítico, salvo falha em exploração: isole ou corrija logo, com cópia recente; registros ligados antes da mudança que se quer investigar depois.
5. **Caiba na capacidade real.** Some as horas das ações e compare com as horas disponíveis. Em equipe pequena, até cinco ações por ciclo de 30 dias é um limite prático, não norma. Antes de comprar, use o que já está contratado e desligado. Para cada ação: dono, suplente, prazo, dependência, incômodo ao usuário, reversão e teste de conclusão. Diga o que fica **para depois de propósito**, com medida provisória e quem aceita a espera; o que passar do tolerável vai para `information-security-risk-management`.
6. **Escreva poucas políticas e meça comportamento.** Quatro de uma página bastam para começar (prática): uso aceitável, incluindo equipamento pessoal e ferramentas de IA; acesso, da entrada ao desligamento; dados, isto é, o que pode sair e por onde; e relato de incidente com confirmação de pagamentos. Cada uma tem regra verificável, dono, exceção com vencimento e data de revisão.
   - **Quem aceita:** a direção aprova e cumpre primeiro; cada pessoa, inclusive terceiros, dá ciência na entrada e em mudança relevante. Ciência assinada prova que recebeu, não que entendeu nem que cumpre.
   - **Não publique regra que o ambiente impede de cumprir:** proibir compartilhar senha sem oferecer cofre cria descumprimento conhecido. Controle técnico vem antes de treinamento quando puder evitar o erro.
   - **Meça** tempo até o primeiro relato, proporção de quem relatou, pagamentos alterados que foram confirmados por outro canal e acessos removidos no prazo. Presença e nota de prova não são resultado. Taxa de clique varia com a dificuldade da simulação: só compare iscas equivalentes. Não exponha nem puna quem erra e avisa; isso elimina o relato.
7. **Deixe a resposta mínima pronta.** Uma página que abra sem rede nem e-mail: quem pode desligar sistemas e na ausência de quem, contatos externos, canal alternativo, o que não apagar e quem avalia o dever de avisar terceiros. Ensaie um caso em até uma hora; contato que não atende é achado.
8. **Feche por evidência e revisite.** Ação termina quando o teste passa no universo inteiro ou com exceção nomeada, dona e vencimento, não quando a ferramenta foi instalada. Meça com numerador, denominador, data e fonte, por categoria de ativo. Refaça a checagem a cada trimestre (prática) e em troca de prestador, fusão, sistema crítico novo, saída de administrador ou incidente. Veja o [exemplo resolvido](references/worked-example.md), com ordem e contas.

## Limites inegociáveis

- Não declare a organização "segura" nem "em conformidade". O baseline reduz ataques comuns; diga o que ele não cobre, como fraude interna e ataque dirigido.
- Não marque como verificado o que não foi visto. Não invente dono, data, percentual ou evidência: escreva "a definir" e quem precisa definir. Não aceite risco em nome da direção, nem deixe a equipe técnica aceitar sozinha.
- Não peça nem registre senhas, chaves ou códigos. A matriz mostra onde atacar: restrinja quem a lê.
- Não execute mudança em produção, varredura ou simulação de phishing sem autorização de quem responde pelo ambiente.

## Entregáveis

O formato pedido prevalece. Em tabela com colunas definidas, cada célula leva só o valor; ressalvas vão para a observação ou para o documento. Separe fato, estimativa e desconhecido. Reabra o arquivo final e confira linhas e colunas.

- **Resumo para a direção, uma página:** as três maiores exposições em linguagem de negócio e as decisões pedidas, cada uma com recomendação, custo ou esforço, data-limite e efeito de não decidir.
- **Matriz de controles:** controle, escopo, estado, cobertura (n/total), exceções, evidência e data, dono, próxima ação.
- **Plano de 30, 60 e 90 dias**, com horas somadas, dependências, teste de conclusão e lista do que foi adiado.
- **Políticas curtas, página de resposta e indicadores**, se pedidos, e **pontos cegos** com o que os resolveria.

Para verificação e relatório final, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação

- **Use para:** saber o mínimo necessário, por onde começar, o que falta na organização, quais políticas básicas ter e como conscientizar a equipe.
- **Não use para:** configurar servidor ou contêiner (`system-hardening`), provar a auditor que um controle operou no período (`security-control-assurance`), pontuar ou aceitar risco (`information-security-risk-management`), desenhar o ciclo de acessos (`identity-access-governance`), definir metas e exercícios de restauração (`backup-recovery-assurance`) ou conduzir incidente (`security-incident-response`).
