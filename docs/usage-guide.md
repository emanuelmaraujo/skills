# Guia de uso da biblioteca

Este guia é prático: reúne as **96 skills** (em 16 grupos, catálogo completo no [README.md](../README.md)), os **21 agentes** e os **12 perfis de instalação**. Os detalhes de cada skill estão no `SKILL.md` dela; a maturidade e as limitações de cada agente estão em [agents/README.md](../agents/README.md). Para a operação detalhada dos 8 agentes de investigação cibernética e pentest autorizado, veja o [guia prático de investigação cibernética](cyber-investigation-playbook.md).

## 1. Instalar e conferir

```
cd D:\Dev\skills
git pull
python scripts/skills.py install          # instala todas as 96 skills (Claude Code, Codex, Gemini CLI e Antigravity)
python scripts/agents.py install          # instala todos os 21 agentes (~/.claude/agents, ~/.codex/agents, ~/.gemini/config/agents)
python scripts/skills.py doctor           # confere instalação, integridade e links (sem chamada ao modelo)
python scripts/agents.py status
```

- As skills são links para `skills/` (e entrada única de manifesto no Antigravity): um `git pull` já atualiza o conteúdo.
- Os agentes são arquivos gerados com marca de autoria: depois de um `git pull` que mude `agents/`, rode `agents.py install` de novo.
- **Importante sobre perfis (`--profile`):** a instalação por perfil é **aditiva** — ela adiciona os links/entradas daquele perfil e **não remove** skills já instaladas anteriormente. Se você já tem a biblioteca inteira instalada e quer trocar para um perfil reduzido, rode `python scripts/skills.py uninstall` antes de rodar `install --profile <perfil>`.
- **Atenção ao `--probe`:** `doctor --probe --agent codex` e `--agent claude` verificam descoberta sem chamada paga ao modelo; `--agent antigravity` chama o modelo (`agy -p`).

## 2. Skills, perfis e diferenças entre roteamento, descoberta e eficácia

A biblioteca cobre **96 skills** distribuídas em **12 perfis** (`library.json`, incluindo `core` e `cyber-investigation`):

| Perfil | Grupos | Skills | Para |
| --- | --- | ---: | --- |
| `core` | 6 skills transversais | 6 | Núcleo mantido por `focus` em todo projeto |
| `all` | todos os 16 grupos | 96 | Biblioteca inteira |
| `web` | `web-build`, `web-quality`, `seo` | 17 | Produto web do conceito à verificação |
| `creative` | `brand-visual`, `motion-media`, `social-growth` | 17 | Marca, peças, motion e campanhas |
| `engineering` | `engineering`, `appsec`, `ai` | 18 | Backend, APIs, SaaS e segurança de aplicação |
| `security` | `appsec`, `infosec` | 15 | Segurança de aplicações e da organização |
| `cyber-investigation` | `cyber-investigation`, `appsec`, `infosec` (+ `ai-agent-hardening`) | 22 | Investigação cibernética autônoma: DFIR, malware, forense de agentes de IA, sandbox, OSINT/CTI, threat hunting e segurança defensiva |
| `business` | `business`, `social-growth` | 12 | Descoberta, investimento e entrega de projetos |
| `executive` | `business`, `it-management`, `leadership-comms`, `office-analytics` | 20 | Gestão executiva, TI, liderança, BI, automação e documentos |
| `it-leadership` | `it-management`, `leadership-comms`, `business`, `infosec` | 23 | Coordenação e governança de TI, ITSM, liderança e segurança |
| `productivity` | `office-analytics`, `leadership-comms` | 8 | Documentos, planilhas, apresentações, BI, comunicação e liderança |
| `education` | `learning-research`, `office-analytics` | 10 | Tutoria adaptativa, preparação para provas, design instrucional, carreira/entrevistas, pesquisa científica e produtividade de estudos |

As 13 skills corporativas adicionadas em 2026-12 (`strategic-it-management`, `it-service-management`, `vendor-contract-management`, `enterprise-automation-design`, `organizational-change-management`, `team-leadership-management`, `executive-communication`, `negotiation-decision-support`, `business-intelligence-analysis`, `corporate-document-production`, `spreadsheet-analysis-engineering`, `executive-presentation-design`, `professional-productivity-management`) e as 7 skills de `business` aprofundadas estão detalhadas em [corporate-intelligence-evolution.md](corporate-intelligence-evolution.md).

As 4 skills educacionais e científicas (`adaptive-learning-tutor`, `exam-preparation`, `instructional-design`, `academic-evidence-research`) estão detalhadas em [learning-science-and-research-evolution.md](learning-science-and-research-evolution.md), e o fluxo prático para concursos, certificações e estudos (com workspace privado portátil) está em [study-and-exam-workflow.md](study-and-exam-workflow.md).

**Não confunda quatro estágios distintos:**
1. **Roteamento lexical (`python scripts/skills.py route "<pedido>"`):** ranking BM25 offline sobre nomes e descrições — serve para pré-filtrar ou testar clareza de vocabulário sem modelo; **não prova descoberta nem ativação**.
2. **Descoberta:** a plataforma lista a skill ou o agente no contexto inicial da sessão (`codex debug prompt-input` ou evento `init` do Claude Code).
3. **Ativação real:** o modelo escolhe e carrega a skill diante de um pedido natural sem citá-la.
4. **Eficácia entregue:** o resultado final verificado melhora em relação à linha de base (as 13 novas skills e os 4 novos agentes ainda **não** passaram por avaliação empírica paga; são validados estruturalmente e evoluem pelo uso real).

### Skills técnicas e criativas aprimoradas no ciclo anterior (PRs #26–#32)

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
| `research-intelligence` (experimental) | Para escolher tecnologia, checar plataformas, comparar ferramentas, avaliar literatura científica/vieses/tamanhos de efeito e verificar DOIs e fatos (`academic-evidence-research` sob demanda) | Para decidir por você |
| `strategic-advisor` (experimental) | Para defender investimentos, revisar roadmaps/portfólio de TI, comparar trade-offs executivos ou fazer red team de propostas antes da diretoria | Para editar arquivos, programar ou substituir parecer jurídico |
| `chief-of-staff` (experimental) | Para consolidar múltiplas frentes/atas, preparar reuniões executivas, filtrar prioridades e rastrear compromissos e bloqueios | Para enviar mensagens, alterar agendas ou agir em sistemas externos |
| `business-analyst` (experimental) | Para diagnosticar processos AS-IS/TO-BE, investigar queda de KPIs, especificar requisitos e escolher entre processo, low-code, API ou IA | Para implementar código ou alterar planilhas diretamente |
| `leadership-coach` (experimental) | Para preparar feedbacks difíceis (SBI), delegação situacional, 1:1s, PDIs e mediação de conflitos mantendo o julgamento humano | Para diagnósticos clínicos/psicológicos ou decisões formais de RH/jurídico |
| `cyber-investigation-lead` (preliminar) | Para casos de segurança ambíguos, contraditórios ou multi-domínio que pedem ACH, delegação a especialistas e dossiê consolidado | Para executar amostras diretamente ou alterar produção |
| `dfir-threat-hunter` (preliminar) | Para logs multi-fuso, árvore de processos, alertas EDR/SIEM (Falcon), regras Sigma/YARA-X e cobertura Purple Team benigna | Para buscas externas na internet ou execução de artefatos suspeitos |
| `malware-ai-forensics-analyst` (preliminar) | Para dissecar estaticamente scripts, pacotes/diffs de supply chain ou agentes de IA suspeitos sem shell nem web | Para testes dinâmicos (encaminhar plano ao `sandbox-lab-operator`) |
| `sandbox-lab-operator` (preliminar) | Para preflight fail-closed `P1`–`P6`, fixtures benignos (`lab_harness.py`) ou operação de VM externa verificada | Para executar amostras hostis no host local, WSL2 ou Docker Desktop sozinho |
| `cti-osint-analyst` (preliminar) | Para enriquecimento passivo de IPs/domínios/ASNs/hashes públicos com Admiralty, Modelo Diamante e OPSEC | Para varredura ativa, doxxing ou vazamento de hashes corporativos privados |
| `forensic-evidence-reviewer` (preliminar) | Para revisão independente (`APPROVE`/`REVISE`/`REJECT`) de dossiês antes de contenção ou decisão executiva | Para revisar o próprio dossiê ou editar arquivos |
| `authorized-pentest-lead` (preliminar) | Para coordenar avaliações técnicas autorizadas multi-superfície (web, APIs, infra, identidade, nuvem, código) com RoE, fronteira WSTG, cadeias de ataque e SARIF 2.1.0 | Sem autorização escrita/RoE ou para exploração autônoma contra terceiros |
| `threat-attribution-analyst` (preliminar) | Para OSINT forense e atribuição de ameaças com ACH, desconto de *false flag*/commodity, anti-doxxing e pacote de encaminhamento legal | Para desanonimização invasiva, doxxing ou acusações sem lastro |
| `learning-assessor` (experimental) | Para simulados cegos com gabarito travado, avaliação fria por rubrica (discursiva, SJT/BARS, entrevista) e auditoria psicométrica/factual de questões e materiais | Para explicações passo a passo, dicas ou edição de arquivos |
| `learning-architect` (experimental) | Para arquitetura multialvo (concursos, certificações, vagas, cursos), grafo de reaproveitamento e auditorias estratégicas de ROI/dependência de IA | Para sessões rápidas do dia a dia ou edição direta de registros/skills |

### Perfis corporativos e combinações naturais

Para máquinas dedicadas apenas a rotinas gerenciais (sem instalação prévia completa, ou após `uninstall`), é possível instalar um perfil corporativo menor:

```
python scripts/skills.py install --profile executive      # 20 skills (aditivo se já houver outras instaladas)
python scripts/skills.py install --profile it-leadership  # 23 skills (aditivo)
python scripts/skills.py install --profile productivity   #  8 skills (aditivo)
```

As skills e os agentes se combinam naturalmente pela tarefa (sem orquestrador rígido):
- **Proposta à diretoria:** `strategic-it-management` + `business-case-investment` + `executive-communication` + `executive-presentation-design` (e `strategic-advisor` para red team antes da reunião).
- **Transformação digital e automação:** `business-process-design` + `enterprise-automation-design` + `project-delivery-planning` + `organizational-change-management` (e `business-analyst` para diagnóstico AS-IS/TO-BE e dados).
- **Operação de TI e indicadores:** `it-service-management` + `business-intelligence-analysis` + `service-reliability-observability`.
- **Liderança e conversas sensíveis:** `team-leadership-management` + `executive-communication` + `negotiation-decision-support` (e `leadership-coach` para ensaiar a conversa).
- **Contratação e renovação de fornecedores:** `market-competitive-research` + `vendor-contract-management` + `third-party-security-assessment` + `business-case-investment`.
- **Coordenação semanal e comitês:** `professional-productivity-management` + `executive-communication` (e `chief-of-staff` para consolidar múltiplas notas/atas sem agir em sistemas externos).
- **Peças criativas (cartaz, carrossel, filme 2D ou 3D, corte de vídeo, deck, campanha de texto):** peça em linguagem natural, dizendo o que é, para quem e quais são os fatos. O fluxo `creative-production` escolhe a linguagem e as skills: `commercial-copywriting` e `audiovisual-scriptwriting` para palavras e história; `graphic-design-production`, `code-driven-motion-storytelling` e `3d-scene-and-motion-production` para produzir; `sound-design-and-audio-production` e `video-editing-and-post-production` para som e montagem. Um ajuste pequeno não passa por ele. Exemplos em [examples/creative-studio-v6](examples/creative-studio-v6/), referências em [creative-reference-library.md](creative-reference-library.md).
- **Concursos, certificações e estudos:** `exam-preparation` + `adaptive-learning-tutor` + `instructional-design` + `professional-productivity-management` (e `research-intelligence` com `academic-evidence-research` para validar normas e literatura primária). Veja o passo a passo completo em [study-and-exam-workflow.md](study-and-exam-workflow.md).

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

Ou peça na conversa: "use o agente security-auditor para…". A descoberta dos 21 agentes instalados em `~/.gemini/config/agents` pode ser conferida sem custo via `agy agents`.

## 5. Combinar agentes e skills

Cada agente já carrega a skill do seu papel (por exemplo, `security-auditor` carrega `security-audit`). As outras skills ativam pela tarefa, como sempre. Uma sequência comum:

1. **Construir** com a sessão normal: as skills ativam sozinhas.
2. **Verificar** com o `verification-engineer` (comportamento) e o `visual-critic` (renderizado).
3. **Revisar** com o `independent-reviewer`, e com o `security-auditor` quando tocar em fronteiras de confiança.

Exemplos técnicos e corporativos:

```
Implemente o filtro por período no dashboard. Depois, use o visual-critic para revisar a tela em 390 e 1440 px.
Use o creative-director para propor rotas para a landing da Prumo; depois construa a rota escolhida.
Use o principal-architect para decidir entre fila e cron para a conciliação; não implemente ainda.
Use o strategic-advisor para fazer red team do nosso business case de modernização de telefonia antes da diretoria.
Use o business-analyst para diagnosticar o gargalo de aprovação de compras e decidir entre ajustar o processo, Power Automate ou API.
Use o leadership-coach para preparar um feedback difícil (SBI) sobre atrasos recorrentes preservando respeito e clareza.
Use o chief-of-staff para consolidar estas três atas em decisões, compromissos com dono/prazo e bloqueios da semana.
```

### Limites de permissões por plataforma e uso proporcional de recursos

- **Permissões declaradas vs. aplicadas:** no **Claude Code**, `tools`/`disallowedTools` bloqueiam edição, shell e delegação nos agentes somente leitura (`strategic-advisor`, `chief-of-staff`, `business-analyst`, `leadership-coach`, `independent-reviewer`, `security-auditor`, `malware-ai-forensics-analyst`, `forensic-evidence-reviewer`, `learning-assessor`). No **Codex**, não há allowlist por agente — para garantir somente leitura de fato, rode a sessão pai com `--sandbox read-only`. No **Antigravity**, agentes sem `shell` declaram `commandExecutionPolicy: off` e `agy agents` confirma os agentes instalados, porém `init.tools` da sessão permanece mais amplo em `request-review` (trate como comportamental + aprovação). **Nenhum CLI substitui uma VM externa (Hyper-V Gen 2 / QEMU-KVM) para software hostil.** Ver detalhes em [cyber-investigation-playbook.md](cyber-investigation-playbook.md).
- **Uso proporcional de recursos:** não chame agentes por hábito. Para tarefas simples ou locais (um e-mail, uma planilha, uma pauta), a skill ativada na sessão normal basta e custa menos tokens. Em sessões de engenharia, auditoria ou análise documental local, use `claude --strict-mcp-config` (ou desative MCPs no Codex com `-c mcp_servers.<nome>.enabled=false`) para manter o contexto inicial enxuto.

## 5.1 Cuidados com dados corporativos e LGPD

- **Confidencialidade e minimização:** anonimize nomes de clientes, cooperados, colaboradores, CPFs, salários e cláusulas sensíveis sempre que não forem estritamente necessários para o raciocínio. Nunca envie dados corporativos confidenciais para serviços externos sem autorização institucional.
- **Zero automação oculta:** nenhuma skill ou agente habilita captura automática de e-mails, mensagens, agendas ou arquivos de terceiros, nem envia comunicações ou altera sistemas externos sem aprovação explícita.
- **Responsabilidade humana:** análises contratuais (`vendor-contract-management`), de pessoas (`team-leadership-management` / `leadership-coach`) e estratégicas (`strategic-advisor`) são apoio gerencial — **nunca** substituem parecer jurídico, decisão formal de RH/compliance ou avaliação clínica.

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
