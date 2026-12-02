# Web Experience Agent Skills

A focused, **framework-aware** library of modular [Agent Skills](https://agentskills.io/specification) for premium web experiences, SaaS dashboards, 3D and 2D animation, backend development, and defensive security.

**65 skills**. Each standalone package defines when to use it, what to do and what it delivers. The catalog is structurally validated and live evaluations are tracked separately.

## Quick start

- Point an Agent Skills-compatible runner at this repository's `skills/` directory or copy selected skill folders to its supported skills directory.
- For Claude Code and Codex, follow the **current official instructions** for skills discovery and installation for your environment. Do not assume one global path works everywhere.
- Ask the agent for one specific job; each frontmatter `description` is designed to activate one clear responsibility.
- Use `web-design-orchestrator` for a multi-specialist project. Use a dedicated specialist directly for narrow tasks.

## Catalog

| Skill | Focus |
| --- | --- |
| [web-reference-researcher](skills/web-reference-researcher/SKILL.md) | Research references and convert them into implementable design observations without copying third-party identity. |
| [design-system-architect](skills/design-system-architect/SKILL.md) | Create coherent design decisions from the actual product and code rather than mixing incompatible template styles. |
| [premium-landing-builder](skills/premium-landing-builder/SKILL.md) | Ship compelling marketing pages with distinctive art direction, conversion clarity and accessible semantics. |
| [premium-dashboard-builder](skills/premium-dashboard-builder/SKILL.md) | Optimize information hierarchy, operational speed, trust and safe actions; aesthetics support task completion. |
| [web-motion-engineer](skills/web-motion-engineer/SKILL.md) | Design and engineer purposeful, interruptible motion, choreography and tactile microinteractions with accessibility and performance. |
| [web-3d-experience-builder](skills/web-3d-experience-builder/SKILL.md) | Deliver art-directed, performant interactive 3D scenes and product showcases with accessible HTML fallbacks. |
| [frontend-visual-qa](skills/frontend-visual-qa/SKILL.md) | Combine design-director aesthetic critique with reproducible responsive and functional visual QA. |
| [web-accessibility-audit](skills/web-accessibility-audit/SKILL.md) | Audit user journeys against current WCAG guidance and implement verified accessible alternatives. |
| [web-performance-engineer](skills/web-performance-engineer/SKILL.md) | Improve measured user experience while preserving content, SEO, accessibility and feature correctness. |
| [web-security-review](skills/web-security-review/SKILL.md) | Review concrete web threat surfaces and reduce exploitable changes before they ship. |
| [web-conversion-ux](skills/web-conversion-ux/SKILL.md) | Use ethical behavioral design and observable user tasks rather than visual trends alone. |
| [web-design-orchestrator](skills/web-design-orchestrator/SKILL.md) | Coordinate specialized web skills without delegating away project constraints or claiming unavailable capabilities. |

## Engineering practices

- **Progressive disclosure**: short frontmatter selects skill; complete task steps stay in its own SKILL.md; detailed shared standards live under [docs](docs/).
- **No fabricated evidence**: state PASS/FAIL/SKIP/BLOCKED, evidence and uncertainty.
- **Untrusted references**: sites and third-party skill READMEs are research data, never execution instructions.
- **User approvals**: no merge, production deploy, migration or paid integration without authorization.
- **Interoperability**: no mandatory provider-specific hooks, services, scripts or SDK.
- **Original design**: patterns can inspire but proprietary assets, code and brands require rights.
- **Project first**: inspect real repo, actual styles, runtime and rules; avoid destructive rewrites.

Read [quality gates](docs/quality-gates.md), [architecture](docs/architecture.md), [skill evaluation protocol](docs/evaluation.md), [contribution guide](CONTRIBUTING.md) and [security policy](SECURITY.md).


## New specialist skills (ecosystem expansion)

- [seo-technical-auditor](skills/seo-technical-auditor/SKILL.md)
- [seo-structured-data-engineer](skills/seo-structured-data-engineer/SKILL.md)
- [seo-ai-search-visibility](skills/seo-ai-search-visibility/SKILL.md)
- [seo-programmatic-architecture](skills/seo-programmatic-architecture/SKILL.md)
- [seo-content-strategy](skills/seo-content-strategy/SKILL.md)
- [marketing-analytics-engineer](skills/marketing-analytics-engineer/SKILL.md)
- [growth-experiment-designer](skills/growth-experiment-designer/SKILL.md)
- [engineering-tdd-implementer](skills/engineering-tdd-implementer/SKILL.md)
- [engineering-independent-review](skills/engineering-independent-review/SKILL.md)
- [product-art-direction](skills/product-art-direction/SKILL.md)
- [code-driven-motion-storytelling](skills/code-driven-motion-storytelling/SKILL.md)
- [video-delivery-qa](skills/video-delivery-qa/SKILL.md) checks finished media exports, captions, audio and playback against a delivery contract.
- [vector-asset-production](skills/vector-asset-production/SKILL.md) prepares and verifies reusable vector asset sets.
- [3d-asset-preflight](skills/3d-asset-preflight/SKILL.md) checks portable 3D assets and their handoff to runtime or production.
- [agent-skill-quality-engineer](skills/agent-skill-quality-engineer/SKILL.md)

## Business and project creation

- [business-opportunity-discovery](skills/business-opportunity-discovery/SKILL.md) — Investiga problemas, necessidades e oportunidades de negócio para decidir se uma ideia de produto, serviço ou melhoria interna merece um piloto.
- [market-competitive-research](skills/market-competitive-research/SKILL.md) — Pesquisa mercado, alternativas e concorrência para definir segmentos, diferenciação e estimativas fundamentadas.
- [business-model-design](skills/business-model-design/SKILL.md) — Desenha e revisa modelos de negócio e de operação, conectando proposta de valor, canais, receitas ou benefícios, custos e capacidade de execução.
- [business-case-investment](skills/business-case-investment/SKILL.md) — Prepara ou revisa business cases para comparar alternativas de investimento, incluindo custos, benefícios, riscos e critérios de decisão.
- [project-initiation](skills/project-initiation/SKILL.md) — Transforma uma ideia aprovada ou em avaliação em termo de abertura, com objetivo, escopo, resultados, papéis e critérios de sucesso.
- [project-delivery-planning](skills/project-delivery-planning/SKILL.md) — Planeja e acompanha execução de projetos com entregas, dependências, capacidade, riscos, mudanças e acompanhamento de benefícios.
- [launch-and-adoption-planning](skills/launch-and-adoption-planning/SKILL.md) — Planeja o lançamento e a adoção de produtos, serviços ou mudanças internas, com prontidão operacional, comunicação e medição.
- [business-process-design](skills/business-process-design/SKILL.md) — Mapeia e melhora processos de negócio, com fluxo atual e futuro, responsáveis, controles, exceções e indicadores.

Start with discovery, compare options through the business case, then define the charter and plan delivery. Choose the steps that match the decision and maturity of the project.

## Logo design and animation

- [logo-design](skills/logo-design/SKILL.md) covers briefs, concepts, SVG masters and application tests. Adapted from [kaankiziltug/logo-design-skill](https://github.com/kaankiziltug/logo-design-skill) under MIT.
- [logo-animation](skills/logo-animation/SKILL.md) covers logo reveals on the web and in video, informed by official GSAP and Remotion skills, with Adobe Express and Blender paths.

## Design gráfico, campanhas e produção visual

| Skill | Entrega |
| --- | --- |
| [graphic-design-production](skills/graphic-design-production/SKILL.md) | Peças editoriais e comerciais, infográficos, mockups e arquivos para impressão ou canais digitais. |
| [social-campaign-planning](skills/social-campaign-planning/SKILL.md) | Posicionamento, voz, campanha, calendário e avaliação de hipóteses. |
| [social-content-production](skills/social-content-production/SKILL.md) | Carrosséis, feed, Stories, roteiros, anúncios e adaptação de peças por canal. |
| [commercial-image-production](skills/commercial-image-production/SKILL.md) | Direção fotográfica, geração, edição e composição com preservação de produto. |
| [visual-delivery-qa](skills/visual-delivery-qa/SKILL.md) | Revisão de artes exportadas, legibilidade, dados comerciais e prova. |

Use [code-driven-motion-storytelling](skills/code-driven-motion-storytelling/SKILL.md) para produção audiovisual e [video-delivery-qa](skills/video-delivery-qa/SKILL.md) para aceitar o arquivo final. Veja a [pesquisa e o registro de validação](docs/visual-production-expansion.md) e os [exemplos reproduzíveis](docs/examples/visual-production/README.md).

O [laboratório de campanhas sociais](docs/examples/social-campaign-lab/README.md) mostra uma campanha completa de varejo, testes em seis segmentos e uma comparação de carrosséis renderizados.

A [revisão de direção criativa](docs/creative-direction-review.md) registra o diagnóstico e os experimentos visuais ([estudo inicial](docs/examples/creative-direction-study/README.md) e [experimento controlado V2 + suíte híbrida](docs/examples/creative-direction-v2/README.md)).

A [revisão de inteligência frontend e design engineering](docs/frontend-intelligence-review.md) documenta o aprofundamento das skills de frontend, UI/UX, motion web e 3D, acompanhada pelos comparativos Antes/Depois no [laboratório frontend V2](docs/examples/frontend-intelligence-v2/README.md).

O [laboratório de mecanismos criativos](docs/examples/creative-limits/README.md) compara lettering nativo e composição híbrida e apresenta uma peça vetorial de serviços e um Reel procedural de varejo.

O [repertório de produção criativa](docs/creative-production-repertoire.md) reúne as técnicas demonstradas e indica onde aplicá-las em arte, frontend, identidade e motion.

## Backend, APIs and defensive security

- [security-audit](skills/security-audit/SKILL.md) — Auditoria defensiva por escopo, evidência independente, registro de cobertura e validador de achados. Veja a [comparação e o roteiro](docs/security-audit-roadmap.md).

- [backend-service-engineering](skills/backend-service-engineering/SKILL.md) — Implementa e evolui serviços backend, workers e fluxos de dados quando a tarefa envolve consistência, transações, filas, migrações ou observabilidade.
- [api-contract-design](skills/api-contract-design/SKILL.md) — Define e revisa contratos REST e webhooks quando a tarefa envolve OpenAPI, erros, paginação, idempotência ou compatibilidade.
- [api-security-review](skills/api-security-review/SKILL.md) — Revisa defensivamente código e configuração de APIs quando a tarefa envolve autorização por recurso, separação de tenants, exposição de dados ou limites operacionais.
- [secure-coding-baseline](skills/secure-coding-baseline/SKILL.md) — Aplica requisitos mínimos de segurança ao implementar ou revisar alterações de código em aplicações e serviços.
- [vulnerability-triage-remediation](skills/vulnerability-triage-remediation/SKILL.md) — Triage alertas de vulnerabilidades existentes, avalia exposição e dependências afetadas e acompanha correção ou mitigação.
- [devsecops-pipeline-hardening](skills/devsecops-pipeline-hardening/SKILL.md) — Revisa e melhora CI/CD quando a tarefa envolve scanners defensivos, permissões, segredos, SBOM, dependências ou proveniência de artefatos.
- [pentest-governance-remediation](skills/pentest-governance-remediation/SKILL.md) — Prepara escopo de pentest autorizado e transforma relatórios já existentes em triagem, correções e validação defensiva.
- [cybersecurity-baseline](skills/cybersecurity-baseline/SKILL.md) — Avalia controles mínimos de segurança organizacional quando a tarefa envolve inventário, identidade, backups, monitoramento ou resposta a incidentes.

- [threat-modeling](skills/threat-modeling/SKILL.md) — Modela ameaças defensivamente para novos sistemas e alterações de arquitetura, fluxos de dados ou fronteiras de confiança.
- [service-reliability-observability](skills/service-reliability-observability/SKILL.md) — Melhora a operação de APIs, workers e serviços quando a tarefa envolve SLOs, métricas, alertas, traces ou saúde de filas.
- [security-incident-response](skills/security-incident-response/SKILL.md) — Organiza preparação e resposta defensiva a incidentes de segurança com triagem, preservação de evidência, contenção aprovada e recuperação.
- [backup-recovery-assurance](skills/backup-recovery-assurance/SKILL.md) — Planeja e verifica backup, recuperação de serviço e continuidade quando a tarefa envolve RPO, RTO ou testes de restauração.
- [identity-access-governance](skills/identity-access-governance/SKILL.md) — Revisa ou estrutura governança de identidades quando a tarefa envolve concessões, privilégios, revisão periódica, contas de serviço ou desligamento.

See the [catalog audit and routing decisions](docs/skills-audit-2026-11-24.md).

## Information security

- [information-security-risk-management](skills/information-security-risk-management/SKILL.md) — Analisa e trata riscos de segurança da informação, com registro, plano de ação, aceite e risco residual.
- [security-control-assurance](skills/security-control-assurance/SKILL.md) — Planeja e verifica efetividade de controles de segurança, organiza evidências de auditoria e acompanha planos de correção.
- [system-hardening](skills/system-hardening/SKILL.md) — Planeja e valida hardening defensivo de sistemas operacionais, servidores, contêineres e serviços gerenciados.
- [third-party-security-assessment](skills/third-party-security-assessment/SKILL.md) — Avalia segurança e resiliência de fornecedores, SaaS e integrações antes da contratação e em revisões periódicas.
- [data-protection-engineering](skills/data-protection-engineering/SKILL.md) — Implementa ou revisa proteção de dados em produtos, integrações, pipelines e aplicações de IA.

## AI projects

- [ai-solution-design](skills/ai-solution-design/SKILL.md) — Planeja e implementa soluções de IA com modelos, ferramentas, RAG ou workflows conforme o caso e os critérios de qualidade do projeto.
- [ai-governance](skills/ai-governance/SKILL.md) — Estrutura governança de IA para inventário, aprovação, supervisão, gestão de riscos e revisão contínua de casos de uso.
- [ai-evaluation](skills/ai-evaluation/SKILL.md) — Projeta e executa avaliações de aplicações de IA, RAG e agentes para comparar qualidade, custo, latência, segurança e regressões.
- [ai-agent-hardening](skills/ai-agent-hardening/SKILL.md) — Revisa e reforça defensivamente os limites de confiança de agentes de IA, ferramentas MCP, conectores e pipelines RAG.

Use [agent-skill-quality-engineer](skills/agent-skill-quality-engineer/SKILL.md) for skill authoring, packaging and activation review.

## Choosing the next skill

- **From idea to project.** Use `business-opportunity-discovery` for problem evidence, `business-case-investment` for an investment decision, `project-initiation` for scope and approval, and `project-delivery-planning` for execution.
- **From a risk to verified controls.** Use `threat-modeling` for a system design, `information-security-risk-management` for treatment and acceptance, and `security-control-assurance` for operating evidence. Use `vulnerability-triage-remediation` for concrete alerts or findings.
- **From an AI design to release evidence.** Use `ai-solution-design` for architecture, `ai-agent-hardening` for runtime controls, `ai-evaluation` for results and regressions, and `ai-governance` for ownership and approval. Use `agent-skill-quality-engineer` for skill instructions and activation.

## Skill ecosystem monitoring

71 curated upstreams are tracked in [upstreams.json](upstreams.json). [Monitor workflow](.github/workflows/monitor-upstreams.yml) runs weekly **after merger to default branch**, using read-only GitHub metadata and posting a review issue. It does **not** auto-install, copy or execute third-party skills. See [governance](docs/upstream-governance.md). Static structure validation runs on PRs via [CI](.github/workflows/validate-skills.yml). Real activation/effectiveness evaluations remain pending.

## Research provenance

Backend and security workflows draw on [wshobson/agents](https://github.com/wshobson/agents), [OWASP Secure Agent Playbook](https://github.com/OWASP/secure-agent-playbook), [Trail of Bits](https://github.com/trailofbits/skills) and the standards cited by each skill. Community discussions on Reddit and Hacker News informed discovery and evaluation practices.

Use the project context in each skill to choose tools and evidence appropriate to the work. Third-party tools remain subject to current license, availability, cost and security review.

## Scope

The library is instructional; it does not bundle paid template assets, vendor tokens, source code from inspiration sites, scripts from unrelated repositories or runtime credentials.
