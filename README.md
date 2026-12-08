# Skills

Biblioteca de **<!-- count -->67<!-- /count --> [Agent Skills](https://agentskills.io/specification)** para produto web, marca e produção visual, motion, engenharia de software, segurança, IA e negócio. A instalação, a descoberta e o uso podem ser verificados em Claude Code, Codex, Gemini CLI e Antigravity.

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
python scripts/skills.py install           # vincula em todos os agentes
python scripts/skills.py doctor --probe    # mostra o que cada agente realmente lista
```

As pastas dos agentes recebem **links para este checkout, nunca cópias**. Um `git pull` atualiza todos os agentes de uma vez, e o `doctor` mostra o commit em uso. O instalador não altera pastas reais, links de terceiros nem entradas de manifesto que não criou. Quando existe um conflito, ele avisa e deixa o item intacto.

| Agente | Onde a biblioteca aparece | Só este agente |
| --- | --- | --- |
| Claude Code | `~/.claude/skills`, um link por skill | `install --agent claude` |
| Codex | `~/.agents/skills`, um link por skill | `install --agent codex` |
| Gemini CLI¹ | `~/.agents/skills`, os mesmos links do Codex | `install --agent gemini` |
| Antigravity (app, `agy`, IDE) | `~/.gemini/config/skills.json`, uma entrada de manifesto | `install --agent antigravity` |

¹ Desde 2026-06-18 o Gemini CLI atende só chave paga da Gemini API, credenciais Vertex/Enterprise e Code Assist Standard/Enterprise; assinantes AI Pro/Ultra e o Code Assist individual gratuito passaram ao Antigravity CLI. O Cursor virou Grok Build em 2026-11-30; esta biblioteca ainda não tem adaptador para ele, e `AGENTS.md` mais `.agents/skills` são as entradas portáveis.

No Windows os links são *junctions* e dispensam privilégio de administrador; nos demais sistemas são symlinks.

```sh
python scripts/skills.py install --profile web             # instala só um perfil (veja o catálogo)
python scripts/skills.py install --skill logo-design       # ou skills específicas
python scripts/skills.py uninstall                         # remove apenas o que o instalador criou
python scripts/skills.py route "auditar WCAG do checkout"  # pré-seleção lexical, sem modelo
```

O `doctor` separa quatro estados que costumam se confundir: **no repositório**, **instalada**, **descoberta** (o agente lista a skill) e **ativada** (uma execução real a carregou). Ele também aponta skills ausentes, duplicadas, desatualizadas ou com conteúdo divergente, links quebrados, problemas de permissão e de formato. O tamanho da listagem que cada sessão paga também aparece.

**Agentes especializados** (revisor, auditor de segurança, verificação, crítica visual e outros) são instalados à parte, com `python scripts/agents.py install`. Eles só rodam quando você pede pelo nome. A maturidade de cada um está em [agents/README.md](agents/README.md), e o [guia de uso](docs/usage-guide.md) mostra como pedir cada um no Claude Code, no Codex e no Antigravity.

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
- **Carregamento progressivo.** Toda sessão paga só a listagem: cerca de 13.700 caracteres (~3.400 tokens) para as 67 skills, ou de 550 a 1.200 tokens com um perfil. O corpo da skill (mediana de ~2.100 caracteres) entra quando ela é ativada. As referências, que somam cerca de 700 KB, entram no passo que precisa delas.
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
- **Instalação e descoberta mudaram de fato.** Antes, 11 skills não estavam vinculadas em nenhum agente e o Antigravity não via nenhuma das 67. Hoje os três agentes medidos listam as 67, e o `doctor` mostra a diferença entre instalada e descoberta.
- **Seleção.** As descrições reconhecem as tarefas: 15 a 18 acertos em 18, sem ativações indevidas fora de uma skill de QA chamada como companheira. As falhas restantes vêm, na maioria, de agentes que inspecionam a pasta vazia e param antes de escolher. A descrição ajustada para canvas em HiDPI passou a ser escolhida pelo Antigravity. No Claude Code, dois casos sem mudança de descrição trocaram de resultado em sentidos opostos, o que dá a medida do ruído.
- **Execução.** As duas tarefas ficaram no teto com e sem a biblioteca. Elas não demonstram ganho de resultado, e este README não afirma que existe. O Claude Code não carregou nenhuma skill da biblioteca nas tarefas de execução. O Antigravity carregou as skills certas e gastou mais tokens. Tarefas mais difíceis, em que o conhecimento da skill decida o resultado, são o próximo passo de avaliação.

## Catálogo por competência

<!-- catalog:start -->

| Perfil | Grupos | Skills | Para |
| --- | --- | ---: | --- |
| `all` | web-build, web-quality, brand-visual, motion-media, social-growth, seo, engineering, appsec, infosec, ai, business | 67 | Biblioteca inteira. |
| `web` | web-build, web-quality, seo | 17 | Produto web do conceito à verificação. |
| `creative` | brand-visual, motion-media, social-growth | 17 | Marca, peças, motion e campanhas. |
| `engineering` | engineering, appsec, ai | 18 | Backend, APIs, SaaS e segurança de aplicação. |
| `security` | appsec, infosec | 15 | Segurança de aplicações e da organização. |
| `business` | business, social-growth | 12 | Descoberta, investimento e entrega de projetos. |

<details>
<summary><b>Web: direção, construção e motion</b> · 8 skills · <code>web-build</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`web-design-orchestrator`](skills/web-design-orchestrator/SKILL.md) | Use for a multi-step web build requiring coordinated brand/art direction, research, design system, implementation, bespoke assets, motion/3D and independent QA; not for narrow one-component fixes. |
| [`web-reference-researcher`](skills/web-reference-researcher/SKILL.md) | Use when researching, observing and distilling real website, app and UI references to inform composition, typography, interaction and visual direction; not for implementing a page or copying third-party identity. |
| [`design-system-architect`](skills/design-system-architect/SKILL.md) | Use when designing, implementing or auditing reusable design tokens, typography scales, spacing, optical interface craft, iconography, component variants and system conventions that express a product's own visual identity; not when only picking a one-off campaign look. |
| [`premium-landing-builder`](skills/premium-landing-builder/SKILL.md) | Use when designing and implementing a responsive marketing landing page, commercial website, interactive product showcase, editorial launch or pricing page with distinctive art direction and creative development; use web-conversion-ux separately when only diagnosing funnel friction. |
| [`premium-dashboard-builder`](skills/premium-dashboard-builder/SKILL.md) | Use when designing and implementing data-heavy administrative dashboards, SaaS workspaces, tables, charts and data visualizations (SVG or canvas, sharp on HiDPI), workflows and operational interfaces; not for marketing landing pages. |
| [`web-motion-engineer`](skills/web-motion-engineer/SKILL.md) | Use when designing, implementing, choreographing or debugging interactive web animations, microinteractions, gesture physics, scroll storytelling, Rive/SVG/Canvas motion or UI polish; not for exporting standalone video files. |
| [`web-3d-experience-builder`](skills/web-3d-experience-builder/SKILL.md) | Use when designing and implementing interactive 3D web experiences, creative coding canvases, WebGL/WebGPU/TSL shaders, product showcases or spatial storytelling; not for offline 3D rendering only. |
| [`web-conversion-ux`](skills/web-conversion-ux/SKILL.md) | Use to diagnose low conversion and friction in public or internal web journeys, sharpen value-proposition copy, and design ethical conversion improvements; not for statistical experiment sizing or full visual builds. |

</details>

<details>
<summary><b>Web: qualidade verificável</b> · 4 skills · <code>web-quality</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`frontend-visual-qa`](skills/frontend-visual-qa/SKILL.md) | Use when evaluating rendered web interfaces for both aesthetic/interface-craft quality and responsive, interactive, motion or visual regressions, including blurry HiDPI canvases and colliding labels; do not use as the primary reviewer of API-only PRs. |
| [`web-accessibility-audit`](skills/web-accessibility-audit/SKILL.md) | Use when auditing WCAG, keyboard access, screen-reader semantics and focus behavior; not as generic visual polish. |
| [`web-performance-engineer`](skills/web-performance-engineer/SKILL.md) | Use when optimizing web load and interaction performance including audits that measure LCP, INP, CLS, JS hydration and bundle size; not for purely SEO indexing. |
| [`web-security-review`](skills/web-security-review/SKILL.md) | Use for frontend security reviews of auth, browser integrations, untrusted data, dependencies or client-side secrets; not for generic styling changes. |

</details>

<details>
<summary><b>Marca, identidade e produção visual</b> · 9 skills · <code>brand-visual</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`product-art-direction`](skills/product-art-direction/SKILL.md) | Use when defining, adapting or auditing product art direction, including approved brands, campaign visual language, operational interfaces and thermal print. Hand full multi-channel brand systems to brand-identity-system and token implementation to design-system-architect. |
| [`brand-identity-system`](skills/brand-identity-system/SKILL.md) | Use when conceiving or evolving a complete visual identity system beyond a standalone logo — unifying brand concept, typography, symbol systems, derived graphic devices, patterns, color, photography/illustration direction, sub-brand architecture, kinetic motion language, and physical/digital applications. Hand standalone mark crafting to logo-design and code token implementation to design-system-architect. |
| [`logo-design`](skills/logo-design/SKILL.md) | Cria, critica, revisa ou redesenha logos, logotipos, wordmarks autorais, lettering, símbolos, monogramas, ligaturas, emblemas e marcas ilustrativas com inteligência conceitual, rigor óptico, anatomia tipográfica e construção vetorial profissional — do briefing à entrega de masters e variantes. |
| [`logo-animation`](skills/logo-animation/SKILL.md) | Cria, dirige, implementa ou revisa animação de logo e motion branding a partir de marca aprovada — cobrindo identidade cinética, comportamento de marca em movimento, logo reveals, assinaturas interativas, morphing, lettering animado, vinhetas, loops e cenas 3D para web, produto, vídeo e redes. |
| [`graphic-design-production`](skills/graphic-design-production/SKILL.md) | Cria e renderiza peças gráficas editoriais e comerciais, como cartazes, flyers, banners, capas, mockups e infográficos. Use quando a entrega principal for uma composição estática. |
| [`editorial-diagram-design`](skills/editorial-diagram-design/SKILL.md) | Use when designing information-rich editorial diagrams, software/system architecture visuals, ERDs, sequence/state/dataflow/timeline/Sankey/Wardley charts, PR architecture diffs, or interactive one-page technical explainers in self-contained HTML+SVG. Not for brand logos (logo-design), operational SaaS dashboards (premium-dashboard-builder), standalone rendered videos (code-driven-motion-storytelling), or normalizing existing brand SVG files (vector-asset-production). |
| [`vector-asset-production`](skills/vector-asset-production/SKILL.md) | Use when designing proprietary SVG icon families, pictograms, social highlight icons, editorial spot illustrations or custom graphic marks, OR when normalizing, optimizing and accepting reusable SVG assets from existing masters. Route full brand logo design to logo-design and narrative animation to code-driven-motion-storytelling. |
| [`commercial-image-production`](skills/commercial-image-production/SKILL.md) | Dirige e produz imagens comerciais com fotografia, composição híbrida, geração ou edição assistida por IA, incluindo fotografia de produto, cenas editoriais, fundos, variações e integração com assets aprovados. |
| [`visual-delivery-qa`](skills/visual-delivery-qa/SKILL.md) | Revisa artes gráficas estáticas e sequências visuais exportadas, incluindo Stories, carrosséis, anúncios, mockups e provas. Avalia tanto direção de arte/efeito visual quanto precisão factual, marca e entrega técnica. |

</details>

<details>
<summary><b>Motion, vídeo e 3D</b> · 3 skills · <code>motion-media</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`code-driven-motion-storytelling`](skills/code-driven-motion-storytelling/SKILL.md) | Use for storyboards and original code-driven explainers, animated Stories/Reels, timed SVG, Canvas or 3D audiovisual sequences, and original programmatic video production; not for ordinary UI transitions. |
| [`video-delivery-qa`](skills/video-delivery-qa/SKILL.md) | Use when inspecting or accepting a finished video, caption file, or media export against a delivery contract. Covers playback, streams, frame sampling, captions, audio, alpha and channel compatibility. Route original story and animation authoring to code-driven-motion-storytelling. |
| [`3d-asset-preflight`](skills/3d-asset-preflight/SKILL.md) | Use when preparing or verifying a model, scene or GLB/glTF asset for handoff from a 3D editor to a viewer or production pipeline, including model checks, transforms, materials, scale and export budgets. |

</details>

<details>
<summary><b>Conteúdo, campanhas e crescimento</b> · 5 skills · <code>social-growth</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`social-campaign-planning`](skills/social-campaign-planning/SKILL.md) | Planeja campanhas e calendários de conteúdo social com público, posicionamento, voz, distribuição, hipótese de criativo e métricas. Use para estratégia de várias peças ou canais. |
| [`social-content-production`](skills/social-content-production/SKILL.md) | Escreve e produz peças para redes sociais, como carrosséis, feed, Stories, capas de Reels, thumbnails e criativos publicitários. Inclui hooks, legendas, CTAs e roteiros curtos. |
| [`launch-and-adoption-planning`](skills/launch-and-adoption-planning/SKILL.md) | Planeja o lançamento, adoção, developer marketing e crescimento open source de produtos, ferramentas técnicas, serviços ou mudanças internas — cobrindo posicionamento, quickstarts, demonstrações reproduzíveis, distribuição em comunidades, onboarding e medição honesta. |
| [`growth-experiment-designer`](skills/growth-experiment-designer/SKILL.md) | Use for A/B test design, randomization, sample planning, guardrails and statistical decision rules; not for a general usability review. |
| [`marketing-analytics-engineer`](skills/marketing-analytics-engineer/SKILL.md) | Use when implementing or auditing web analytics, event taxonomies, attribution identifiers and funnel instrumentation; not for interpreting an A/B test alone. |

</details>

<details>
<summary><b>SEO e busca por IA</b> · 5 skills · <code>seo</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`seo-technical-auditor`](skills/seo-technical-auditor/SKILL.md) | Use for technical SEO discovery, indexing, crawl signals, canonical tags and sitemaps; not for tuning Web Vitals without indexing impact. |
| [`seo-structured-data-engineer`](skills/seo-structured-data-engineer/SKILL.md) | Use when writing or validating Schema.org JSON-LD, Product or Offer metadata, breadcrumbs and rich-result markup; not for generic keyword research. |
| [`seo-ai-search-visibility`](skills/seo-ai-search-visibility/SKILL.md) | Use to audit AI answer-engine citations, GEO, AI Overviews and brand representation with dated examples; not for claiming guaranteed AI ranking. |
| [`seo-programmatic-architecture`](skills/seo-programmatic-architecture/SKILL.md) | Use when designing scalable data-driven SEO templates, directories, product/category and comparison pages; not for manually authoring one blog post. |
| [`seo-content-strategy`](skills/seo-content-strategy/SKILL.md) | Use for keyword and intent research, topic clusters, content briefs and editorial SEO plans; not for technical crawling bugs. |

</details>

<details>
<summary><b>Engenharia de software, backend e operação</b> · 6 skills · <code>engineering</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`engineering-tdd-implementer`](skills/engineering-tdd-implementer/SKILL.md) | Use for test-first implementation and bug fixes through observable public entry points, including snapshots, authenticated UI and independent batches. |
| [`engineering-independent-review`](skills/engineering-independent-review/SKILL.md) | Use to review a diff or pull request against its specification and coding standards independently; not as the primary implementer of a new feature. |
| [`backend-service-engineering`](skills/backend-service-engineering/SKILL.md) | Implementa ou audita serviços backend, workers e fluxos de dados com concorrência, transações, filas, migrações, coexistência de clientes ou desempenho de banco. |
| [`api-contract-design`](skills/api-contract-design/SKILL.md) | Define e revisa contratos de APIs e integrações quando a tarefa envolve esquemas, erros, paginação, idempotência ou compatibilidade. |
| [`service-reliability-observability`](skills/service-reliability-observability/SKILL.md) | Melhora a operação de APIs, workers e serviços quando a tarefa envolve SLOs, métricas, alertas, traces ou saúde de filas. |
| [`backup-recovery-assurance`](skills/backup-recovery-assurance/SKILL.md) | Planeja e verifica backup, recuperação de serviço e continuidade quando a tarefa envolve RPO, RTO ou testes de restauração. |

</details>

<details>
<summary><b>Segurança de aplicações e entrega</b> · 7 skills · <code>appsec</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`secure-coding-baseline`](skills/secure-coding-baseline/SKILL.md) | Aplica ou audita controles de segurança para mudanças de código, incluindo validação, autorização, fronteiras de saída, impressão e requisitos ASVS. |
| [`api-security-review`](skills/api-security-review/SKILL.md) | Revisa defensivamente código e configuração de APIs quando a tarefa envolve autorização por recurso, separação de tenants, exposição de dados ou limites operacionais. |
| [`threat-modeling`](skills/threat-modeling/SKILL.md) | Modela ameaças defensivamente para novos sistemas e alterações de arquitetura, fluxos de dados ou fronteiras de confiança. |
| [`security-audit`](skills/security-audit/SKILL.md) | Planeja e executa auditoria defensiva de código e configuração em aplicações, APIs, agentes, serviços e releases quando é preciso rastrear escopo, cobertura, evidência independente e achados verificáveis. |
| [`vulnerability-triage-remediation`](skills/vulnerability-triage-remediation/SKILL.md) | Triage alertas de vulnerabilidades existentes, avalia exposição e dependências afetadas e acompanha correção ou mitigação. |
| [`devsecops-pipeline-hardening`](skills/devsecops-pipeline-hardening/SKILL.md) | Revisa e melhora CI/CD quando a tarefa envolve scanners defensivos, permissões, segredos, SBOM, dependências ou proveniência de artefatos. |
| [`pentest-governance-remediation`](skills/pentest-governance-remediation/SKILL.md) | Prepara escopo de pentest autorizado e transforma relatórios já existentes em triagem, correções e validação defensiva. |

</details>

<details>
<summary><b>Segurança da informação e governança</b> · 8 skills · <code>infosec</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`cybersecurity-baseline`](skills/cybersecurity-baseline/SKILL.md) | Avalia controles mínimos de segurança organizacional quando a tarefa envolve inventário, identidade, backups, monitoramento ou resposta a incidentes. |
| [`information-security-risk-management`](skills/information-security-risk-management/SKILL.md) | Analisa e trata riscos de segurança da informação, com registro, plano de ação, aceite e risco residual. |
| [`security-control-assurance`](skills/security-control-assurance/SKILL.md) | Planeja e verifica efetividade de controles de segurança, organiza evidências de auditoria e acompanha planos de correção. |
| [`security-incident-response`](skills/security-incident-response/SKILL.md) | Organiza preparação e resposta defensiva a incidentes de segurança com triagem, preservação de evidência, contenção aprovada e recuperação. |
| [`identity-access-governance`](skills/identity-access-governance/SKILL.md) | Revisa ou estrutura governança de identidades quando a tarefa envolve concessões, privilégios, revisão periódica, contas de serviço ou desligamento. |
| [`system-hardening`](skills/system-hardening/SKILL.md) | Planeja e valida hardening defensivo de sistemas operacionais, servidores, contêineres e serviços gerenciados. |
| [`third-party-security-assessment`](skills/third-party-security-assessment/SKILL.md) | Avalia segurança e resiliência de fornecedores, SaaS e integrações antes da contratação e em revisões periódicas. |
| [`data-protection-engineering`](skills/data-protection-engineering/SKILL.md) | Implementa ou revisa proteção de dados em produtos, integrações, pipelines e aplicações de IA. |

</details>

<details>
<summary><b>IA, agentes e skills</b> · 5 skills · <code>ai</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`ai-solution-design`](skills/ai-solution-design/SKILL.md) | Planeja e implementa soluções de IA com modelos, ferramentas, RAG ou workflows conforme o caso e os critérios de qualidade do projeto. |
| [`ai-evaluation`](skills/ai-evaluation/SKILL.md) | Projeta e executa avaliações de aplicações de IA, RAG e agentes para comparar qualidade, custo, latência, segurança e regressões. |
| [`ai-governance`](skills/ai-governance/SKILL.md) | Estrutura governança de IA para inventário, aprovação, supervisão, gestão de riscos e revisão contínua de casos de uso. |
| [`ai-agent-hardening`](skills/ai-agent-hardening/SKILL.md) | Revisa e reforça defensivamente os limites de confiança de agentes de IA, ferramentas MCP, conectores e pipelines RAG. |
| [`agent-skill-quality-engineer`](skills/agent-skill-quality-engineer/SKILL.md) | Use when designing, validating and refining Agent Skills or SKILL.md activation rules; not for general code review or web UI testing. |

</details>

<details>
<summary><b>Negócio e projetos</b> · 7 skills · <code>business</code></summary>

| Skill | Quando usar |
| --- | --- |
| [`business-opportunity-discovery`](skills/business-opportunity-discovery/SKILL.md) | Investiga problemas, necessidades e oportunidades de negócio para decidir se uma ideia de produto, serviço ou melhoria interna merece um piloto. |
| [`market-competitive-research`](skills/market-competitive-research/SKILL.md) | Pesquisa mercado, alternativas e concorrência para definir segmentos, diferenciação e estimativas fundamentadas. |
| [`business-model-design`](skills/business-model-design/SKILL.md) | Desenha e revisa modelos de negócio e de operação, conectando proposta de valor, canais, receitas ou benefícios, custos e capacidade de execução. |
| [`business-case-investment`](skills/business-case-investment/SKILL.md) | Prepara ou revisa business cases para comparar alternativas de investimento, incluindo custos, benefícios, riscos e critérios de decisão. |
| [`project-initiation`](skills/project-initiation/SKILL.md) | Transforma uma ideia aprovada ou em avaliação em termo de abertura, com objetivo, escopo, resultados, papéis e critérios de sucesso. |
| [`project-delivery-planning`](skills/project-delivery-planning/SKILL.md) | Planeja e acompanha execução de projetos com entregas, dependências, capacidade, riscos, mudanças e acompanhamento de benefícios. |
| [`business-process-design`](skills/business-process-design/SKILL.md) | Mapeia e melhora processos de negócio, com fluxo atual e futuro, responsáveis, controles, exceções e indicadores. |

</details>

<!-- catalog:end -->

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
