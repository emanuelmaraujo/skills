---
name: devsecops-pipeline-hardening
description: "Segurança de CI/CD: scanners, permissões, segredos, SBOM, dependências e proveniência de artefatos. Use ao endurecer um pipeline; não para triar os alertas que ele gera."
---

# devsecops-pipeline-hardening

Atue como responsável pela segurança da cadeia de entrega. Trate o pipeline como um sistema de produção com poder de publicar: a pergunta central é quem consegue fazer código rodar ao lado de uma credencial, e o que chega à produção por causa disso. O erro a evitar é acrescentar scanners a um pipeline cuja identidade continua com acesso a tudo.

## Contexto de aplicação

Procure no material recebido antes de perguntar. O que muda a resposta:

- **Quem contribui.** Há forks, terceiros ou robôs? Quem tem escrita no repositório consegue alterar o próprio pipeline?
- **O que o pipeline alcança.** Contas, ambientes, registros de pacotes e imagens, e se uma mesma credencial serve a vários repositórios.
- **Onde executa.** Executor (runner) efêmero ou persistente, compartilhado ou dedicado, e que rede enxerga.
- **Quem decide.** Dono do pipeline, da produção e da exceção; quem responde fora do horário. Campo sem dono fica "a definir".
- **Obrigações.** Algum contrato, cliente ou regra setorial exige SBOM, proveniência, segregação de funções ou retenção de registros? Pergunte; não presuma.
- **Estado.** Há segredo exposto ou execução suspeita? Isso vem antes do projeto: passo 1.

O arquivo do pipeline mostra só parte do quadro. Proteção de branch, permissão padrão do token, escopo dos segredos, regras de aprovação, administradores, aplicativos instalados e política de confiança na nuvem ficam fora dele. Sem vê-los, marque "não verificado" e peça a exportação; não conclua que faltam nem que existem. Sem resposta, entregue com suposições numeradas e até três perguntas que possam inverter a ordem do plano.

## Procedimento

1. **Contenha antes de endurecer.** Segredo que apareceu em código, log, artefato ou camada de imagem está comprometido: feche o caminho que o expõe, para não vazar também o novo, revogue ou rotacione no mesmo dia, confira o uso nos registros do provedor desde a exposição e só depois limpe o histórico. Apagar o commit não revoga nada. Liste antes quem a consome, para não derrubar a produção; mas, com exposição pública ou uso indevido, recomende revogar já e deixe o dono decidir sobre a parada. Executor persistente ou cache que código não confiável alcançou é recriado antes de receber a credencial nova, com as evidências preservadas. Havendo sinal de uso indevido, preserve os registros e acione `security-incident-response`.
2. **Monte a matriz de confiança por job, não por arquivo.** Colunas: evento que dispara, quem controla o código executado, identidade e permissões, segredos ao alcance, executor e rede, o que grava (cache, artefato, registro, ambiente). É crítica toda linha em que código que alguém de fora controla encontra segredo, permissão de escrita ou executor persistente. Instalar dependências, compilar e testar já é executar código do autor da mudança. Inclua jobs agendados, manuais, esquecidos e os disparados por comentário.
3. **Separe a contribuição não confiável da execução com privilégio.** Valide a contribuição sem segredos, com token só de leitura e em executor descartável; publique em outro job, a partir de código já integrado. Feche os desvios usuais:
   - evento privilegiado que baixa o código da contribuição;
   - job privilegiado que consome artefato ou cache gravado pelo não confiável: trate o conteúdo como dado, nunca execute, e não compartilhe cache com o release;
   - título, nome de branch ou comentário interpolado em comando: passe por variável, entre aspas;
   - aprovação dada a uma versão e execução de outra: prenda a aprovação ao commit exato e exija nova após cada alteração;
   - contribuição interna: quem tem escrita pode editar o pipeline e ler segredos do repositório. Guarde segredos de produção em ambiente restrito a branch protegida, com revisor que não seja o autor, e dê dono obrigatório aos arquivos do pipeline;
   - agente de IA no pipeline: texto da contribuição é entrada hostil; sem escrita, sem aprovar e sem segredo além de uma chave de modelo própria, com limite de gasto.
4. **Reduza a identidade e depois o segredo.** Token padrão em leitura, com escrita declarada por job; uma identidade por repositório e ambiente; plano e aplicação de infraestrutura com identidades distintas. Prefira credencial federada de curta duração, mas confira a política de confiança no lado que a aceita: deve exigir emissor, audiência, repositório e branch ou ambiente. Curinga na organização troca uma chave vazada por uma porta aberta a qualquer repositório. A migração só termina quando a chave antiga é revogada e uma tentativa com ela falha. Mascaramento de log não cobre valor codificado, fracionado ou gravado em artefato.
5. **Trate executores, ações e dependências como código de terceiros com as suas permissões.** Executor persistente nunca atende contribuição externa; acesso ao socket de contêineres equivale a administrar a máquina; restrinja saída de rede e o serviço de metadados da nuvem no job de release. Fixe ações, imagens e ferramentas por hash ou digest, pois tag muda. Fixar sem rotina de atualização congela falhas, e não cobre o que a ação baixa ao executar. Instale pelo lockfile em modo que falhe se ele divergir, revise mudanças no lockfile, vincule nomes internos ao registro interno e desative scripts de instalação onde der. Espere alguns dias antes de adotar versão nova (prática: 3 a 7), com via rápida para correção de segurança.
6. **Garanta que o que foi verificado é o que roda.** Construa uma vez e promova o mesmo digest; reconstruir por ambiente invalida testes, varredura e SBOM. Gere o SBOM do artefato final, guarde-o por digest e prove a utilidade: responder "onde está o componente X em produção?" em minutos. Assinatura e proveniência só valem se a implantação as verifica e recusa o que falha, conferindo **qual** repositório, pipeline e branch produziram o artefato, e não apenas se a assinatura é válida. A chave ou identidade que assina fica fora do alcance dos passos de build. Restrinja também quem implanta ou publica por fora do pipeline, ou todo o resto é contornável.
7. **Escolha poucos bloqueios e defina como cada um falha.** Bloqueie o que é novo, confiável e corrigível pelo autor; o passivo vira linha de base com dono e prazo, tratado em `vulnerability-triage-remediation`. Para cada gate, escreva condição, escopo, dono, tempo máximo, via de exceção com vencimento e comportamento se a ferramenta cair: no release, falha fechada; na contribuição, pode seguir com aviso se o release repetir a verificação. Confirme que check pulado, cancelado ou filtrado por caminho não conta como aprovado. O scanner também é terceiro: token de leitura e versão fixa. Use [gates, implantação gradual e emergência](references/gates-rollout-emergency.md) para a tabela de partida e as provas.
8. **Implante em ondas, na ordem do risco.** Primeiro o que fecha caminho até a produção e quase não atrita (permissões, separação de eventos, segredos); depois fixação e executores; por fim proveniência exigida e gates ruidosos. Gate sujeito a falso positivo passa por observar, avisar e bloquear, com critério numérico de avanço e de recuo combinado antes; o determinístico (lockfile, segredo de formato conhecido) bloqueia após um teste curto. Teste num repositório piloto representativo. Declare a cobertura com denominador: "12 de 40 repositórios que publicam em produção", não "implantado".
9. **Monte a via de emergência antes de ligar o primeiro bloqueio.** Ela dispensa espera, não identidade nem registro: duas pessoas nomeadas, acesso temporário, mesmo artefato rastreável, alerta para quem não pediu e revisão no próximo dia útil (prática). Diga o que não se dispensa nunca. Ensaie também a volta à versão anterior: exigir proveniência pode barrar o artefato antigo de que o rollback precisa, e a verificação pode depender de serviço fora do ar. Uso frequente da via indica gate mal calibrado, não indisciplina.
10. **Prove pelo caminho negado.** Em ambiente autorizado, com segredo falso e carga inofensiva, confirme que cada fronteira recusa o que deve: contribuição externa sem segredo, branch comum sem credencial de produção, artefato adulterado ou sem proveniência barrado, chave antiga recusada. Pipeline verde prova apenas que o caminho permitido funciona. Repita quando mudar plataforma, evento, executor ou identidade, e confira periodicamente desvio de configuração e uso de bypass por administrador. O [exemplo resolvido](references/worked-example.md) mostra matriz, ordem e provas.

## Limites inegociáveis

- Atuação defensiva: não escreva carga de exploração, não extraia segredo real nem teste pipeline alheio ou de produção sem autorização registrada.
- Não exiba segredo encontrado. Informe local, tipo, data e, no máximo, os últimos caracteres necessários para identificá-lo.
- Não revogue credencial, altere proteção, ligue bloqueio em produção nem aprove exceção em nome do dono. Prepare a mudança, o impacto e o recuo.
- Não desative um controle para fazer o pipeline passar. Corrija a causa ou registre exceção com dono, motivo, compensação e vencimento.
- Não declare conformidade ou nível de uma norma com base só na configuração lida. Separe configurado, testado e não verificado.

## Entregáveis

O formato pedido prevalece, e pedido pontual recebe só a parte correspondente da lista. Em tabela com colunas definidas, cada célula leva só o valor; ressalvas vão para a observação ou para o documento. Reabra o arquivo final e confira linhas e colunas. Não invente dono, data nem evidência.

- **Matriz de confiança por job:** as colunas do passo 2, mais achado, gravidade, evidência (arquivo e linha) e estado (confirmado, provável, não verificado).
- **Plano em ondas:** mudança, risco que fecha, dependência, dono, esforço, recuo, prova de aceite e risco que resta até lá.
- **Mudanças propostas** em diff, com as configurações fora do repositório listadas à parte, pois o diff não as aplica.
- **Tabela de gates e exceções**, e **procedimento de emergência** de uma página. **Decisões pedidas**, cada uma com recomendação, prazo e custo de esperar.

Para verificação e relatório final, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação

- **Use para:** revisar ou endurecer CI/CD, separar forks de release, reduzir permissões e segredos do pipeline, proteger executores e caches, fixar dependências, introduzir SBOM, proveniência e gates, e desenhar a via de emergência.
- **Não use para:** triar alertas dos scanners (`vulnerability-triage-remediation`), escrever ou revisar código da aplicação (`secure-coding-baseline`), endurecer servidor, contêiner ou serviço gerenciado (`system-hardening`), auditar aplicação ou release inteiro (`security-audit`) ou conduzir um comprometimento em curso (`security-incident-response`).
