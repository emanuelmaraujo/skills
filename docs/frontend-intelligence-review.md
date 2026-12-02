# Revisão de inteligência estética, frontend premium, UI/UX e design engineering

## 1. Encaminhamento cirúrgico das skills de design gráfico

Comparando a revisão V2 das 7 skills de produção visual com os aprendizados de `docs/examples/creative-limits` (*Côdea*, *Oficina Catraca* e *Sulco*), preservamos os ganhos comprovados de ambas as rodadas (separação entre fatos invioláveis e liberdade estética, retirada de `quality-gates.md` do topo, fluxo híbrido e crítica de diretor) e aplicamos ajustes cirúrgicos para eliminar traços prescritivos:
- **Storylines e filosofia visual:** tornados recursos de exploração para briefings abertos, nunca rituais obrigatórios em ajustes pontuais (`graphic-design-production`, `code-driven-motion-storytelling`).
- **Escalas tipográficas e tempos de motion:** recontextualizados como pontos de partida e heurísticas de calibração em vez de valores fixos (`creative-craft.md`, `motion-craft.md`).
- **Escolha de ferramentas e técnicas visuais:** removidas proibições genéricas (incluindo espaço explícito para geração nativa, extração de lettering, SVG procedural/PyMuPDF, Pillow/Sharp e movimentos ambientais motivados pelo assunto).

## 2. Diagnóstico das skills de frontend anteriores

A inspeção integral das 10 skills de frontend (`premium-landing-builder`, `premium-dashboard-builder`, `web-design-orchestrator`, `web-reference-researcher`, `design-system-architect`, `product-art-direction`, `web-motion-engineer`, `web-3d-experience-builder`, `frontend-visual-qa`, `web-conversion-ux`) e de `docs/quality-gates.md` revelou:
- **Enquadramento operacional no topo:** todas iniciavam exigindo `references/quality-gates.md`, direcionando o modelo para conformidade antes da direção artística.
- **Baixa densidade de conhecimento estético e experiencial (~31–39 linhas):** `premium-landing-builder` reduzia direção de arte a uma frase; `web-motion-engineer` cobria apenas performance defensiva sem coreografia, física de mola, gestos ou detalhes ópticos; `web-3d-experience-builder` resumia-se a checklist de viewer GLB e descarte; `frontend-visual-qa` verificava regressão técnica sem lente de crítica de design.
- **Regras contextuais aplicadas universalmente:** `quality-gates.md`, `design-system-architect` e `frontend-visual-qa` tratavam margens amplas ou larguras próximas a 1200 px em Full HD como defeito universal (excelente proteção para dashboards operacionais, porém inadequada para leitura editorial ou landings minimalistas); `premium-landing-builder` induzia "restrained motion" e limite arbitrário de 3 referências; `web-motion-engineer` impunha preferência automática por `transform`/`opacity`.

## 3. Síntese das referências externas analisadas

| Referência | Tipo e licença verificada | Inteligência aproveitada | O que foi deliberadamente evitado |
| --- | --- | --- | --- |
| **Anthropic `frontend-design`** | Agent Skill · Apache-2.0 | Direção centrada no assunto, calibração anti-default, ousadia concentrada e refinamento conciso | — |
| **`pbakaus/impeccable`** | Agent Skill · Apache-2.0 | **4 Modos de Superfície** (*Persuade / Operate / Read / Experience*), separação **Refinamento vs. Redesign**, crítica estruturada | CLI binário proprietário, hooks e cerimônia pesada |
| **`emilkowalski/skills`** | Agent Skills (20) · MIT | Framework de frequência de animação, coreografia (*Lead/Support/Decoration/Static*, *Together/Overlap/Sequence/Carry*, `popLayout`), curvas customizadas, detalhes ópticos (`scale(0.95)`, `:active 0.97`, origin), divisão **Track 1:1 vs. Release spring**, camada **mobile-native** | Exigência rígida de formato tabular único e dependência de uma biblioteca única |
| **`nextlevelbuilder/ui-ux-pro-max-skill`** | Agent Skill + CSVs · MIT | **3 Design Dials** (*variance / motion / density*), separação Master + Page Overrides, cobertura de gráficos e UX | Tratar catálogo fechado como única estética válida ou exigir CLI Python em todo ajuste |
| **`Leonxlnx/taste-skill` & `elayadesign/*`** | Agent Skills · MIT | Adequação visual ao tipo de negócio (foto real para negócios físicos; UI real para software), conversão específica sem jargão vazio | Regras dogmáticas de estilo (ex.: proibir itálico, limitar a 4 fontes fixas ou impor seção obrigatória) |
| **`openai/plugins` (`frontend-app-builder`)** | Agent Skill (sem licença raiz — referência de método) | Fluxo opcional de concepção visual/assets antes do código, disciplina de contêineres (sem *card-soup*), variação de ritmo entre seções e conferência visual no navegador | Tornar geração de imagens obrigatória em qualquer alteração de frontend |
| **`AgentsORG/design-engineering`** | Agent Skill · MIT | Dados empíricos de *AI-default tells* (separando tells reais como cards com ícone no topo de escolhas válidas como linhas finas ou mono) | — |
| **`greensock/gsap-skills` & `vercel-labs/agent-skills`** | Agent Skills · MIT / sem licença raiz | Padrões de timeline/ScrollTrigger e React View Transitions | Impor engine única |
| **Bibliotecas & Catálogos (`motion`, `three.js`, `react-three-fiber`, `drei`, `shadcn/ui`, `motion-primitives`, `magicui`, `react-bits`)** | Bibliotecas / Catálogos (MIT, exceto `react-bits` com licença customizada `NOASSERTION` e `GSAP` Standard License; `aceternity/aceternity-ui` 404 no GitHub) | Repertório de implementação (primitivas acessíveis restilizadas para a marca, padrões de microinteração, iluminação/PBR 3D com `Environment`/`ContactShadows`) | Deixar o catálogo ditar a identidade estética ou copiar código sem checar licença |

## 4. Arquitetura e alterações implementadas

Em vez de criar dezenas de novas skills fragmentadas, aprofundamos as **10 skills existentes** mantendo os `SKILL.md` enxutos (orientados a decisão) e disponibilizando repertório profundo via **progressive disclosure** em `references/`:

- **`docs/quality-gates.md` (propagado para os 65 pacotes):** preservou a exigência de escala proporcional e aproveitamento de Full HD (`1920×1080`) para dashboards e shells operacionais, distinguindo explicitamente margens generosas e medida de leitura (`~60–75ch`) intencionais em superfícies editoriais.
- **`web-design-orchestrator`:** introduziu classificação por **Modo de Superfície** (*Persuade / Operate / Read / Experience*), *Design Dials* e roteamento proporcional à complexidade.
- **`premium-landing-builder` + [landing-craft.md](../skills/premium-landing-builder/references/landing-craft.md):** foco em mundo visual grounded no negócio, quebra da fórmula fixa de seções, disciplina de contêineres, fluxo opcional conceito/híbrido e *tells* empíricos.
- **`premium-dashboard-builder` + [operational-craft.md](../skills/premium-dashboard-builder/references/operational-craft.md):** excelência operacional anti-*card-soup*, tabelas de alta precisão, visualização de dados, ergonomia Full HD + mobile nativo e preservação rigorosa de zero vs. ausente e RBAC.
- **`web-motion-engineer` + [motion-craft.md](../skills/web-motion-engineer/references/motion-craft.md):** framework de frequência, coreografia real (*Lead/Support/Decoration/Static* + *Together/Overlap/Sequence/Carry*), curvas customizadas e springs, física de gestos (*Track 1:1 vs. Release*), camada *mobile-native*, liberdade de técnica (`CSS`, `WAAPI`, `View Transitions`, `Motion`, `GSAP`, `SVG/clip-path`) e interrupção/reduced-motion.
- **`web-3d-experience-builder` + [scene-craft.md](../skills/web-3d-experience-builder/references/scene-craft.md):** direção artística 3D (lente/enquadramento, iluminação de estúdio HDRI/`Lightformer`, PBR, sombras de contato, shaders com propósito e continuidade Canvas↔DOM) preservando fallbacks e ciclo de vida.
- **`design-system-architect` + [system-craft.md](../skills/design-system-architect/references/system-craft.md):** tokens que carregam personalidade de marca, modos de densidade, tipografia de cromo/controles e estratégia *Reutilizar vs. Adaptar vs. Construir* para ecossistemas de componentes.
- **`web-reference-researcher` + [curation-lens.md](../skills/web-reference-researcher/references/curation-lens.md):** curadoria visual proporcional em 8 eixos (Awwwards, Godly, Siteinspire, Land-book, Lapa.ninja, Mobbin, Refero, Behance), sem teto arbitrário de 3 referências.
- **`frontend-visual-qa` + [aesthetic-critique.md](../skills/frontend-visual-qa/references/aesthetic-critique.md):** revisão em **duas lentes** (Crítica de Diretor de Arte com taxonomia de 8 categorias + QA Técnico/Funcional em rotas e estados reais).
- **`product-art-direction`, `web-conversion-ux` e `upstreams.json`:** alinhados aos Modos de Superfície, concepção opcional e 9 novos upstreams verificados (total: 71 entradas).

## 5. Validação prática e limitações

- **Experimentos Antes vs. Depois:** ver evidências visuais e apps executáveis em [docs/examples/frontend-intelligence-v2/README.md](examples/frontend-intelligence-v2/README.md).
- **Validação estrutural e de testes:** `scripts/validate_skills.py` (**65/65 pacotes, 0 erros**), `unittest` (**15/15 aprovados**) e `ffmpeg -v error -xerror` no `demo.mp4` do Caso 3 (**PASS**).
- **Limitações honestas:** os 3 experimentos têm amostra `n=1` por condição em HTML/CSS/JS autocontido (não um monorepo Next.js/React real em produção), o Caso 3D (`web-3d-experience-builder`) foi aprofundado conceitualmente sem construir um 4º experimento WebGL isolado nesta rodada, e sensações táteis/120 Hz mobile (delay de toque iOS Safari, rubber-banding físico) exigem validação final em smartphone real.
