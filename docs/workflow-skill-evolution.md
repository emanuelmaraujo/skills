# Workflow leve de evolução das Agent Skills

**Objetivo:** melhorar as skills conforme forem usadas, aproveitando projetos de referência já conhecidos. Não consumir tokens de Claude, Codex ou ChatGPT automaticamente.

## Modo A — Radar GitHub Actions (automático e leve)

- Uma vez por semana, o GitHub Actions consulta **somente metadados** dos repositórios declarados em `upstreams.json`.
- A primeira execução cria uma issue única com a linha de base dos SHAs. Execuções futuras comparam os últimos commits: **só comentam quando há mudança**.
- O comentário contém links diretos para comparar versões externas. Ele **não analisa código com IA, não executa scripts externos, não copia skills e não abre PR de alteração automaticamente**.
- Sem instalações, APIs pagas, modelos de IA, cron em VPS, scripts locais ou uso de tokens de agentes. Usa runner padrão `ubuntu-latest`, Python stdlib e `gh` já disponível.
- `workflow_dispatch` permite disparar a consulta manualmente. Se não houver novidades, não cria comentários repetidos.
- Dependência: a configuração de Issues/Actions do repositório deve permitir `issues: write` ao token. A execução agendada ocorre na branch padrão após merge. GitHub Actions pode atrasar horários de cron.
- **Custos:** em repositório público, minutos dos runners padrão do GitHub Actions são gratuitos. Se o repositório ficar privado, passar a usar runners maiores, publicar artefatos em grande volume ou ativar serviços de terceiros, reavaliar cobrança antes de continuar.
- Registro de status: issue “Radar de skills — upstreams” e resumo das execuções do Actions.

## Modo B — Melhorar uma skill (manual, mediante feedback)

1. Identificar a skill e descrever **o resultado real** que falhou ou que poderia melhorar. Não exigir benchmark de todo o catálogo.
2. Abrir [issue de feedback](../issues/new/choose) com cenário, esperado e observado; se disponível, link para PR/execução.
3. Selecionar **1–3 fontes de referência** consolidadas, priorizando documentação e SKILL.md de autores conhecidos: Anthropic, OpenAI Plugins, Matt Pocock, Corey Haines, Vercel, etc. Consultar apenas os arquivos relevantes; evitar ler centenas de skills.
4. Comparar escopo, abordagem, exemplos, limites e licença. **Nunca copiar automaticamente** scripts, propagandas embutidas, tokens ou instruções inseguras de terceiros.
5. Criar branch e PR com o escopo do feedback. Quando o problema atravessar várias skills, edite o [guia compartilhado](quality-gates.md), sincronize os pacotes e ajuste os passos específicos afetados.
6. Executar só verificações estáticas leves locais/CI existentes. Quando você já estiver usando a skill com César/Claude/Codex, coletar feedback natural da execução; avaliações adicionais com IA apenas quando você pedir explicitamente.
7. Revisar o diff e fazer merge somente após autorização. Atualizar instalações globais de forma explícita, não por mudança automática silenciosa.

## Modo C — Comparação leve de novas estrelas do GitHub (zero tokens)

Quando você quiser revisar **apenas novos repositórios estrelados** que ainda não estão em `upstreams.json` (sem importar nada automaticamente e sem gastar tokens de IA):

```sh
gh api --paginate "user/starred?per_page=100" --jq '.[] | {name: .full_name, description, url: .html_url, stars: .stargazers_count}' \
  | python scripts/diff_starred_upstreams.py
```

- Também aceita `--input arquivo.jsonl`, `--fetch` (consulta `gh api` em modo somente leitura) e `--ignore-file` (um arquivo opcional com `owner/repo` já triados e descartados para não reaparecerem no diff).
- Saída: apenas a tabela enxuta de repositórios novos ordenados por relevância/estrelas. Decisões de licença, segurança e inclusão em `upstreams.json` continuam 100% manuais e por PR revisável.

## Prompt para Work ou César — executar apenas quando solicitado

> Analise a issue de feedback selecionada do repositório `emanuelmaraujo/skills`. Examine somente a skill afetada e até três implementações de referência bem mantidas. Preserve o propósito, melhore gatilho, instruções especializadas, exemplos, portabilidade e segurança; não faça análise geral do catálogo nem benchmarking com IA. Use branch isolada, validação estática barata e PR revisável. Não faça merge, deploy, instalações externas ou testes pagos. Se não houver feedback concreto, registre sugestões e não reescreva arquivos por reescrever.

## Diferença importante

O GitHub Actions **detecta novidades**. Melhorar o conteúdo exige julgamento humano ou uso pontual de um agente quando autorizado. Nenhum workflow gratuito de GitHub implica raciocínio de IA gratuito. O relatório aprofundado do ChatGPT é um processo separado e não é acionado por este GitHub Action.

## Prioridades de evolução e memória institucional

- **Prioridade atual:** elevar continuamente a excelência em **frontend premium, creative development, interface craft, UI/UX, design de produto, landing pages, dashboards/SaaS, experiência mobile, design engineering, motion design/Rive/microinterações, experiências interativas/3D/TSL/WebGPU, direção artística, criação de logos, identidades visuais como sistema e motion branding**, mantendo o acompanhamento contínuo de design gráfico, marketing, produção visual, backend e segurança.
- **O que investigar em auditorias futuras:** não limitar a busca a novas Agent Skills — observar também técnicas avançadas, repertórios visuais, estúdios reais (*Pentagram*, *DIA*, *Ordinary Folk*, *Studio Freight*, *Basement*, *Rauno Freiberg*), motores, bibliotecas, runtimes e ferramentas emergentes (áudio, vetor, motion, geração multimodal) guiados por [tool-intelligence.md](../skills/agent-skill-quality-engineer/references/tool-intelligence.md), além de referências consolidadas (*Make Interfaces Feel Better*, *Emil Kowalski*, *Impeccable*, *UI/UX Pro Max*, *Anthropic Frontend Design*, *AgentsORG Design Engineering*, *OpenAI Frontend App Builder*, *GSAP*, *Motion*, *Rive*, *Three.js/TSL* e `kaankiziltug/logo-design-skill`).
- **Evitar regressões já diagnosticadas:** antes de editar ou criar uma skill, consulte os aprendizados consolidados em [skill-intelligence-principles.md](../skills/agent-skill-quality-engineer/references/skill-intelligence-principles.md), [creative-excellence-v4-review.md](creative-excellence-v4-review.md), [aesthetic-intelligence-v3-review.md](aesthetic-intelligence-v3-review.md), [frontend-intelligence-review.md](frontend-intelligence-review.md) e [creative-direction-review.md](creative-direction-review.md) — especialmente não reintroduzir rituais de auditoria antes da concepção criativa, não transformar repertório contextual em proibição ou fórmula estética universal, respeitar a economia de contexto, divergir antes de convergir e validar mudanças relevantes pelo resultado real renderizado.
