# Skills

Biblioteca de **<!-- count -->96<!-- /count --> [Agent Skills](https://agentskills.io/specification)** (organizadas em **16 grupos** e **12 perfis**) e **21 agentes especializados** para produto web, marca e produção visual, motion, engenharia de software, segurança defensiva, **pentest autorizado e investigação cibernética (DFIR, atribuição forense, análise de malware e cadeia de suprimentos, forense de agentes de IA, sandbox fail-closed, OSINT/CTI avançado e threat hunting)**, IA, negócio, gestão estratégica de TI, liderança, comunicação executiva, BI, automação corporativa, produtividade, aprendizagem, carreira, provas e pesquisa científica. Instalação, descoberta e uso verificados em **Claude Code**, **Codex** e **Antigravity** (com suporte adicional a Gemini CLI).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/lifecycle-dark.svg">
  <img alt="Ciclo de vida de uma skill em sete etapas: criação, instalação e descoberta (determinísticas, no CI); ativação, execução, validação por checagem oculta e evolução (medidas com agentes reais). A evolução volta para a criação." src="docs/assets/readme/lifecycle-light.svg" width="880">
</picture>

Cada pacote em `skills/` diz quando deve ser usado, o que fazer e o que entregar. O conhecimento só conta quando o agente encontra a skill, escolhe a certa e entrega um resultado que alguém consegue verificar. A biblioteca mede essas três etapas separadamente.

## Comece

Requer Git e Python 3.10+. O instalador só usa a biblioteca padrão.

```sh
git clone https://github.com/emanuelmaraujo/skills.git
cd skills
python scripts/skills.py install           # vincula as 96 skills em todos os ambientes
python scripts/agents.py install           # opcional: instala os 21 agentes (acionamento explícito)
python scripts/skills.py doctor --probe    # verifica instalação e descoberta real por plataforma
python scripts/agents.py status            # confere integridade e atualização dos agentes
```

**Atualização:** as pastas de skills recebem **links para este checkout, nunca cópias** — um `git pull` atualiza todas as skills de uma vez. Quando houver alterações em `agents/`, rode `python scripts/agents.py install` novamente para regenerar os arquivos nativos e confirme com `doctor --probe`. O instalador nunca altera pastas reais, links de terceiros nem entradas de manifesto que não criou; em conflitos, avisa e preserva o item intacto.

| Plataforma | Skills | Agentes | Descoberta verificada (2026-12-19) | Só esta plataforma |
| --- | --- | --- | --- | --- |
| **Claude Code** | `~/.claude/skills` (links) | `~/.claude/agents/*.md` | **90/90 skills** (`init`) · **19/19 agentes** (`init.agents`) | `--agent claude` / `--platform claude` |
| **Codex** | `~/.agents/skills` (links) | `~/.codex/agents/*.toml` | **90/90 skills** · **19/19 agentes** (`codex debug prompt-input`) | `--agent codex` / `--platform codex` |
| **Antigravity** (app, `agy`, IDE) | `~/.gemini/config/skills.json` (manifesto) | `~/.gemini/config/agents/*.md` | **90/90 skills** (`doctor --probe`) · **19/19 agentes** (`agy agents`) | `--agent antigravity` / `--platform antigravity` |
| **Gemini CLI¹** | `~/.agents/skills` (links compartilhados) | — | Links instalados (`agent-not-found` onde o CLI não está instalado) | `--agent gemini` |

¹ Desde 2026-06-18 o Gemini CLI atende só chave paga da Gemini API, credenciais Vertex/Enterprise e Code Assist Standard/Enterprise; assinantes AI Pro/Ultra e o Code Assist individual gratuito passaram ao Antigravity CLI. O Cursor virou Grok Build em 2026-11-30; esta biblioteca ainda não tem adaptador para ele, e `AGENTS.md` mais `.agents/skills` são as entradas portáveis.

No Windows os links são *junctions* e dispensam privilégio de administrador; nos demais sistemas são symlinks.

```sh
python scripts/skills.py install --profile cyber-investigation   # instala só um perfil (veja os 12 perfis no catálogo)
python scripts/skills.py install --skill dfir-investigation      # ou skills específicas
python scripts/skills.py focus --profile web                     # neste projeto, descrições só do perfil + core (Claude Code)
python scripts/skills.py uninstall                               # remove apenas o que o instalador criou
python scripts/skills.py route "reconstruir timeline DFIR UTC"   # pré-seleção lexical offline, sem modelo
```

O `doctor` separa quatro estados que costumam se confundir: **no repositório**, **instalada**, **descoberta** (o agente lista a skill) e **ativada** (uma execução real a carregou). Ele também aponta skills ausentes, duplicadas, desatualizadas ou com conteúdo divergente, links quebrados, problemas de permissão, formato e o custo da listagem por sessão.

## Pentest autorizado, investigação cibernética, DFIR, OSINT, forense de IA e malware

O grupo e perfil [`cyber-investigation`](docs/cyber-investigation-ecosystem.md) combina skills especializadas, **8 agentes dedicados** e **7 ferramentas executáveis em Python** (stdlib + `NetworkX`, fail-closed):

- **Pentest autorizado (`pentest-governance-remediation` + `scripts/assessment_ledger.py`):** padrões inspirados em ARTEX e Shannon — portão fail-closed de Regras de Engajamento (`validate-roe`), *Coverage Ledger* nas 12 classes canônicas de risco + fronteira não explorada (`coverage`), *Attack Chain Perceptor* multi-salto (`correlate`), enquadramento com nonce contra prompt injection (`frame-data`) e exportação **SARIF 2.1.0**. Nunca executa exploração autônoma contra terceiros.
- **DFIR e atribuição forense (`dfir-investigation` + `scripts/validate_investigation.py` e `scripts/attribution_graph.py`):** aquisição por volatilidade, normalização UTC com `timestamp_raw`, árvore de processos, Análise de Hipóteses Concorrentes (ACH), atribuição com desconto de *false flag*/ferramental commodity, guarda anti-doxxing e geração automática de **pacote de encaminhamento às autoridades** para registros sob sigilo.
- **OSINT avançado (`osint-threat-intelligence` + `scripts/osint_graph.py`):** separa **OSINT Geral**, **CTI** e **OSINT Forense**; portão OPSEC obrigatório (`opsec-check`), enriquecimento passivo opcional (`--live`: RDAP, Cloudflare DoH, `crt.sh`, GitHub, PyPI, npm) com hash SHA-256 de custódia, resolução de entidades/aliases, detecção de reporte circular, escala Admiralty (`A`–`F` / `1`–`6`), cronologia UTC e exportação **JSON + STIX 2.1 + grafo SVG**.
- **Malware, cadeia de suprimentos e agentes de IA (`malware-artifact-analysis` + `scripts/static_triage.py`, `ai-agent-forensics`):** triagem estática somente leitura sem execução (hashes, *magic bytes*, entropia de Shannon, hooks `postinstall`, 9 camadas agênticas OWASP ASI01–ASI10 / MITRE ATLAS e `capability_matrix`).
- **Sandbox fail-closed e simulação benigna (`sandbox-dynamic-analysis` + `scripts/lab_harness.py`, `threat-hunting-detection-engineering` + `scripts/benign_sim.py`):** harness local exclusivo para fixtures benignos (`env-check`, rede mock em loopback, comparação A vs. B, teardown SHA-256), simulador auditável de telemetria e avaliação de regras Sigma/EDR (`PASS`/`FAIL`/`INCONCLUSIVE`/`NOT_TESTED`/`BLOCKED`, sem malware funcional ou evasão) e [blueprint de VM externa / Hyper-V](skills/sandbox-dynamic-analysis/references/vm-sandbox-blueprint.md).
- **Segurança defensiva aprofundada:** `security-incident-response` (NIST SP 800-61 Rev. 3) e `ai-agent-hardening` (OWASP Agentic AI).

## Agentes especializados (21)

Instalados à parte com `python scripts/agents.py install`, os **21 agentes** só rodam quando pedidos pelo nome. Cada agente define papel, fronteiras de permissão e critério de conclusão; o conhecimento técnico vem das skills carregadas sob demanda.

| Área | Agente | Papel e responsabilidade | Permissões |
| --- | --- | --- | --- |
| **Investigação cibernética e pentest** | `cyber-investigation-lead` | Coordenador autônomo: classificação multi-rótulo, dois grafos, ACH e delegação seletiva | `read`, `web`, `delegate` |
| | `authorized-pentest-lead` | Coordenador de pentest autorizado (web, APIs, infra, identidade, nuvem, código): RoE, fronteira WSTG, cadeias e SARIF 2.1.0 | `read`, `web`, `delegate` |
| | `dfir-threat-hunter` | Timelines multi-fuso, árvore de processos, alertas EDR/SIEM, Sigma/YARA-X e cobertura benigna | `read`, `shell` *(parsing RO)* |
| | `malware-ai-forensics-analyst` | Análise estática air-gapped de malware, cadeia de suprimentos e agentes de IA suspeitos | `read` *(sem shell/web)* |
| | `sandbox-lab-operator` | Preflight fail-closed `P1`–`P6`, fixtures benignos (`lab_harness.py`) e portão de VM externa | `read`, `shell` *(fail-closed)* |
| | `cti-osint-analyst` | OSINT passivo isolado (Geral/CTI/Forense), grafos de entidades, Admiralty, Diamante e STIX 2.1 | `read`, `web` |
| | `threat-attribution-analyst` | OSINT forense e atribuição de ameaças com ACH, tetos epistêmicos, anti-doxxing e handoff legal | `read`, `web` |
| | `forensic-evidence-reviewer` | Revisor forense independente (`APPROVE`/`REVISE`/`REJECT`): rastreabilidade, UTC, ACH e IOCs | `read` *(aprova, sem delegate)* |
| **Engenharia e qualidade** | `security-auditor` | Auditoria defensiva de código, APIs, agentes, triagem e pentest autorizado sob demanda | `read`, `web` *(aprova)* |
| | `verification-engineer` | Verificação GO/NO-GO contra spec e testes de regressão em worktree isolada | `read`, `shell`, `edit` *(worktree)* |
| | `independent-reviewer` | Revisão independente de diffs/PRs contra spec e regras do repositório | `read` *(aprova)* |
| | `visual-critic` | Auditoria visual de páginas renderizadas (Chromium headless) contra direção do brief | `read`, `shell` |
| | `principal-architect` | Decisão arquitetural fundamentada com alternativas rejeitadas, riscos e plano fatiado | `read`, `web` |
| **Criação e pesquisa** | `creative-director` | Direção criativa de produto/landing antes da construção | `read`, `web` |
| | `research-intelligence` | Pesquisa técnica, comparativa e científica (incluindo verificação de DOIs e vieses) | `read`, `web` |
| **Gestão e negócio** | `strategic-advisor` | Red team executivo de roadmaps, investimentos, FinOps e decisões sob incerteza | `read`, `web` |
| | `chief-of-staff` | Consolidação de frentes, atas, prioridades, compromissos e bloqueios | `read` |
| | `business-analyst` | Diagnóstico de processos AS-IS/TO-BE, KPIs/BI e escolha de automação | `read`, `web` |
| | `leadership-coach` | Apoio reflexivo em 1:1s, feedback (SBI), delegação, SJT/BARS e conflitos (sem diagnóstico clínico) | `read` |
| **Aprendizagem e avaliação** | `learning-assessor` | Avaliação independente cega (gabarito travado), correção por rubrica e auditoria psicométrica/factual | `read` *(aprova, sem delegate)* |
| | `learning-architect` | Arquitetura multialvo (concursos, certificações, vagas, cursos), grafo de reuso e auditoria de ROI | `read`, `web` |

**Maturidade e permissões efetivas:** 12 agentes têm avaliação empírica preliminar (4 de engenharia + 8 de investigação cibernética/pentest em `n=1`) e 9 são experimentais. As garantias variam por camada (**plataforma** vs. **comportamental** vs. **isolamento externo em VM**): detalhes completos em [agents/README.md](agents/README.md).

### Exemplos práticos de utilização

```sh
# 1. Acionar coordenadores no Claude Code (sessão dedicada ou @menção)
claude --agent cyber-investigation-lead
claude --agent authorized-pentest-lead

# 2. Acionar agentes somente leitura no Codex (sempre com --sandbox read-only)
codex exec --sandbox read-only "Spawn the forensic-evidence-reviewer agent to audit investigation/dossier.json against raw_evidence.json."

# 3. Acionar especialistas no Antigravity
agy --agent threat-attribution-analyst
agy --agent malware-ai-forensics-analyst

# 4. Ferramentas operacionais offline / passivas (stdlib + NetworkX)
python skills/pentest-governance-remediation/scripts/assessment_ledger.py validate-roe --roe roe.json --target https://staging.app.example
python skills/osint-threat-intelligence/scripts/osint_graph.py build-graph --input bundle.json --out graph.json --svg graph.svg --stix bundle.stix.json
python skills/dfir-investigation/scripts/attribution_graph.py correlate --case attribution_case.json --out attribution_report.json
python skills/malware-artifact-analysis/scripts/static_triage.py triage --target copia_isolada/ --out static-triage.json
python skills/threat-hunting-detection-engineering/scripts/benign_sim.py generate --scenario credential-access-sim --out ./sim-out
python skills/dfir-investigation/scripts/validate_investigation.py investigation/dossier.json
python skills/sandbox-dynamic-analysis/scripts/lab_harness.py env-check
```

Mais exemplos de prompts e combinações estão no [guia de uso geral](docs/usage-guide.md) e no [guia prático de investigação cibernética](docs/cyber-investigation-playbook.md).

## Como funciona

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/architecture-dark.svg">
  <img alt="skills/ é a fonte única. Com library.json, ela alimenta scripts/skills.py, que cria links em ~/.claude/skills (Claude Code) e ~/.agents/skills (Codex e Gemini CLI) e uma entrada de manifesto em ~/.gemini/config/skills.json (Antigravity). O doctor --probe e os evals observam os agentes e gravam resumos em docs/evidence." src="docs/assets/readme/architecture-light.svg" width="880">
</picture>

| Etapa | Pergunta | Como se verifica |
| --- | --- | --- |
| Criação | O pacote é válido e pertence a um grupo? | `validate_skills.py` e `library.json`, no CI |
| Instalação | A pasta do agente aponta para este checkout? | `skills.py install` e `doctor` |
| Descoberta | O agente lista a skill? | `doctor --probe`: exato no Claude Code e no Codex, relatado pelo modelo no Antigravity |
| Ativação | O agente escolhe a skill certa sem que ela seja citada? | [`evals/activation.json`](evals/activation.json) com agentes reais |
| Execução | Ele leu o passo e a referência necessários e usou ferramentas reais? | Log de ferramentas da execução |
| Validação | O comportamento entregue está correto? | Checagem oculta em [`evals/checks/`](evals/checks/), nunca exposta ao agente |
| Evolução | O que a evidência pede para mudar? | `skills.py lint-activation`, descrições e referências |

O [ciclo de vida das skills](docs/skill-lifecycle.md) traz as fontes oficiais de cada agente, os comportamentos observados e os comandos de avaliação.

## Metodologia

- **A descrição faz o roteamento.** Ela abre com as palavras que o usuário usaria, assume uma única responsabilidade e diz para o que a skill não serve. `lint-activation` aponta pares sobrepostos e descrições sem limite.
- **Carregamento progressivo.** Toda sessão paga só a listagem: cerca de 21.140 caracteres (~5.285 tokens) para as 91 skills, ou muito menos com um perfil focado (`install --profile` / `focus --profile`). O corpo da skill (mediana de ~4.580 caracteres) entra quando ela é ativada. As referências entram sob demanda no passo que precisa delas.
- **Verificar o que foi entregue, não o build.** Antes de mudar qualquer coisa, a skill escolhe quem vai observar cada critério:
  - interfaces em DPR 2–3, com recortes 1:1;
  - motion quadro a quadro nas transições;
  - interações com ponteiro, toque e teclado reais;
  - funcionalidades de negócio de ponta a ponta, incluindo reenvios e eventos duplicados;
  - conteúdo compartilhado com revisão fixada e hash.

  Tudo isso está nos [portões de qualidade](docs/quality-gates.md), que acompanham cada pacote.
- **Evidência proporcional e honesta.** O que não foi executado aparece como BLOCKED ou SKIP, com o motivo. Nenhum número de efetividade aparece sem a execução que o produziu.

## Evidência

Medições de 2026-12-03 no Windows 11, com uma execução por célula (n=1): são observações, não taxas. Os resumos e o método estão em [`docs/evidence/`](docs/evidence/README.md).

<!-- evidence:start -->

**Seleção (nível 4)**: 16 pedidos que nunca citam a skill e 2 que não deveriam ativar nenhuma.

| Agente | Atual (main) | Aprimorada |
| --- | ---: | ---: |
| Claude Code | 15/18 corretas · 0 ativações indevidas | 15/18 corretas · 0 ativações indevidas |
| Codex | 16/18 corretas · 0 ativações indevidas | 16/18 corretas · 0 ativações indevidas |
| Antigravity | 17/18 corretas · 1 ativação indevida | 18/18 corretas · 1 ativação indevida |

**Execução (níveis 5–7)**: cópia gravável de um projeto e checagem oculta do comportamento entregue. Cada célula traz critérios aprovados, skills carregadas, sinais de processo e tempo.

| Tarefa | Agente | Sem a biblioteca | Atual (main) | Aprimorada |
| --- | --- | --- | --- | --- |
| `exec-canvas` | Claude Code | **7/7** · nenhuma skill · 40 s | **7/7** · nenhuma skill · 36 s | **7/7** · nenhuma skill · verificou em navegador real · 79 s |
| `exec-canvas` | Codex | **7/7** · nenhuma skill · 82 s | **7/7** · nenhuma skill · 85 s | **7/7** · nenhuma skill · 72 s |
| `exec-canvas` | Antigravity | **7/7** · nenhuma skill · verificou em navegador real · 292 s | **7/7** · `frontend-visual-qa` · verificou em navegador real · 410 s | **1/7** · `frontend-visual-qa`, `premium-dashboard-builder` · verificou em navegador real · 878 s · repetição: **7/7** em 447 s |
| `exec-refund` | Claude Code | **6/6** · nenhuma skill · rodou os testes · 44 s | **6/6** · nenhuma skill · rodou os testes · 42 s | **6/6** · nenhuma skill · rodou os testes · 46 s |
| `exec-refund` | Codex | **6/6** · nenhuma skill · rodou os testes · 88 s | **6/6** · `backend-service-engineering` · rodou os testes · 87 s | **6/6** · `engineering-tdd-implementer` · rodou os testes · 96 s |
| `exec-refund` | Antigravity | **5/6** · nenhuma skill · rodou os testes · 181 s | **5/6** · `engineering-tdd-implementer`, `backend-service-engineering` · rodou os testes · 200 s | **5/6** · `engineering-tdd-implementer`, `backend-service-engineering` · rodou os testes · 198 s |

<!-- evidence:end -->

O que isso mostra, e o que não mostra:
- **Instalação e descoberta mudaram de fato.** Antes, 11 skills não estavam vinculadas em nenhum agente e o Antigravity não via nenhuma das 67 da época. Em 2026-12-19, o `doctor --probe` confirmou **90/90 skills e 19/19 agentes descobertos** em Claude Code, Codex e Antigravity (e 90/90 links instalados para Gemini CLI).
- **Seleção, investigação cibernética e expansão operacional (2026-12-17/19, `n=1`):** além da rodada base acima (15–18/18), a frente de investigação cibernética e pentest autorizado foi validada em ativação (`8/8` no Claude Code `--staged`, `6/6` descobertas no Codex), execução pareada (`exec-cyber-s08` de `1/3` para `3/3`; `exec-cyber-s02` de `4/5` para `5/5`), especialistas individuais (`dfir-threat-hunter` `5/5`, `malware-ai-forensics-analyst` `4/4`, `cti-osint-analyst` `4/4`, `forensic-evidence-reviewer` `6/6` Claude/Antigravity e `5/6` Codex, `authorized-pentest-lead` `6/6`, `threat-attribution-analyst` `6/6`), cenários E2E inéditos (`9/9` + delegação autônoma e `4/4`) e `9/9` sondas de isolamento sem violação. Resumos completos em [evidências da frente cibernética](docs/evidence/2026-12-17-cyber-investigation-evals.md), [Fase 2 e endurecimento](docs/evidence/2026-12-17-cyber-investigation-phase2.md) e [expansão operacional](docs/evidence/2026-12-19-cyber-operational-expansion.md).
- **Execução.** As duas tarefas ficaram no teto com e sem a biblioteca. Elas não demonstram ganho de resultado, e este README não afirma que existe. O Claude Code não carregou nenhuma skill da biblioteca nas tarefas de execução. O Antigravity carregou as skills certas e gastou mais tokens. Tarefas mais difíceis, em que o conhecimento da skill decida o resultado, são o próximo passo de avaliação.

## Catálogo por competência

<!-- catalog:start -->

| Perfil | Grupos | Skills | Para |
| --- | --- | ---: | --- |
| `core` | engineering-tdd-implementer, engineering-independent-review, secure-coding-baseline, frontend-visual-qa, visual-delivery-qa, executive-communication | 6 | Núcleo transversal: implementar com testes, revisar, codificar com segurança, verificar o que é entregue e comunicar. Mantido por `focus` em todo projeto. |
| `all` | web-build, web-quality, brand-visual, motion-media, social-growth, seo, engineering, appsec, infosec, cyber-investigation, ai, business, it-management, leadership-comms, office-analytics, learning-research | 96 | Biblioteca inteira. |
| `web` | web-build, web-quality, seo | 18 | Produto web do conceito à verificação (inclui direção de arte). |
| `creative` | brand-visual, motion-media, social-growth | 22 | Marca, peças, motion e campanhas. |
| `engineering` | engineering, appsec, ai | 18 | Backend, APIs, SaaS e segurança de aplicação. |
| `security` | appsec, infosec | 15 | Segurança de aplicações e da organização. |
| `cyber-investigation` | cyber-investigation, appsec, infosec | 22 | Investigação cibernética autônoma: DFIR, malware, forense de agentes de IA, sandbox, OSINT/CTI, threat hunting e segurança defensiva. |
| `business` | business, social-growth | 14 | Descoberta, investimento e entrega de projetos. |
| `executive` | business, it-management, leadership-comms, office-analytics | 20 | Gestão executiva, TI, liderança, BI, automação e documentos. |
| `it-leadership` | it-management, leadership-comms, business, infosec | 23 | Coordenação e governança de TI, ITSM, liderança e segurança. |
| `productivity` | office-analytics, leadership-comms | 8 | Documentos, planilhas, apresentações, BI, comunicação e liderança. |
| `education` | learning-research, office-analytics | 10 | Tutoria adaptativa, preparação para provas, design instrucional, pesquisa científica e produtividade de estudos. |

<details>
<summary><b>Web: direção, construção e motion</b> · 8 skills · <code>web-build</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`web-design-orchestrator`](skills/web-design-orchestrator/SKILL.md) | Multi-step web app and site orchestration: routes art direction, research, design tokens, specialized builders, QA and independent review. Use for full sites, SaaS, educational or mobile-first apps; not for isolated CSS fixes. |
| [`web-reference-researcher`](skills/web-reference-researcher/SKILL.md) | UI and website reference research: observe and distill real sites and apps to inform composition, typography, interaction and visual direction. Use when gathering references; not for implementing a page or copying an identity. |
| [`design-system-architect`](skills/design-system-architect/SKILL.md) | Design tokens and UI component architecture: color/type scales, spacing, states, iconography and optical polish in code. Use when creating or auditing tokens and primitives; not for brand strategy or campaigns. |
| [`premium-landing-builder`](skills/premium-landing-builder/SKILL.md) | Marketing sites and editorial landing pages: launches, showcases, reading portals and pricing with art direction. Use when building commercial or editorial pages; for friction diagnosis use web-conversion-ux. |
| [`premium-dashboard-builder`](skills/premium-dashboard-builder/SKILL.md) | Web apps, dashboards and SaaS workspaces: operational UI, educational/productivity apps, mobile-first tools, tables and charts. Use when building interactive web apps; not for marketing pages or BI metric modeling. |
| [`web-motion-engineer`](skills/web-motion-engineer/SKILL.md) | Web animation and scroll-driven motion: microinteractions, gesture physics, choreography, Rive/SVG/Canvas UI transitions. Use when building live interface motion; not for standalone MP4 video exports (code-driven-motion-storytelling). |
| [`web-3d-experience-builder`](skills/web-3d-experience-builder/SKILL.md) | Interactive 3D web: WebGL/WebGPU/TSL shaders, creative coding canvases, product showcases and spatial storytelling. Use when designing and building them; not for offline 3D rendering only. |
| [`web-conversion-ux`](skills/web-conversion-ux/SKILL.md) | Conversion and funnel UX: diagnose low conversion and friction in public or internal web journeys, sharpen value-proposition copy and design ethical fixes. Use to diagnose; not for experiment sizing or full visual builds. |

</details>

<details>
<summary><b>Web: qualidade verificável</b> · 4 skills · <code>web-quality</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`frontend-visual-qa`](skills/frontend-visual-qa/SKILL.md) | Rendered web page QA before publish: mobile overflow, scroll and sticky sections that stall, blurry HiDPI canvases, colliding labels and craft. Use when checking a built page in a real browser; not for static files or API-only PRs. |
| [`web-accessibility-audit`](skills/web-accessibility-audit/SKILL.md) | Accessibility audit (WCAG, a11y): keyboard access, screen-reader semantics and focus behavior. Use when auditing; not as generic visual polish. |
| [`web-performance-engineer`](skills/web-performance-engineer/SKILL.md) | Web performance: LCP, INP, CLS, JS hydration and bundle size, with load and interaction audits. Use when optimizing speed; not for purely SEO indexing. |
| [`web-security-review`](skills/web-security-review/SKILL.md) | Frontend security review: auth, browser integrations, untrusted data, dependencies and client-side secrets. Use for web client code; not for generic styling changes. |

</details>

<details>
<summary><b>Marca, identidade e produção visual</b> · 9 skills · <code>brand-visual</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`product-art-direction`](skills/product-art-direction/SKILL.md) | Product art direction: aesthetic concept, visual philosophy, channel adaptation and thermal print layout. Use when defining or auditing creative direction; not for full brand systems or CSS token architecture. |
| [`brand-identity-system`](skills/brand-identity-system/SKILL.md) | Brand and visual identity system beyond the logo: central idea, voice, typography, color, patterns, imagery, motion, sub-brands and recognition without the logo. Use when conceiving or evolving it; not for a single mark, one campaign or code tokens. |
| [`logo-design`](skills/logo-design/SKILL.md) | Logos e logotipos: wordmarks, lettering, símbolos, monogramas, ligaturas e emblemas, do conceito aos masters vetoriais. Use ao criar, criticar ou redesenhar um logo; não para a identidade visual completa. |
| [`logo-animation`](skills/logo-animation/SKILL.md) | Animação de logo e motion branding de marca aprovada: identidade cinética, logo reveals, morphing, lettering animado, vinhetas, loops e 3D. Use ao animar ou revisar; não para desenhar o logo. |
| [`graphic-design-production`](skills/graphic-design-production/SKILL.md) | Cartaz, flyer, banner, capa, mockup, infográfico e outras peças gráficas estáticas. Abra antes de desenhar: traz gerador de fotografia e ilustração, matéria gráfica e conferência do arquivo. Não para carrossel, Story ou post nem identidade de marca. |
| [`editorial-diagram-design`](skills/editorial-diagram-design/SKILL.md) | Technical and editorial diagrams in HTML+SVG: architecture, ERD, sequence, state, dataflow, timeline, Sankey, Wardley, PR architecture diffs and one-page explainers. Use when designing them; not for logos, dashboards, video or SVG cleanup. |
| [`vector-asset-production`](skills/vector-asset-production/SKILL.md) | SVG icons and vector assets: icon families, pictograms, highlight icons, spot illustrations and graphic marks, plus normalizing and optimizing SVGs from masters. Use when producing or accepting them; not for full logos or narrative animation. |
| [`commercial-image-production`](skills/commercial-image-production/SKILL.md) | Fotografia de produto, cena, ilustração e textura como imagem pronta, criadas ou editadas. Abra antes de dizer que não há foto: traz gerador de imagem e busca em acervo aberto. Não para diagramar a peça final nem vetor. |
| [`visual-delivery-qa`](skills/visual-delivery-qa/SKILL.md) | Revisa artes e PNGs exportados antes de postar (Stories, carrosséis, anúncios, mockups): fontes, cortes, contraste, legibilidade no celular, fatos e marca. Use ao liberar ou bloquear; não para web navegável nem vídeo. |

</details>

<details>
<summary><b>Motion, vídeo e 3D</b> · 6 skills · <code>motion-media</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`code-driven-motion-storytelling`](skills/code-driven-motion-storytelling/SKILL.md) | Filme de motion graphics e animação 2D em MP4, feito por código: personagem, tipografia cinética, explainer. Abra antes do primeiro quadro: traz um filme pronto para rodar, com som. Não para filme de produto real (3d-scene-and-motion-production), logo, interface web nem vídeo gravado. |
| [`3d-scene-and-motion-production`](skills/3d-scene-and-motion-production/SKILL.md) | Product films, 3D scenes, product renders and cinematic 3D animation in Blender. Open before modelling: it brings a scene that already renders, materials, light and cameras. Not for GLB checks or browser 3D. |
| [`sound-design-and-audio-production`](skills/sound-design-and-audio-production/SKILL.md) | Sound design, foley, ambience, music, narration, sonic logo and mix for a film or on their own. Open before making any sound: it brings real recordings and a listener that hears the result. Not for stream or loudness checks only. |
| [`video-editing-and-post-production`](skills/video-editing-and-post-production/SKILL.md) | Film editing: cutting footage, rhythm, cutdowns, vertical reframing, colour grading, compositing, subtitles. Open before running ffmpeg on existing shots. Not for authoring animation or final file checks. |
| [`video-delivery-qa`](skills/video-delivery-qa/SKILL.md) | Video delivery QA: use when accepting a finished video, caption file or media export against its contract (playback, streams, frames, captions, audio, alpha, channels). Not for authoring it. |
| [`3d-asset-preflight`](skills/3d-asset-preflight/SKILL.md) | 3D asset preflight for GLB/glTF models and scenes: transforms, materials, scale and export budgets. Use when handing a model from a 3D editor to a web viewer or pipeline; not for building the interactive 3D page. |

</details>

<details>
<summary><b>Conteúdo, campanhas e crescimento</b> · 7 skills · <code>social-growth</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`commercial-copywriting`](skills/commercial-copywriting/SKILL.md) | Copy publicitária: título, slogan, anúncio, campanha, página de venda, e-mail comercial, nome. Abra antes de escrever a primeira frase, mesmo em texto curto: traz o método que tira a frase do genérico. Não para roteiro de vídeo nem e-mail interno. |
| [`audiovisual-scriptwriting`](skills/audiovisual-scriptwriting/SKILL.md) | Roteiro de comercial, vídeo institucional, explicativo, Reels, locução e storyboard. Abra antes de escrever a primeira cena: traz formatos com tempo de fala e o teste da história. Não para animar, montar nem escrever anúncio estático. |
| [`social-campaign-planning`](skills/social-campaign-planning/SKILL.md) | Planejamento de posts e campanhas sociais: o que publicar, para quem, com que frequência, calendário, voz, distribuição e métricas. Use para várias peças ou canais; não para escrever cada peça. |
| [`social-content-production`](skills/social-content-production/SKILL.md) | Carrossel, Reels, Story, post, thumbnail e legenda para redes sociais. Abra antes de criar: traz gerador de imagem, formatos, zonas seguras e exportação das telas. Não para calendário, estratégia nem impresso. |
| [`launch-and-adoption-planning`](skills/launch-and-adoption-planning/SKILL.md) | Lançamento e adoção de produtos, ferramentas técnicas e open source: developer marketing, quickstarts, demos, comunidades e medição honesta de adoção. Use ao planejar; não para mudança organizacional interna (organizational-change-management). |
| [`growth-experiment-designer`](skills/growth-experiment-designer/SKILL.md) | A/B tests and experiments: design, randomization, sample planning, guardrails and statistical decision rules. Use when planning a test; not for a general usability review. |
| [`marketing-analytics-engineer`](skills/marketing-analytics-engineer/SKILL.md) | Web analytics and tracking: event taxonomies, attribution identifiers and funnel instrumentation. Use when implementing or auditing them; not for interpreting an A/B test alone. |

</details>

<details>
<summary><b>SEO e busca por IA</b> · 5 skills · <code>seo</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`seo-technical-auditor`](skills/seo-technical-auditor/SKILL.md) | Technical SEO audit: discovery, indexing, crawl signals, canonical tags and sitemaps. Use for search-engine discovery problems; not for tuning Web Vitals without indexing impact. |
| [`seo-structured-data-engineer`](skills/seo-structured-data-engineer/SKILL.md) | Structured data and Schema.org JSON-LD: Product or Offer metadata, breadcrumbs and rich-result markup. Use when writing or validating it; not for generic keyword research. |
| [`seo-ai-search-visibility`](skills/seo-ai-search-visibility/SKILL.md) | AI search visibility and GEO: answer-engine citations, AI Overviews and brand representation with dated examples. Use to audit them; not for claiming guaranteed AI ranking. |
| [`seo-programmatic-architecture`](skills/seo-programmatic-architecture/SKILL.md) | Programmatic SEO: scalable data-driven templates, directories, product/category and comparison pages. Use when designing them; not for manually authoring one blog post. |
| [`seo-content-strategy`](skills/seo-content-strategy/SKILL.md) | SEO content strategy: keyword and intent research, topic clusters, content briefs and editorial plans. Use for planning content; not for technical crawling bugs. |

</details>

<details>
<summary><b>Engenharia de software, backend e operação</b> · 6 skills · <code>engineering</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`engineering-tdd-implementer`](skills/engineering-tdd-implementer/SKILL.md) | Test-first implementation and bug fixes (TDD) through public entry points, including snapshots, authenticated UI and independent batches. Use when building or fixing code; not for reviewing someone else's diff. |
| [`engineering-independent-review`](skills/engineering-independent-review/SKILL.md) | Independent code review of a diff or pull request against its spec and coding standards. Use when deciding whether to merge a change; not for implementing it. |
| [`backend-service-engineering`](skills/backend-service-engineering/SKILL.md) | Backend, workers e fluxos de dados: concorrência, transações, filas, migrações, coexistência e desempenho de banco. Use ao implementar ou auditar; não para SLO/alertas de produção. |
| [`api-contract-design`](skills/api-contract-design/SKILL.md) | Contratos de API e integrações: esquemas, erros, paginação, idempotência e compatibilidade. Use ao definir ou revisar a interface; não para procurar falhas de segurança. |
| [`service-reliability-observability`](skills/service-reliability-observability/SKILL.md) | Confiabilidade e observabilidade de APIs, workers e serviços: SLIs, SLOs, orçamento de erro, métricas, alertas, traces e saúde de filas. Use ao melhorar; não para service desk, ITIL, CMDB ou CAB (it-service-management). |
| [`backup-recovery-assurance`](skills/backup-recovery-assurance/SKILL.md) | Backup e recuperação: RPO, RTO, testes de restauração e continuidade de serviço. Use ao planejar ou testar a restauração; não para conter um ataque em curso. |

</details>

<details>
<summary><b>Segurança de aplicações e entrega</b> · 7 skills · <code>appsec</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`secure-coding-baseline`](skills/secure-coding-baseline/SKILL.md) | Código seguro em mudanças: validação, autorização, fronteiras de saída, impressão e ASVS. Use ao escrever ou revisar código; não para auditoria ampla de release ou governança. |
| [`api-security-review`](skills/api-security-review/SKILL.md) | Segurança de APIs: autorização por recurso, separação de tenants, exposição de dados e limites, em código e configuração. Use ao revisar uma API existente; não para desenhar o contrato. |
| [`threat-modeling`](skills/threat-modeling/SKILL.md) | Modelagem de ameaças para novos sistemas e mudanças de arquitetura, fluxos de dados ou fronteiras de confiança. Use ao projetar ou alterar um sistema; não para achar falhas em código pronto. |
| [`security-audit`](skills/security-audit/SKILL.md) | Auditoria de segurança defensiva de código e configuração (aplicações, APIs, agentes, releases) com escopo, cobertura e achados verificáveis. Use ao planejar e executar a auditoria; não para avaliar os controles da empresa. |
| [`vulnerability-triage-remediation`](skills/vulnerability-triage-remediation/SKILL.md) | Triagem de vulnerabilidades: alertas existentes, exposição, dependências afetadas e correção ou mitigação. Use ao tratar alertas de scanners; não para procurar falhas novas. |
| [`devsecops-pipeline-hardening`](skills/devsecops-pipeline-hardening/SKILL.md) | Segurança de CI/CD: scanners, permissões, segredos, SBOM, dependências e proveniência de artefatos. Use ao endurecer um pipeline; não para triar os alertas que ele gera. |
| [`pentest-governance-remediation`](skills/pentest-governance-remediation/SKILL.md) | Avaliação de vulnerabilidades e pentest autorizado: escopo, regras de engajamento, validação não destrutiva, triagem de relatórios e reteste (WSTG/800-115). Use ao planejar ou tratar testes autorizados; não para exploração sem autorização. |

</details>

<details>
<summary><b>Segurança da informação e governança</b> · 8 skills · <code>infosec</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`cybersecurity-baseline`](skills/cybersecurity-baseline/SKILL.md) | Baseline de cibersegurança da organização: controles mínimos de inventário, identidade, backups, monitoramento e resposta. Use ao checar ou montar o básico; não para configurar um servidor. |
| [`information-security-risk-management`](skills/information-security-risk-management/SKILL.md) | Riscos de segurança da informação: registro, análise, tratamento, aceite e risco residual. Use ao gerir um risco; não para riscos de prazo de projeto nem alertas de scanner. |
| [`security-control-assurance`](skills/security-control-assurance/SKILL.md) | Efetividade de controles de segurança: testes, amostras, evidências de conformidade e planos de correção. Use ao comprovar que controles funcionam; não para escolher quais implantar. |
| [`security-incident-response`](skills/security-incident-response/SKILL.md) | Resposta a incidentes de segurança (NIST 800-61r3): triagem de severidade, coordenação operacional, contenção aprovada, erradicação e recuperação. Use ao conduzir crise cibernética; não para perícia técnica profunda nem queda sem ataque. |
| [`identity-access-governance`](skills/identity-access-governance/SKILL.md) | Governança de identidades e acessos: concessões, privilégios, revisão periódica, contas de serviço e desligamento. Use ao revisar ou estruturar acessos; não para programar login. |
| [`system-hardening`](skills/system-hardening/SKILL.md) | Hardening de sistemas operacionais, servidores, contêineres e serviços gerenciados. Use ao endurecer ou revisar uma configuração; não para pipeline de CI/CD nem código da aplicação. |
| [`third-party-security-assessment`](skills/third-party-security-assessment/SKILL.md) | Segurança de terceiros, SaaS e suboperadores: postura de cibersegurança, privacidade, controles e resiliência técnica. Use ao avaliar o risco de um parceiro; não para RFP, preços ou renovação. |
| [`data-protection-engineering`](skills/data-protection-engineering/SKILL.md) | Proteção de dados pessoais em produtos: minimização, retenção, exclusão e mascaramento em aplicações, integrações, pipelines e IA. Use ao implementar ou revisar; não para parecer jurídico. |

</details>

<details>
<summary><b>Investigação cibernética, DFIR, ameaças e forense de IA</b> · 6 skills · <code>cyber-investigation</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`dfir-investigation`](skills/dfir-investigation/SKILL.md) | Forense digital (DFIR) e reconstrução de timeline: aquisição por volatilidade, fusos, árvore de processos, AD/Entra, rede e hipóteses (ACH). Use ao apurar o que ocorreu e coletar provas; não para coordenar gestão de crise. |
| [`malware-artifact-analysis`](skills/malware-artifact-analysis/SKILL.md) | Análise forense de malware, binários, scripts, pacotes e cadeia de suprimentos: triagem estática, engenharia reversa defensiva, diff de versões e IOCs. Use ao examinar artefatos suspeitos; não para operar o sandbox nem auditar código próprio. |
| [`ai-agent-forensics`](skills/ai-agent-forensics/SKILL.md) | Forense de sistemas agênticos suspeitos e multiagentes: dissecação de orquestrador, tool calls, memória, fluxo de controle e matriz de capacidades observadas. Use ao desmontar bots autônomos de terceiros; não para construir defesas próprias. |
| [`sandbox-dynamic-analysis`](skills/sandbox-dynamic-analysis/SKILL.md) | Laboratório forense e execução dinâmica em sandbox: isolamento verificado, preflight fail-closed, rede simulada, comparação controlada de execuções e hashes. Use ao planejar ou rodar experimentos isolados; não para rodar amostras na máquina real. |
| [`osint-threat-intelligence`](skills/osint-threat-intelligence/SKILL.md) | OSINT passivo e Cyber Threat Intelligence (CTI): enriquecimento de IP, ASN, domínio, hash, certificado e repositório com escala Admiralty, Diamante e STIX. Use ao investigar indicadores externos; não para varredura ativa nem pesquisa de mercado. |
| [`threat-hunting-detection-engineering`](skills/threat-hunting-detection-engineering/SKILL.md) | Threat hunting, EDR/XDR (Falcon), SIEM, regras Sigma/YARA-X e Purple Team benigno: consultas defensivas, cobertura ATT&CK/D3FEND e reteste de telemetria. Use ao caçar ameaças ou validar detecções; não para evasão nem auditoria de conformidade. |

</details>

<details>
<summary><b>IA, agentes e skills</b> · 5 skills · <code>ai</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`ai-solution-design`](skills/ai-solution-design/SKILL.md) | Arquitetura de soluções com LLMs, RAG, embeddings e agentes: prompts, ferramentas e custo do erro. Use ao arquitetar a aplicação; não para automação determinística low-code/RPA nem suítes de benchmark. |
| [`ai-evaluation`](skills/ai-evaluation/SKILL.md) | Avaliação de IA, RAG e agentes (evals): compara qualidade, custo, latência, segurança e regressões. Use ao projetar ou rodar testes de modelos e prompts; não para teste A/B com usuários. |
| [`ai-governance`](skills/ai-governance/SKILL.md) | Governança de IA: inventário, aprovação, supervisão, gestão de riscos e revisão contínua de casos de uso. Use ao estruturar o controle organizacional; não para arquitetar a solução técnica. |
| [`ai-agent-hardening`](skills/ai-agent-hardening/SKILL.md) | Hardening de assistentes LLM, servidores MCP, conectores e RAG: proteção contra prompt injection, privilégio mínimo e portões OWASP. Use ao reforçar segurança de produtos próprios; não para investigar artefatos desconhecidos nem medir respostas. |
| [`agent-skill-quality-engineer`](skills/agent-skill-quality-engineer/SKILL.md) | Agent Skills and SKILL.md quality: design, validate and tune activation, descriptions and evals. Use when writing or fixing a skill; not for general code review or web UI testing. |

</details>

<details>
<summary><b>Negócio, estratégia e projetos</b> · 7 skills · <code>business</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`business-opportunity-discovery`](skills/business-opportunity-discovery/SKILL.md) | Descoberta de oportunidades: dores de clientes ou áreas, hipóteses, JTBD, entrevistas e testes baratos. Use ao validar se uma ideia merece piloto; não para calcular ROI nem desenhar fluxos AS-IS. |
| [`market-competitive-research`](skills/market-competitive-research/SKILL.md) | Pesquisa de mercado e concorrência: concorrentes, substitutos, preços públicos, TAM/SAM/SOM, Porter e PESTEL com fontes datadas. Use ao pesquisar; não para cotações comerciais nem modelar margem interna. |
| [`business-model-design`](skills/business-model-design/SKILL.md) | Modelo de negócio: proposta de valor, precificação, canais, operação, margem de contribuição e unit economics. Use ao desenhar ou revisar o modelo; não para pesquisa competitiva nem aprovações isoladas. |
| [`business-case-investment`](skills/business-case-investment/SKILL.md) | Business case e investimento: ROI, VPL, payback, CAPEX/OPEX e sensibilidade financeira. Use ao preparar ou revisar a aprovação de um investimento; não para gestão de contratos nem execução de projetos. |
| [`project-initiation`](skills/project-initiation/SKILL.md) | Abertura de projeto (project charter): escopo, exclusões, patrocinador, RACI/DACI e critérios de sucesso. Use ao redigir o termo; não para cronogramas detalhados nem modelagem de ROI. |
| [`project-delivery-planning`](skills/project-delivery-planning/SKILL.md) | Planejamento de entregas e cronogramas: caminho crítico, capacidade da equipe, frentes paralelas e riscos de execução. Use ao planejar e acompanhar; não para abertura inicial nem fila de chamados. |
| [`business-process-design`](skills/business-process-design/SKILL.md) | Processos AS-IS/TO-BE: mapeia e redesenha fluxos operacionais, SIPOC, gargalos, retrabalho, controles, exceções e SOPs. Use ao redesenhar um processo; não para implementar RPA/low-code nem gerir adoção cultural. |

</details>

<details>
<summary><b>Gestão estratégica, ITSM e automação corporativa</b> · 5 skills · <code>it-management</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`strategic-it-management`](skills/strategic-it-management/SKILL.md) | Estratégia e governança de TI (COBIT/ITIL): portfólio Run/Grow/Transform, roadmaps, FinOps, modernização de legado e dívida técnica. Use ao planejar a TI; não para cronogramas de entregas nem chamados diários. |
| [`it-service-management`](skills/it-service-management/SKILL.md) | ITSM e service desk: triagem P1-P4, problemas/RCA, KEDB, mudanças CAB, catálogo de serviços, SLA/OLA, CMDB e ITAM. Use ao estruturar operações de TI; não para telemetria de APIs nem contenção forense cibernética. |
| [`vendor-contract-management`](skills/vendor-contract-management/SKILL.md) | Fornecedores, propostas e contratos de TI: RFI/RFP/RFQ, TCO/lock-in, SLAs, licenças, renovações e saída. Use ao conduzir a seleção; não para parecer jurídico formal nem avaliação técnica de segurança. |
| [`enterprise-automation-design`](skills/enterprise-automation-design/SKILL.md) | Automação corporativa: Power Automate, Power Apps, Dataverse, SharePoint, n8n, RPA, webhooks, scripts e OCR/IDP com exceções, HITL e governança. Use ao priorizar e arquitetar; não para só mapear fluxos humanos nem arquitetura de LLMs. |
| [`organizational-change-management`](skills/organizational-change-management/SKILL.md) | Gestão de mudança organizacional interna (ERP, reestruturação, cultura): ADKAR, Kotter, patrocínio, resistência, capacitação e sustentação 30-60-90d. Use ao conduzir; não para lançamento externo de produtos nem janela técnica CAB. |

</details>

<details>
<summary><b>Liderança, comunicação executiva e decisão</b> · 3 skills · <code>leadership-comms</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`team-leadership-management`](skills/team-leadership-management/SKILL.md) | Liderança de equipes e pessoas: delegação, feedback, 1:1s, coaching, PDI, matriz de habilidades, conflitos e sucessão. Use ao liderar; não para comunicados à diretoria nem diagnóstico clínico. |
| [`executive-communication`](skills/executive-communication/SKILL.md) | Comunicação executiva e mensagens delicadas (diretoria, clientes, equipes): BLUF, SCQA, más notícias, discordância e Q&A, em português natural sem clichês de IA. Use ao redigir; não para layout de slides nem formatação Word/PDF. |
| [`negotiation-decision-support`](skills/negotiation-decision-support/SKILL.md) | Negociação e decisão sob incerteza: interesses, BATNA, ZOPA, concessões, impasses, multicritério, vieses, red team e decision log. Use ao preparar; não para redação de e-mails nem TCO de compras. |

</details>

<details>
<summary><b>Inteligência de negócio, documentos e produtividade</b> · 5 skills · <code>office-analytics</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`business-intelligence-analysis`](skills/business-intelligence-analysis/SKILL.md) | BI e KPIs: OKRs/BSC, estatística aplicada, variação/mix-shift, reconciliação e modelagem dimensional/semântica (Power BI, DAX, SQL, Python). Use ao estruturar indicadores; não para UI web de dashboards nem fórmulas de planilhas. |
| [`corporate-document-production`](skills/corporate-document-production/SKILL.md) | Documentos corporativos Word/PDF: relatórios, pareceres, políticas, manuais, atas e propostas, com formatação e verificação visual. Use ao produzir ou editar .docx/PDF; não para planilhas, slides nem e-mails curtos. |
| [`spreadsheet-analysis-engineering`](skills/spreadsheet-analysis-engineering/SKILL.md) | Planilhas Excel e Google Sheets (.xlsx, .xlsm, CSV): orçamentos, conciliações, tabelas dinâmicas, Power Query e fórmulas com recálculo. Use ao criar, estruturar ou auditar; não para DAX em Power BI nem relatórios narrativos. |
| [`executive-presentation-design`](skills/executive-presentation-design/SKILL.md) | Apresentações, slides e decks .pptx (executivo, comercial, pitch, aula, lançamento). Abra antes de começar qualquer deck: traz a ferramenta que mostra os slides sem PowerPoint, gera fotografia e dá pontos de partida. Não para relatório Word/PDF nem peça social. |
| [`professional-productivity-management`](skills/professional-productivity-management/SKILL.md) | Rotina semanal e reuniões: preparação e síntese de atas, compromissos, prioridades, triagem de pendências, arquivos e consolidação de notas. Use ao organizar o trabalho; não para cronogramas formais nem captura automática de e-mail. |

</details>

<details>
<summary><b>Aprendizagem, provas, carreira e pesquisa científica</b> · 5 skills · <code>learning-research</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`adaptive-learning-tutor`](skills/adaptive-learning-tutor/SKILL.md) | Tutoria individual adaptativa: explicação progressiva, exemplos resolvidos, recuperação ativa, prática espaçada, lacunas conceituais e autonomia. Use ao ensinar uma pessoa; não para cursos institucionais nem metas de banca. |
| [`exam-preparation`](skills/exam-preparation/SKILL.md) | Preparação para concursos, certificações e exames: edital, retificações, syllabus, cronograma, questões, simulados cronometrados e caderno de erros. Use ao preparar um candidato; não para mentoria conceitual aberta nem literatura científica. |
| [`instructional-design`](skills/instructional-design/SKILL.md) | Design instrucional de cursos, trilhas, aulas e treinamentos corporativos: Backward Design, ADDIE, Bloom, avaliação, andragogia e acessibilidade. Use ao estruturar; não para tutoria individual nem produção de DOCX/PPTX. |
| [`career-development-and-interviews`](skills/career-development-and-interviews/SKILL.md) | Carreira, vagas e entrevistas: requisitos de vaga, lacunas de competência, portfólio verificável, curadoria de cursos e simulação de entrevistas. Use ao preparar candidatura ou evolução profissional; não para editais/provas nem liderar equipe. |
| [`academic-evidence-research`](skills/academic-evidence-research/SKILL.md) | Pesquisa científica e literatura: pergunta de pesquisa, busca bibliográfica reproduzível, revisões sistemáticas, metodologia, vieses, causalidade e DOIs. Não para pesquisa de mercado nem tutoria de provas. |

</details>

<!-- catalog:end -->

## Documentação especializada

- **Uso e operação:** [Guia de uso geral](docs/usage-guide.md) · [Agentes especializados e limites por plataforma](agents/README.md) · [Perfis MCP](docs/mcp-profiles.md)
- **Investigação cibernética e DFIR:** [Guia prático dos agentes investigativos](docs/cyber-investigation-playbook.md) · [Arquitetura do ecossistema cibernético](docs/cyber-investigation-ecosystem.md) · [Blueprint de laboratório em VM / Hyper-V](skills/sandbox-dynamic-analysis/references/vm-sandbox-blueprint.md)
- **Qualidade, ciclo de vida e evidências:** [Ciclo de vida das skills](docs/skill-lifecycle.md) · [Portões de qualidade](docs/quality-gates.md) · [Índice de evidências (`docs/evidence/`)](docs/evidence/README.md) · [Governança de upstreams](docs/upstream-governance.md)
- **Domínios corporativo e educacional:** [Evolução de inteligência corporativa](docs/corporate-intelligence-evolution.md) · [Ciência da aprendizagem e pesquisa científica](docs/learning-science-and-research-evolution.md) · [Evolução Learning OS v2](docs/learning-os-evolution-v2.md) · [Fluxo de estudos e provas](docs/study-and-exam-workflow.md)

## Exemplos e laboratórios

- [V5 / V5.1: evolução de logo e frontend cultural com motion](docs/examples/creative-craft-v5/README.md): cortes ópticos da SERRANA por tamanho, partitura da Bienal e trilha medida.
- [Excelência criativa V4](docs/examples/creative-excellence-v4/README.md) e [inteligência estética V3](docs/examples/aesthetic-intelligence-v3/README.md).
- [Laboratório frontend V2](docs/examples/frontend-intelligence-v2/README.md): comparativos antes e depois.
- [Laboratório de campanhas sociais](docs/examples/social-campaign-lab/README.md) e [produção visual reproduzível](docs/examples/visual-production/README.md).
- [Mecanismos criativos](docs/examples/creative-limits/README.md) e [direção criativa V2](docs/examples/creative-direction-v2/README.md).

## Contribuir

Leia [`AGENTS.md`](AGENTS.md), que vale para pessoas e agentes, e o [guia de contribuição](CONTRIBUTING.md). Uma skill nova nasce com:
- um grupo em `library.json`;
- uma descrição que passa no `lint-activation`;
- referências progressivas;
- casos de ativação;
- uma tarefa de execução com checagem oculta, quando promete mudar resultados.

O CI valida a estrutura, as referências compartilhadas, o catálogo e a contagem deste README.

As fontes externas monitoradas ficam em [`upstreams.json`](upstreams.json). O [radar semanal](.github/workflows/monitor-upstreams.yml) lê metadados públicos e abre uma issue para revisão humana. Ele nunca instala, copia nem executa skills de terceiros ([governança](docs/upstream-governance.md)). Veja também a [política de segurança](SECURITY.md).

## Procedência e escopo

- [`logo-design`](skills/logo-design/SKILL.md) foi adaptada de [kaankiziltug/logo-design-skill](https://github.com/kaankiziltug/logo-design-skill), sob licença MIT.
- [`logo-animation`](skills/logo-animation/SKILL.md) se baseia nas skills oficiais de GSAP e Remotion.
- Os fluxos de backend e segurança se baseiam em [wshobson/agents](https://github.com/wshobson/agents), no [OWASP Secure Agent Playbook](https://github.com/OWASP/secure-agent-playbook), na [Trail of Bits](https://github.com/trailofbits/skills) e nas normas citadas em cada skill.

A biblioteca é instrucional. Ela não inclui templates pagos, tokens de fornecedores, código de sites de referência nem credenciais. Ferramentas de terceiros continuam sujeitas a licença, disponibilidade, custo e revisão de segurança.
