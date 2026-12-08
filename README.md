<div align="center">

# Skills

**Conhecimento especializado que o seu agente de IA carrega só quando precisa.**

<!-- count -->84<!-- /count --> <a href="https://agentskills.io/specification">Agent Skills</a> e 11 agentes especializados para Claude Code, Codex, Gemini CLI e Antigravity.

[Comece](#comece-em-3-passos) · [O que tem dentro](#o-que-tem-dentro) · [Agentes](#agentes-especializados) · [Guia de uso](docs/usage-guide.md) · [Catálogo](#catálogo) · [Evidência](#evidência)

</div>

---

## O que é

Uma **skill** é uma pasta com instruções de especialista: quando usar, o que fazer, como verificar e o que entregar. Você instala a biblioteca uma vez e continua pedindo as coisas do jeito de sempre. Quando o pedido combina com uma skill, o agente a carrega sozinho; quando não combina, ela não ocupa espaço.

> **Exemplo.** Você pede *"revise a acessibilidade do checkout"*. O agente reconhece o pedido, abre `web-accessibility-audit` e segue o roteiro dela: teclado, leitor de tela, foco e contraste, com evidência de cada critério. Você não precisou citar a skill.

| | |
| --- | --- |
| **Uma fonte só** | Os agentes recebem links para este checkout, nunca cópias. Um `git pull` atualiza todos de uma vez. |
| **Leve** | Cada sessão carrega só a lista de nomes e descrições. O conteúdo entra quando a skill é usada. |
| **Verificável** | Cada skill diz como provar que o trabalho ficou certo, e a biblioteca mede se o agente encontra, escolhe e aplica a skill. |
| **Seguro para instalar** | O instalador só mexe no que ele mesmo criou. Pastas, links e configurações de terceiros ficam intactos. |

## Comece em 3 passos

Requer Git e Python 3.10+. Nada além da biblioteca padrão do Python.

**1. Baixe a biblioteca**

```sh
git clone https://github.com/emanuelmaraujo/skills.git
cd skills
```

**2. Instale nos seus agentes**

```sh
python scripts/skills.py install       # skills em todos os agentes encontrados
python scripts/agents.py install       # opcional: os agentes especializados
```

**3. Confira o que cada agente enxerga**

```sh
python scripts/skills.py doctor --probe
```

Pronto. Agora é só trabalhar normalmente. Para atualizar depois, rode `git pull` (e `agents.py install` de novo se os agentes mudaram).

<details>
<summary><b>Mais opções de instalação</b></summary>

```sh
python scripts/skills.py install --profile web             # só um perfil (veja o catálogo)
python scripts/skills.py install --skill logo-design       # só skills específicas
python scripts/skills.py install --agent claude            # só um agente
python scripts/skills.py uninstall                         # remove apenas o que o instalador criou
python scripts/skills.py route "auditar WCAG do checkout"  # qual skill serve para um pedido, sem chamar modelo
```

| Agente | Onde a biblioteca aparece |
| --- | --- |
| Claude Code | `~/.claude/skills`, um link por skill |
| Codex | `~/.agents/skills`, um link por skill |
| Gemini CLI¹ | `~/.agents/skills`, os mesmos links do Codex |
| Antigravity (app, `agy`, IDE) | `~/.gemini/config/skills.json`, uma entrada de manifesto |

No Windows os links são *junctions* e dispensam privilégio de administrador; nos demais sistemas são symlinks.

O `doctor` separa quatro estados que costumam se confundir: **no repositório**, **instalada**, **descoberta** (o agente lista a skill) e **ativada** (uma execução real a carregou). Ele também aponta skills ausentes, duplicadas ou desatualizadas, links quebrados e o tamanho da listagem que cada sessão paga.

¹ Desde 2026-06-18 o Gemini CLI atende só chave paga da Gemini API, credenciais Vertex/Enterprise e Code Assist Standard/Enterprise; assinantes AI Pro/Ultra e o Code Assist individual gratuito passaram ao Antigravity CLI. O Cursor virou Grok Build em 2026-11-30; esta biblioteca ainda não tem adaptador para ele, e `AGENTS.md` mais `.agents/skills` são as entradas portáveis.

</details>

## O que tem dentro

| Área | Exemplos do que as skills fazem |
| --- | --- |
| **Produto web** | Landing pages e dashboards com direção de arte, design system, motion, 3D, performance, acessibilidade e QA visual |
| **Marca e produção visual** | Identidade visual, logo e animação de logo, peças gráficas, imagens comerciais, vídeo, campanhas e conteúdo social |
| **SEO e busca por IA** | Auditoria técnica, estratégia de conteúdo, dados estruturados, páginas programáticas e presença em respostas de IA |
| **Engenharia e segurança** | Backend, APIs, TDD, revisão independente, auditoria de segurança, modelagem de ameaças, hardening e resposta a incidentes |
| **IA** | Desenho de soluções com LLM e RAG, avaliação, governança e proteção de agentes |
| **Negócio e gestão** | Oportunidades, business case, processos, projetos, gestão de TI, ITSM, fornecedores, automação e mudança organizacional |
| **Liderança e escritório** | Comunicação executiva, decisão e negociação, liderança de equipes, BI, planilhas, documentos, apresentações e produtividade |
| **Aprendizagem e pesquisa** | Tutoria adaptativa, preparação para provas, design instrucional e pesquisa científica com evidência verificável |

A lista completa, com a descrição de cada skill, está no [catálogo](#catálogo).

## Agentes especializados

Um agente é um papel com permissões próprias, que usa as skills da biblioteca. **Nenhum roda sozinho:** você pede pelo nome, por exemplo *"use o agente security-auditor para auditar as rotas de pagamento"*.

| Agente | Use quando | Maturidade |
| --- | --- | --- |
| `security-auditor` | Antes de um release ou quando muda uma fronteira de confiança (auth, tenants, uploads, agentes). Nunca edita | Avaliado, ganho preliminar |
| `verification-engineer` | Depois de implementar: prova GO / NO-GO contra os critérios de aceite e deixa testes de regressão | Avaliado, ganho preliminar |
| `independent-reviewer` | Para revisar um PR que você ou outro agente escreveu. Nunca edita | Avaliado, sem ganho medido |
| `visual-critic` | Depois que algo foi renderizado: defeitos técnicos e qualidade contra o próprio brief | Avaliado, sem ganho medido |
| `principal-architect` | Antes de mudanças difíceis de reverter, que cruzam serviços, dados ou contratos | Experimental |
| `creative-director` | No começo de um trabalho criativo, ou quando o resultado parece genérico. Não constrói | Experimental |
| `research-intelligence` | Para escolher tecnologia, comparar ferramentas e checar fatos e literatura científica | Experimental |
| `strategic-advisor` | Para testar investimentos, roadmaps e trade-offs antes de levar à diretoria | Experimental |
| `chief-of-staff` | Para consolidar frentes, preparar reuniões e acompanhar compromissos e bloqueios | Experimental |
| `business-analyst` | Para diagnosticar processos e KPIs e escolher entre processo, low-code, API ou IA | Experimental |
| `leadership-coach` | Para preparar feedbacks difíceis, delegação, 1:1s e conflitos | Experimental |

Detalhes de permissões e da evidência por agente estão em [agents/README.md](agents/README.md). O [guia de uso](docs/usage-guide.md) mostra como pedir cada um no Claude Code, no Codex e no Antigravity, e como combiná-los com as skills.

## Como funciona

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/architecture-dark.svg">
  <img alt="skills/ é a fonte única. Com library.json, ela alimenta scripts/skills.py, que cria links em ~/.claude/skills (Claude Code) e ~/.agents/skills (Codex e Gemini CLI) e uma entrada de manifesto em ~/.gemini/config/skills.json (Antigravity). O doctor --probe e os evals observam os agentes e gravam resumos em docs/evidence." src="docs/assets/readme/architecture-light.svg" width="880">
</picture>

Uma skill só ajuda quando passa por todas as etapas abaixo. A biblioteca verifica cada uma separadamente:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/lifecycle-dark.svg">
  <img alt="Ciclo de vida de uma skill em sete etapas: criação, instalação e descoberta (determinísticas, no CI); ativação, execução, validação por checagem oculta e evolução (medidas com agentes reais). A evolução volta para a criação." src="docs/assets/readme/lifecycle-light.svg" width="880">
</picture>

| Etapa | A pergunta | Como se verifica |
| --- | --- | --- |
| Criação | O pacote é válido e pertence a uma área? | `validate_skills.py` e `library.json`, no CI |
| Instalação | A pasta do agente aponta para este checkout? | `skills.py install` e `doctor` |
| Descoberta | O agente lista a skill? | `doctor --probe`: exato no Claude Code e no Codex, relatado pelo modelo no Antigravity |
| Ativação | O agente escolhe a skill certa sem que ela seja citada? | [`evals/activation.json`](evals/activation.json) com agentes reais |
| Execução | Ele leu o passo e a referência necessários e usou ferramentas reais? | Log de ferramentas da execução |
| Validação | O resultado entregue está correto? | Checagem oculta em [`evals/checks/`](evals/checks/), nunca mostrada ao agente |
| Evolução | O que a evidência pede para mudar? | `skills.py lint-activation`, descrições e referências |

O [ciclo de vida das skills](docs/skill-lifecycle.md) traz as fontes oficiais de cada agente, os comportamentos observados e os comandos de avaliação.

<details>
<summary><b>Princípios de escrita das skills</b></summary>

- **A descrição faz o roteamento.** Ela abre com as palavras que o usuário usaria, assume uma única responsabilidade e diz para o que a skill não serve. `lint-activation` aponta pares sobrepostos e descrições sem limite.
- **Carregamento progressivo.** Toda sessão paga só a listagem: cerca de 19.000 caracteres (~4.700 tokens) para as 84 skills, ou de 530 a 1.220 tokens com um perfil. O corpo da skill (mediana de ~3.300 caracteres) entra quando ela é ativada. As referências, que somam cerca de 1,2 MB, entram só no passo que precisa delas.
- **Verificar o que foi entregue, não o build.** Antes de mudar qualquer coisa, a skill define quem vai observar cada critério: interfaces em DPR 2–3 com recortes 1:1; motion quadro a quadro; interações com ponteiro, toque e teclado reais; funcionalidades de ponta a ponta, incluindo reenvios e eventos duplicados; conteúdo compartilhado com revisão fixada e hash. Tudo isso está nos [portões de qualidade](docs/quality-gates.md), que acompanham cada pacote.
- **Evidência proporcional e honesta.** O que não foi executado aparece como BLOCKED ou SKIP, com o motivo. Nenhum número de efetividade aparece sem a execução que o produziu.

</details>

## Evidência

O que foi medido com agentes reais, e o que isso permite afirmar. Medições de 2026-12-03 no Windows 11, com uma execução por célula (n=1): são observações, não taxas. Os resumos e o método estão em [`docs/evidence/`](docs/evidence/README.md).

**Em resumo:**
- **Instalação e descoberta melhoraram de fato.** Antes, 11 skills não estavam vinculadas em nenhum agente e o Antigravity não via nenhuma das 67 da época. Na medição, os três agentes listaram as 67. Hoje as 84 estão instaladas nos quatro agentes.
- **A seleção funciona:** 15 a 18 acertos em 18 pedidos que não citam a skill.
- **Ganho de resultado ainda não foi demonstrado:** as tarefas de execução medidas ficaram no teto com e sem a biblioteca, e este README não afirma o contrário.

<details>
<summary><b>Tabelas e leitura detalhada</b></summary>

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
- **Seleção.** As descrições reconhecem as tarefas, sem ativações indevidas fora de uma skill de QA chamada como companheira. As falhas restantes vêm, na maioria, de agentes que inspecionam a pasta vazia e param antes de escolher. A descrição ajustada para canvas em HiDPI passou a ser escolhida pelo Antigravity. No Claude Code, dois casos sem mudança de descrição trocaram de resultado em sentidos opostos, o que dá a medida do ruído.
- **Execução.** As duas tarefas ficaram no teto com e sem a biblioteca. O Claude Code não carregou nenhuma skill da biblioteca nas tarefas de execução. O Antigravity carregou as skills certas e gastou mais tokens. Tarefas mais difíceis, em que o conhecimento da skill decida o resultado, são o próximo passo de avaliação.

</details>

## Catálogo

<!-- catalog:start -->

### Perfis de instalação

Um perfil instala só as áreas de que você precisa e deixa a listagem de cada sessão menor.

| Perfil | Para quem | Skills | Instalar |
| --- | --- | ---: | --- |
| **all** | Biblioteca inteira. | 84 | `install --profile all` |
| **web** | Produto web do conceito à verificação. | 17 | `install --profile web` |
| **creative** | Marca, peças, motion e campanhas. | 17 | `install --profile creative` |
| **engineering** | Backend, APIs, SaaS e segurança de aplicação. | 18 | `install --profile engineering` |
| **security** | Segurança de aplicações e da organização. | 15 | `install --profile security` |
| **business** | Descoberta, investimento e entrega de projetos. | 12 | `install --profile business` |
| **executive** | Gestão executiva, TI, liderança, BI, automação e documentos. | 20 | `install --profile executive` |
| **it-leadership** | Coordenação e governança de TI, ITSM, liderança e segurança. | 23 | `install --profile it-leadership` |
| **productivity** | Documentos, planilhas, apresentações, BI, comunicação e liderança. | 8 | `install --profile productivity` |
| **education** | Tutoria adaptativa, preparação para provas, design instrucional, pesquisa científica e produtividade de estudos. | 9 | `install --profile education` |

### Skills por área

Clique numa área para ver as skills. A coluna da direita é a descrição que o agente lê para decidir quando usar cada skill; por isso está em inglês e diz também para o que ela não serve.

<details>
<summary><b>Web: direção, construção e motion</b> · 8 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`web-design-orchestrator`](skills/web-design-orchestrator/SKILL.md) | Use for a multi-step web build requiring coordinated brand/art direction, research, design system, implementation, bespoke assets, motion/3D and independent QA; not for narrow one-component fixes. |
| [`web-reference-researcher`](skills/web-reference-researcher/SKILL.md) | Use when researching, observing and distilling real website, app and UI references to inform composition, typography, interaction and visual direction; not for implementing a page or copying third-party identity. |
| [`design-system-architect`](skills/design-system-architect/SKILL.md) | Use when designing, implementing or auditing reusable design tokens, typography scales, spacing, optical interface craft, iconography, component variants and system conventions that express a product's own visual identity; not when only picking a one-off campaign look. |
| [`premium-landing-builder`](skills/premium-landing-builder/SKILL.md) | Use when designing and implementing a responsive marketing landing page, commercial website, interactive product showcase, editorial launch or pricing page with distinctive art direction and creative development; use web-conversion-ux separately when only diagnosing funnel friction. |
| [`premium-dashboard-builder`](skills/premium-dashboard-builder/SKILL.md) | Use when designing and implementing data-heavy web administrative dashboards, SaaS workspaces, tables, SVG/canvas charts and operational UI workflows; not for marketing landing pages (premium-landing-builder) or corporate BI metrics/statistical/semantic modeling (business-intelligence-analysis). |
| [`web-motion-engineer`](skills/web-motion-engineer/SKILL.md) | Use when designing, implementing, choreographing or debugging interactive web animations, microinteractions, gesture physics, scroll storytelling, Rive/SVG/Canvas motion or UI polish; not for exporting standalone video files. |
| [`web-3d-experience-builder`](skills/web-3d-experience-builder/SKILL.md) | Use when designing and implementing interactive 3D web experiences, creative coding canvases, WebGL/WebGPU/TSL shaders, product showcases or spatial storytelling; not for offline 3D rendering only. |
| [`web-conversion-ux`](skills/web-conversion-ux/SKILL.md) | Use to diagnose low conversion and friction in public or internal web journeys, sharpen value-proposition copy, and design ethical conversion improvements; not for statistical experiment sizing or full visual builds. |

</details>

<details>
<summary><b>Web: qualidade verificável</b> · 4 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`frontend-visual-qa`](skills/frontend-visual-qa/SKILL.md) | Use when evaluating rendered web interfaces for both aesthetic/interface-craft quality and responsive, interactive, motion or visual regressions, including blurry HiDPI canvases and colliding labels; do not use as the primary reviewer of API-only PRs. |
| [`web-accessibility-audit`](skills/web-accessibility-audit/SKILL.md) | Use when auditing WCAG, keyboard access, screen-reader semantics and focus behavior; not as generic visual polish. |
| [`web-performance-engineer`](skills/web-performance-engineer/SKILL.md) | Use when optimizing web load and interaction performance including audits that measure LCP, INP, CLS, JS hydration and bundle size; not for purely SEO indexing. |
| [`web-security-review`](skills/web-security-review/SKILL.md) | Use for frontend security reviews of auth, browser integrations, untrusted data, dependencies or client-side secrets; not for generic styling changes. |

</details>

<details>
<summary><b>Marca, identidade e produção visual</b> · 9 skills</summary>

| Skill | Quando o agente usa |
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
<summary><b>Motion, vídeo e 3D</b> · 3 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`code-driven-motion-storytelling`](skills/code-driven-motion-storytelling/SKILL.md) | Use for storyboards and original code-driven explainers, animated Stories/Reels, timed SVG, Canvas or 3D audiovisual sequences, and original programmatic video production; not for ordinary UI transitions. |
| [`video-delivery-qa`](skills/video-delivery-qa/SKILL.md) | Use when inspecting or accepting a finished video, caption file, or media export against a delivery contract. Covers playback, streams, frame sampling, captions, audio, alpha and channel compatibility. Route original story and animation authoring to code-driven-motion-storytelling. |
| [`3d-asset-preflight`](skills/3d-asset-preflight/SKILL.md) | Use when preparing or verifying a model, scene or GLB/glTF asset for handoff from a 3D editor to a viewer or production pipeline, including model checks, transforms, materials, scale and export budgets. |

</details>

<details>
<summary><b>Conteúdo, campanhas e crescimento</b> · 5 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`social-campaign-planning`](skills/social-campaign-planning/SKILL.md) | Planeja campanhas e calendários de conteúdo social com público, posicionamento, voz, distribuição, hipótese de criativo e métricas. Use para estratégia de várias peças ou canais. |
| [`social-content-production`](skills/social-content-production/SKILL.md) | Escreve e produz peças para redes sociais, como carrosséis, feed, Stories, capas de Reels, thumbnails e criativos publicitários. Inclui hooks, legendas, CTAs e roteiros curtos. |
| [`launch-and-adoption-planning`](skills/launch-and-adoption-planning/SKILL.md) | Use ao planejar lançamento de produtos, ferramentas técnicas ou projetos open source, developer marketing, quickstarts, demos, distribuição em comunidades e medição honesta de adoção; não para gestão interna de mudança organizacional e ADKAR (organizational-change-management). |
| [`growth-experiment-designer`](skills/growth-experiment-designer/SKILL.md) | Use for A/B test design, randomization, sample planning, guardrails and statistical decision rules; not for a general usability review. |
| [`marketing-analytics-engineer`](skills/marketing-analytics-engineer/SKILL.md) | Use when implementing or auditing web analytics, event taxonomies, attribution identifiers and funnel instrumentation; not for interpreting an A/B test alone. |

</details>

<details>
<summary><b>SEO e busca por IA</b> · 5 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`seo-technical-auditor`](skills/seo-technical-auditor/SKILL.md) | Use for technical SEO discovery, indexing, crawl signals, canonical tags and sitemaps; not for tuning Web Vitals without indexing impact. |
| [`seo-structured-data-engineer`](skills/seo-structured-data-engineer/SKILL.md) | Use when writing or validating Schema.org JSON-LD, Product or Offer metadata, breadcrumbs and rich-result markup; not for generic keyword research. |
| [`seo-ai-search-visibility`](skills/seo-ai-search-visibility/SKILL.md) | Use to audit AI answer-engine citations, GEO, AI Overviews and brand representation with dated examples; not for claiming guaranteed AI ranking. |
| [`seo-programmatic-architecture`](skills/seo-programmatic-architecture/SKILL.md) | Use when designing scalable data-driven SEO templates, directories, product/category and comparison pages; not for manually authoring one blog post. |
| [`seo-content-strategy`](skills/seo-content-strategy/SKILL.md) | Use for keyword and intent research, topic clusters, content briefs and editorial SEO plans; not for technical crawling bugs. |

</details>

<details>
<summary><b>Engenharia de software, backend e operação</b> · 6 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`engineering-tdd-implementer`](skills/engineering-tdd-implementer/SKILL.md) | Use for test-first implementation and bug fixes through observable public entry points, including snapshots, authenticated UI and independent batches. |
| [`engineering-independent-review`](skills/engineering-independent-review/SKILL.md) | Use to review a diff or pull request against its specification and coding standards independently; not as the primary implementer of a new feature. |
| [`backend-service-engineering`](skills/backend-service-engineering/SKILL.md) | Implementa ou audita serviços backend, workers e fluxos de dados com concorrência, transações, filas, migrações, coexistência de clientes ou desempenho de banco. |
| [`api-contract-design`](skills/api-contract-design/SKILL.md) | Define e revisa contratos de APIs e integrações quando a tarefa envolve esquemas, erros, paginação, idempotência ou compatibilidade. |
| [`service-reliability-observability`](skills/service-reliability-observability/SKILL.md) | Use ao melhorar a confiabilidade de APIs, workers e serviços de software com SLIs, SLOs, orçamento de erro, métricas, alertas, traces ou saúde de filas; não para gestão corporativa de service desk, ITIL, CMDB ou CAB (it-service-management). |
| [`backup-recovery-assurance`](skills/backup-recovery-assurance/SKILL.md) | Planeja e verifica backup, recuperação de serviço e continuidade quando a tarefa envolve RPO, RTO ou testes de restauração. |

</details>

<details>
<summary><b>Segurança de aplicações e entrega</b> · 7 skills</summary>

| Skill | Quando o agente usa |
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
<summary><b>Segurança da informação e governança</b> · 8 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`cybersecurity-baseline`](skills/cybersecurity-baseline/SKILL.md) | Avalia controles mínimos de segurança organizacional quando a tarefa envolve inventário, identidade, backups, monitoramento ou resposta a incidentes. |
| [`information-security-risk-management`](skills/information-security-risk-management/SKILL.md) | Analisa e trata riscos de segurança da informação, com registro, plano de ação, aceite e risco residual. |
| [`security-control-assurance`](skills/security-control-assurance/SKILL.md) | Planeja e verifica efetividade de controles de segurança, organiza evidências de auditoria e acompanha planos de correção. |
| [`security-incident-response`](skills/security-incident-response/SKILL.md) | Organiza preparação e resposta defensiva a incidentes de segurança com triagem, preservação de evidência, contenção aprovada e recuperação. |
| [`identity-access-governance`](skills/identity-access-governance/SKILL.md) | Revisa ou estrutura governança de identidades quando a tarefa envolve concessões, privilégios, revisão periódica, contas de serviço ou desligamento. |
| [`system-hardening`](skills/system-hardening/SKILL.md) | Planeja e valida hardening defensivo de sistemas operacionais, servidores, contêineres e serviços gerenciados. |
| [`third-party-security-assessment`](skills/third-party-security-assessment/SKILL.md) | Use ao auditar postura de cibersegurança, privacidade, controles e resiliência técnica de terceiros, SaaS e suboperadores; não para cotações comerciais nem negociação de preços. |
| [`data-protection-engineering`](skills/data-protection-engineering/SKILL.md) | Implementa ou revisa proteção de dados em produtos, integrações, pipelines e aplicações de IA. |

</details>

<details>
<summary><b>IA, agentes e skills</b> · 5 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`ai-solution-design`](skills/ai-solution-design/SKILL.md) | Use ao arquitetar aplicações com LLMs, RAG, embeddings, prompts, ferramentas e agentes de IA conforme custo do erro; não para automação determinística low-code/RPA nem suítes de benchmark. |
| [`ai-evaluation`](skills/ai-evaluation/SKILL.md) | Projeta e executa avaliações de aplicações de IA, RAG e agentes para comparar qualidade, custo, latência, segurança e regressões. |
| [`ai-governance`](skills/ai-governance/SKILL.md) | Estrutura governança de IA para inventário, aprovação, supervisão, gestão de riscos e revisão contínua de casos de uso. |
| [`ai-agent-hardening`](skills/ai-agent-hardening/SKILL.md) | Revisa e reforça defensivamente os limites de confiança de agentes de IA, ferramentas MCP, conectores e pipelines RAG. |
| [`agent-skill-quality-engineer`](skills/agent-skill-quality-engineer/SKILL.md) | Use when designing, validating and refining Agent Skills or SKILL.md activation rules; not for general code review or web UI testing. |

</details>

<details>
<summary><b>Negócio, estratégia e projetos</b> · 7 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`business-opportunity-discovery`](skills/business-opportunity-discovery/SKILL.md) | Use ao investigar dores de clientes ou áreas, hipóteses, JTBD, entrevistas e testes baratos para validar se uma ideia merece piloto; não para calcular ROI nem desenhar fluxos AS-IS. |
| [`market-competitive-research`](skills/market-competitive-research/SKILL.md) | Use ao pesquisar mercado, concorrentes, substitutos, preços públicos, TAM/SAM/SOM, Porter e PESTEL com fontes datadas; não para conduzir cotações comerciais nem modelar margem interna. |
| [`business-model-design`](skills/business-model-design/SKILL.md) | Use ao desenhar modelos de negócio e operação, proposta de valor, precificação, canais, margem de contribuição e unit economics; não para pesquisa competitiva nem aprovações isoladas. |
| [`business-case-investment`](skills/business-case-investment/SKILL.md) | Use ao preparar ou revisar business cases, ROI, VPL, payback, CAPEX/OPEX e sensibilidade financeira para aprovar investimentos; não para gestão contínua de contratos nem execução de projetos. |
| [`project-initiation`](skills/project-initiation/SKILL.md) | Use ao redigir o termo de abertura (project charter), definir escopo, exclusões, patrocinador, matriz RACI/DACI e critérios de sucesso; não para cronogramas detalhados nem modelagem de ROI. |
| [`project-delivery-planning`](skills/project-delivery-planning/SKILL.md) | Use ao planejar e acompanhar entregas, cronogramas, caminho crítico, capacidade da equipe, frentes paralelas e riscos de execução; não para abertura inicial nem fila de chamados. |
| [`business-process-design`](skills/business-process-design/SKILL.md) | Use ao mapear e redesenhar fluxos operacionais (AS-IS/TO-BE), SIPOC, gargalos, retrabalho, controles, exceções e SOPs; não para implementar RPA/low-code nem gerir adoção cultural. |

</details>

<details>
<summary><b>Gestão estratégica, ITSM e automação corporativa</b> · 5 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`strategic-it-management`](skills/strategic-it-management/SKILL.md) | Use ao estruturar planejamento estratégico de TI, governança (COBIT/ITIL), portfólio Run/Grow/Transform, roadmaps tecnológicos, FinOps, modernização de legado e dívida técnica; não para cronogramas de entregas nem chamados diários. |
| [`it-service-management`](skills/it-service-management/SKILL.md) | Use ao estruturar operações de ITSM e service desk: triagem P1-P4, problemas/RCA, KEDB, mudanças CAB, catálogo de serviços, SLA/OLA, CMDB e ITAM; não para telemetria de APIs nem contenção forense cibernética. |
| [`vendor-contract-management`](skills/vendor-contract-management/SKILL.md) | Use ao conduzir RFI/RFP/RFQ, comparar propostas técnicas e comerciais, analisar TCO/lock-in, gerir SLAs, licenças, renovações e saída de fornecedores; não para parecer jurídico formal nem auditoria técnica de cibersegurança. |
| [`enterprise-automation-design`](skills/enterprise-automation-design/SKILL.md) | Use ao priorizar e arquitetar automações corporativas (Power Automate, Power Apps, Dataverse, SharePoint, n8n, RPA, webhooks, scripts ou OCR/IDP) com exceções, HITL e governança; não para apenas mapear fluxos humanos nem arquitetura pura de LLMs. |
| [`organizational-change-management`](skills/organizational-change-management/SKILL.md) | Use ao conduzir gestão de mudanças organizacionais internas (migração de ERP, reestruturação, cultura) com ADKAR, Kotter, patrocínio, diagnóstico de resistência, capacitação e sustentação 30-60-90d; não para lançamento externo de produtos nem janela técnica CAB. |

</details>

<details>
<summary><b>Liderança, comunicação executiva e decisão</b> · 3 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`team-leadership-management`](skills/team-leadership-management/SKILL.md) | Use ao liderar equipes e pessoas: liderança situacional, delegação, feedback SBI/Radical Candor, 1:1s, coaching GROW, PDI, matriz de habilidades, conflitos e sucessão; não para comunicados amplos à diretoria nem diagnóstico clínico. |
| [`executive-communication`](skills/executive-communication/SKILL.md) | Use ao redigir comunicações executivas e delicadas (diretoria, clientes, equipes): BLUF, Pirâmide, SCQA, más notícias, discordância, Q&A e escrita natural em português sem clichês de IA; não para layout de slides nem formatação Word/PDF. |
| [`negotiation-decision-support`](skills/negotiation-decision-support/SKILL.md) | Use ao preparar negociações (interesses, BATNA, ZOPA, concessões, impasses) ou decisões sob incerteza (reversibilidade Tipo 1/2, multicritério, vieses, red team steelman, pensamento sistêmico e decision log); não para redação de e-mails nem TCO de compras. |

</details>

<details>
<summary><b>Inteligência de negócio, documentos e produtividade</b> · 5 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`business-intelligence-analysis`](skills/business-intelligence-analysis/SKILL.md) | Use ao estruturar BI, KPIs/OKRs/BSC, estatística aplicada, diagnóstico de variação/mix-shift, reconciliação e modelagem dimensional/semântica (Power BI, DAX, SQL, Python); não para UI web de dashboards nem fórmulas de planilhas. |
| [`corporate-document-production`](skills/corporate-document-production/SKILL.md) | Use ao coautorar, formatar, revisar ou editar documentos corporativos (Word .docx, PDF, relatórios, pareceres, políticas, manuais, atas e propostas comerciais) com verificação visual; não para planilhas, slides nem e-mails curtos. |
| [`spreadsheet-analysis-engineering`](skills/spreadsheet-analysis-engineering/SKILL.md) | Use ao criar, estruturar ou auditar planilhas (Excel .xlsx/.xlsm, Google Sheets, CSV), orçamentos, conciliações, tabelas dinâmicas, Power Query e fórmulas com recálculo; não para modelos DAX em Power BI nem relatórios narrativos. |
| [`executive-presentation-design`](skills/executive-presentation-design/SKILL.md) | Use ao estruturar, desenhar ou revisar apresentações executivas, comerciais e de diretoria (PowerPoint .pptx, Google Slides, decks HTML) com títulos de ação, objetos nativos editáveis e QA visual; não para relatórios Word/PDF nem peças sociais. |
| [`professional-productivity-management`](skills/professional-productivity-management/SKILL.md) | Use ao organizar rotina semanal, preparação e síntese de reuniões, compromissos, triagem de pendências, arquivos e consolidação de conhecimento de múltiplas notas; não para cronogramas formais de projetos nem captura automática de e-mail. |

</details>

<details>
<summary><b>Aprendizagem, provas e pesquisa científica</b> · 4 skills</summary>

| Skill | Quando o agente usa |
| --- | --- |
| [`adaptive-learning-tutor`](skills/adaptive-learning-tutor/SKILL.md) | Use ao conduzir tutoria pedagógica individual, explicação progressiva, exemplos resolvidos, recuperação ativa, prática espaçada, diagnóstico de lacunas conceituais e autonomia de aprendizagem; não para cursos institucionais nem metas de banca. |
| [`exam-preparation`](skills/exam-preparation/SKILL.md) | Use ao preparar candidatos para concursos, certificações e exames: editais, retificações, syllabus, matriz programática, cronograma, engenharia de questões, simulados cronometrados e caderno de erros; não para mentoria conceitual aberta nem literatura científica. |
| [`instructional-design`](skills/instructional-design/SKILL.md) | Use ao estruturar cursos, trilhas formativas, aulas, treinamentos corporativos e materiais didáticos (Backward Design, ADDIE, Bloom, avaliação formativa/somativa, andragogia, acessibilidade e efetividade); não para tutoria individual em andamento nem engenharia de arquivos DOCX/PPTX. |
| [`academic-evidence-research`](skills/academic-evidence-research/SKILL.md) | Use ao formular perguntas de pesquisa, conduzir busca bibliográfica reproduzível, revisões narrativas ou sistemáticas, avaliar metodologia, vieses, validade, tamanho de efeito, causalidade e verificar DOIs/referências; não para pesquisa competitiva de mercado nem tutoria de provas. |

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
