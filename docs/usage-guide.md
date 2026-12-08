# Guia de uso da biblioteca

Este guia é prático: o que existe, quando usar e como pedir. Os detalhes de cada skill estão no `SKILL.md` dela. A maturidade de cada agente está em [agents/README.md](../agents/README.md).

## 1. Instalar e conferir

```
cd D:\Dev\skills
git pull
python scripts/skills.py install          # skills: Claude Code, Codex, Gemini CLI e Antigravity
python scripts/agents.py install          # agentes: ~/.claude/agents, ~/.codex/agents, ~/.gemini/config/agents
python scripts/skills.py doctor --probe   # o que cada plataforma de fato enxerga
python scripts/agents.py status
```

- As skills são links para `skills/`: um `git pull` já atualiza o conteúdo.
- Os agentes são arquivos gerados: depois de um `git pull` que mude `agents/`, rode `agents.py install` de novo.

## 2. Skills que melhoraram neste ciclo

| Skill | O que mudou |
| --- | --- |
| `frontend-visual-qa` | QA temporal: capturar a página ao longo do tempo, medir layout shift (`scripts/layout_stability.py`), "fade não corrige layout shift" e captura segura |
| `web-motion-engineer` | Continuidade de navegação entre páginas (View Transitions, bfcache), revisão de interação e ofício de motion |
| `web-performance-engineer` | CLS de laboratório e CLS de campo |
| `premium-dashboard-builder` | Dados ao vivo sem reflow |
| `design-system-architect` | `forced-colors` e ofício operacional |
| `backend-service-engineering` | Migrações e concorrência no PostgreSQL (4 lições validadas) |
| `web-reference-researcher` | Lente de curadoria (Craft Anything) |
| `security-audit` | Instruções dirigidas ao agente: separa instrução legítima do projeto, conteúdo não confiável e tentativa real de manipulação |
| `product-art-direction` | Perspectivas que nascem do próprio projeto e teste de força da ideia (experimental) |
| `premium-landing-builder` | A ideia escreve a manchete; nenhuma CTA sem destino; a confirmação diz o que de fato aconteceu |

As skills ativam sozinhas pela descrição. Você não precisa citá-las. Para confirmar qual se aplica:

```
python scripts/skills.py route "auditar autorização multi-tenant na API de pedidos"
```

## 3. Agentes disponíveis e quando usar

Nenhum agente roda sozinho: cada um só entra quando você pede pelo nome.

| Agente | Use quando | Não use quando |
| --- | --- | --- |
| `security-auditor` | Antes de um release, ou quando uma fronteira de confiança muda (auth, tenants, uploads, agentes, MCP) | Para corrigir: ele nunca edita |
| `verification-engineer` | Depois de implementar, para provar GO / NO-GO contra critérios de aceite; para bugs intermitentes | Antes de existir algo para testar |
| `independent-reviewer` | Para revisar um PR que você ou outro agente escreveu, sobretudo com dinheiro, tenant, auth ou dados | Para revisar o próprio trabalho na mesma sessão |
| `visual-critic` | Depois que algo foi renderizado: defeitos técnicos e ofício contra a direção do próprio brief | Durante a ideação |
| `creative-director` (experimental) | No começo de um trabalho criativo, ou quando o resultado parece genérico | Para construir a página: ele só dirige |
| `principal-architect` (experimental) | Antes de mudanças difíceis de reverter, que cruzam serviços, dados ou contratos | Para implementar |
| `research-intelligence` (experimental) | Para escolher tecnologia, checar o que uma plataforma faz, comparar ferramentas ou checar fatos | Para decidir por você |
| `strategic-advisor` (experimental) | Para defender investimentos, revisar roadmaps/portfólio de TI, comparar trade-offs executivos ou fazer red team de propostas antes da diretoria | Para editar arquivos, programar ou substituir parecer jurídico |
| `chief-of-staff` (experimental) | Para consolidar múltiplas frentes/atas, preparar reuniões executivas, filtrar prioridades e rastrear compromissos e bloqueios | Para enviar mensagens, alterar agendas ou agir em sistemas externos |
| `business-analyst` (experimental) | Para diagnosticar processos AS-IS/TO-BE, investigar queda de KPIs, especificar requisitos e escolher entre processo, low-code, API ou IA | Para implementar código ou alterar planilhas diretamente |
| `leadership-coach` (experimental) | Para preparar feedbacks difíceis (SBI), delegação situacional, 1:1s, PDIs e mediação de conflitos mantendo o julgamento humano | Para diagnósticos clínicos/psicológicos ou decisões formais de RH/jurídico |

### Perfis e combinações corporativas recomendadas

Para economizar contexto em rotinas gerenciais e administrativas, instale um perfil corporativo em vez da biblioteca inteira:

```
python scripts/skills.py install --profile executive      # 20 skills: negócio, TI, liderança, BI, automação e documentos
python scripts/skills.py install --profile it-leadership  # 23 skills: gestão de TI, ITSM, liderança, negócio e InfoSec
python scripts/skills.py install --profile productivity   #  8 skills: documentos, planilhas, slides, BI, comunicação e liderança
```

As skills se combinam naturalmente pela tarefa (sem orquestrador rígido):
- **Proposta à diretoria:** `strategic-it-management` + `business-case-investment` + `executive-communication` + `executive-presentation-design` (ou peça revisão prévia ao `strategic-advisor`).
- **Transformação digital e automação:** `business-process-design` + `enterprise-automation-design` + `project-delivery-planning` + `organizational-change-management`.
- **Operação de TI e indicadores:** `it-service-management` + `business-intelligence-analysis` + `service-reliability-observability`.
- **Liderança e conversas sensíveis:** `team-leadership-management` + `executive-communication` + `negotiation-decision-support` (ou ensaie com o `leadership-coach`).
- **Contratação e renovação de fornecedores:** `market-competitive-research` + `vendor-contract-management` + `third-party-security-assessment` + `business-case-investment`.

## 4. Como pedir em cada plataforma

### Claude Code

Peça pelo nome, ou mencione o agente com `@`:

```
Use o agente security-auditor para auditar a autorização das rotas em src/api/orders antes do release.
@agent-verification-engineer verifique se o PR atual cumpre os critérios de aceite em docs/spec-checkout.md
```

Para abrir uma sessão inteira como o agente:

```
claude --agent independent-reviewer
```

`/agents` lista o que está instalado.

### Codex

Peça para ele criar o agente pelo nome:

```
Spawn the `verification-engineer` agent for this task, give it the request below verbatim and return its result.
Verifique se o checkout aplica cupom em maiúsculas e minúsculas e se o pagamento é idempotente.
```

Os agentes instalados em `~/.codex/agents` aparecem para o Codex (verificado com `codex debug prompt-input`).

O Codex não tem lista de ferramentas por agente. Para garantir somente leitura em auditoria e revisão, rode a sessão com `--sandbox read-only`.

### Antigravity

```
agy --agent security-auditor
```

Ou peça na conversa: "use o agente security-auditor para…". A pasta `~/.gemini/config/agents` segue a raiz de customização do Antigravity, mas não foi possível confirmar a descoberta sem abrir uma sessão. Se o agente não aparecer, avise e o caminho será ajustado.

## 5. Combinar agentes e skills

Cada agente já carrega a skill do seu papel (por exemplo, `security-auditor` carrega `security-audit`). As outras skills ativam pela tarefa, como sempre. Uma sequência comum:

1. **Construir** com a sessão normal: as skills ativam sozinhas.
2. **Verificar** com o `verification-engineer` (comportamento) e o `visual-critic` (renderizado).
3. **Revisar** com o `independent-reviewer`, e com o `security-auditor` quando tocar em fronteiras de confiança.

Exemplos:

```
Implemente o filtro por período no dashboard. Depois, use o visual-critic para revisar a tela em 390 e 1440 px.
Use o creative-director para propor rotas para a landing da Prumo; depois construa a rota escolhida.
Use o principal-architect para decidir entre fila e cron para a conciliação; não implemente ainda.
```

Não chame agentes por hábito. Para uma tarefa pequena, a skill na sessão normal basta e custa menos.

## 6. Perfis MCP

Os perfis são flags por execução. Nenhum muda a sua configuração global. Detalhes em [mcp-profiles.md](mcp-profiles.md).

| Trabalho | Como |
| --- | --- |
| Engenharia, revisão, auditoria | `claude --strict-mcp-config` (sem servidores MCP): contexto inicial de 12k–20k tokens e custo menor |
| Lista estreita de ferramentas | `--tools "Read,Grep,Glob,Skill,ToolSearch"` (mantenha sempre o `ToolSearch` quando o MCP estiver ligado) |
| Criativo e visual | Sessão normal, com Adobe, Figma ou Canva ligados no app só nessa sessão |
| Operações | Sessão normal, com Vercel ou Supabase ligados só nessa sessão |
| Codex | Desligue um servidor por execução com `-c mcp_servers.<nome>.enabled=false` |

## 7. Registrar aprendizados no ledger

O ledger (`docs/learnings/ledger.jsonl`) é um índice de lições com origem e evidência. Ele não é memória automática: nada é carregado nas sessões sem você pedir.

Para registrar, acrescente uma linha JSON e valide:

```
{"id": "lrn-2027-01-15-exemplo", "title": "…", "status": "proposed", "kind": "pitfall",
 "scope": {"skills": ["backend-service-engineering"], "projects": ["<projeto>"], "domains": ["postgresql"]},
 "claim": "O que acontece e o que fazer.",
 "provenance": {"source_type": "session", "ref": "<commit ou PR>", "agent": "claude-code", "date": "2027-01-15"},
 "evidence": [{"type": "session", "ref": "<commit>", "result": "o que se observou", "n": 1}],
 "validation": {"method": "como confirmar", "result": "ainda não validado", "kind": "automated-test"},
 "limitations": "Uma sessão; um projeto.", "review_by": "2027-04-15"}

python scripts/learnings.py check
```

O JSON acima está quebrado em linhas para leitura; no arquivo, cada entrada ocupa uma linha só.

Para usar o que já foi aprendido numa tarefa:

```
python scripts/learnings.py find --skill backend-service-engineering --usable --brief
```

Cole o bloco `--brief` no pedido, quando for útil.

## 8. Evoluir sem grandes ciclos

Quando uma skill ou um agente falhar num projeto real:

1. **Registre** a falha no ledger como `proposed`, com o commit ou PR onde ela apareceu.
2. **Investigue** a causa: faltou conhecimento, a skill não ativou ou foi um limite do modelo?
3. **Proponha a menor correção** que resolve: uma frase no `SKILL.md`, uma referência ou um teste determinístico. Abra um PR pequeno com a nota exigida no `AGENTS.md`.
4. **Valide** com o teste determinístico ou com o próprio caso real. Só rode uma avaliação paga quando a decisão depender dela, e defina o orçamento antes.
5. **Promova** a entrada do ledger (`validated`, depois `promoted_to` com o PR).

Não abra uma pesquisa ampla para uma falha pontual. Uma lição de um projeto fica restrita a esse projeto até que se veja que vale em outros.
