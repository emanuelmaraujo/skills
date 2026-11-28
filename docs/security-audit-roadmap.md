# Auditoria defensiva nas Agent Skills

## O que a pesquisa encontrou

A Cloudflare publica um protocolo com modos, orçamento, mapa de fronteiras, inventário de cobertura, validação separada e relatório estruturado. O repositório traz material por superfície e validadores de cobertura e achados. A adaptação local aproveita os princípios de rastreabilidade e confirmação, com execução restrita a revisão defensiva e verificações funcionais benignas. [Cloudflare security-audit-skill](https://github.com/cloudflare/security-audit-skill) · [Revisão consultada](https://github.com/cloudflare/security-audit-skill/tree/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8)

A coleção da Anthropic mostrou uma oportunidade complementar. Skill Creator separa a avaliação de gatilho da comparação de entregas sob as mesmas condições. Webapp Testing aguarda prontidão e inspeciona a página antes da ação e Frontend Design propõe planejar e criticar com o próprio briefing. O catálogo usa licenças por pacote, com exemplos Apache e alguns pacotes source-available. O método adotado é original e mantém preferência por ferramentas do projeto, mesmo quando Playwright, serviços externos ou agentes adicionais estão indisponíveis. [Coleção](https://github.com/anthropics/skills) · [Skill Creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) · [Webapp Testing](https://github.com/anthropics/skills/tree/main/skills/webapp-testing) · [Frontend Design](https://github.com/anthropics/skills/tree/main/skills/frontend-design)

## Lacunas e mudanças

| Área | Antes | Implementação |
| --- | --- | --- |
| Ativação por escopo | Auditoria ampla distribuída entre modelagem, revisão e controles | `security-audit` decide pontual, por diff ou ampla e encaminha cada superfície para skill especialista. |
| Cobertura e rastreabilidade | Matriz de API e trilhas de controle específicas | Registro superfície × fronteira × controle com revisão, escopo e estados bloqueado, pendente, fora de escopo ou revisado. |
| Confirmação | Casos de teste e evidência por skill | Estado de achado separado de severidade/confiança. Confirmação requer cobertura revisada e evidência independente. Validação estática não é apresentada como execução. |
| Reconciliação entre rodadas | Controle e reteste por caso | Sincronização por escopo e revisão, unidades ainda não revisadas visíveis e deduplicação por causa raiz preservando caminhos. |
| Fronteiras especializadas | API/tenant, frontend, defesa de agentes, CI e controles fortes | Mapa de CLI/local, serviços nativos, protocolos, disponibilidade e recuperação. A execução especializada precisa de ferramenta e revisão próprias. |
| Execução e cadeia de confiança | Guias de sandbox, ferramentas permitidas e segredos | Condições explícitas de isolamento, alternativa estática, verificação de origem/licença de skills e análise de artefatos como dados. |
| Relatório e consistência | Relatório humano compartilhado | Contrato JSON e verificador offline próprio. O relatório registra cobertura, prioridade, segunda leitura e reteste. |
| Avaliação de skills | Estrutura, links e cenários editoriais | Protocolo com baseline comparável, assertivas, teste de gatilho, revisão sem rótulo quando possível e medição de tempo/custo. |

## Roteiro de implantação

1. **P0 · Inventário piloto.** Escolha um projeto autorizado e fixe a revisão, dois papéis e três fronteiras relevantes. Comece por dados, autorização, efeitos irreversíveis e release. Liste unidades antes da auditoria e estabeleça o limite de tempo.
2. **P0 · Validação.** Rode as checagens normais permitidas com dados sintéticos. Peça uma segunda leitura para os riscos materiais. Cruze evidência, estados e controle compensatório. O validador deve aceitar casos pendentes e rejeitar confirmação sem base independente.
3. **P1 · Reteste e próxima rodada.** Reaproveite unidades estáveis e destaque regressões, caminhos novos, unidades bloqueadas e mudanças de revisão. Vincule correção a responsável e teste de retorno.
4. **P1 · Qualidade em runners.** Faça teste de ativação com positivos, caso vizinho, arquivo com instrução embutida e ferramenta indisponível. Compare com baseline no mesmo caso e relate custo quando medido.
5. **P2 · Domínios especializados.** Valide CLI e runtime nativo, nuvem e release em projetos que realmente tenham essas superfícies. Escolha uma skill adicional apenas quando o método não couber no roteiro atual.

## Evidência e limites

Os testes offline de contrato cobrem achado pendente, confirmação com e sem segunda evidência, unidade bloqueada, ID duplicado e referência inválida. O piloto de auditoria em código próprio requer ambiente e revisor autorizados. Publicar a referência no radar não instala o upstream nem libera execução de scripts externos.
