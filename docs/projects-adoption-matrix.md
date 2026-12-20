# Matriz de Adoção nos Projetos em `D:\Dev` e Estratégia Segura de Rollout (V3.1)

Diagnóstico somente leitura dos projetos primários em `D:\Dev` (realizado em 2026-12-20; **nenhum arquivo desses repositórios foi modificado**), comparando a configuração atual de `.claude/skills-focus.json` com a recomendação V3.1 para maximizar precisão de ativação, evitar estouro do orçamento de contexto e eliminar conflitos com plugins.

> **Nota sobre worktrees e backups:** pastas transitórias (`pdv-saas-*`, `Prumo-*`, `tilinto-*`, `skills-*`, `*_backups`) foram excluídas da tabela principal; aplique a mesma configuração do projeto-pai apenas quando abrir um worktree para trabalho prolongado.

---

## 1. Matriz de Recomendações por Projeto (`D:\Dev`)

| Projeto | Stack / Finalidade Observada | Foco Atual (`.claude/skills-focus.json`) | Perfis Recomendados V3.1 (+ `core`) | Workflows Principais | Plugins / Conflitos a Atenuar | Ação Recomendada |
| --- | --- | --- | --- | --- | --- | --- |
| **`learning-os-web`** | Next.js + React + Tailwind + Drizzle + Vitest (app educacional web) | `['education', 'web']` (59 name-only) | `web` + `education` (+ `--suppress-plugin-overlaps`) | `web-product` (`product`/`learn`), `backend-change` (`standard`) | `react-best-practices`, `a11y-debugging`, `web-perf`, `verification` | Reaplicar `focus` V3.1 (inclui `product-art-direction` no perfil `web` e atenua plugins conflitantes) + hooks opt-in em `.claude/settings.local.json` / `.agents/hooks.json` |
| **`learning-os`** | Workspace/vault educacional sem frontend (`AGENTS.md`, `CLAUDE.md`) | *Não configurado* (91 descritas = 21.1k chars!) | `education` (~6.021 chars) | `learning-program` (`multi-goal`) | Baixo | Aplicar `focus --profile education` para sair de 21.1k para ~6.0k chars |
| **`pdv`** / **`pdv-saas`** (Tilinto) | Next.js + React + Tailwind + Supabase + Vitest (PDV SaaS + mobile POS) | `['engineering', 'web']` (47 name-only) | `web` + `engineering` (+ `--suppress-plugin-overlaps`) | `web-product` (`product`/`operate` mobile-pos), `backend-change` (`high-risk` para pagamentos/RLS/migrações) | `react-best-practices`, `web-perf`, `a11y-debugging`, `verification`, `client-side-security` | Manter perfis + ativar `--suppress-plugin-overlaps` e hooks de workflow para fluxos críticos de caixa/PIX/RLS |
| **`Torvya`** | Next.js + React + Supabase + Vitest | `['business', 'creative', 'engineering', 'web']` (**4 perfis! Só 24 name-only — acima do orçamento!**) | `web` + `engineering` (reduzir de 4 para 2 perfis!) | `web-product` (`product`/`operate`), `backend-change` (`high-risk`) | `react-best-practices`, `web-perf`, `verification` | **Prioridade alta:** enxugar de 4 para 2 perfis (`web` + `engineering`); `product-art-direction` agora já vem no perfil `web` |
| **`Prumo`** | Python (`pyproject.toml`, `Dockerfile`) + catalog/enrich/site | `['business', 'creative', 'engineering']` (3 perfis, 40 name-only) | `engineering` + `business` (ou `engineering` + `web` no worktree `Prumo-site`) | `backend-change` (`standard`/`high-risk`), `research-and-decision` | `ai-sdk` / `build-agents` (se usar IA) | Enxugar `creative` do backend principal e manter `web` apenas no worktree de site |
| **`portifolio`** | Next.js + React + Tailwind + Three.js (`portifolio`) | `['creative', 'web']` (46 name-only) | `web` + `creative` (ou só `web` quando focado em código) | `web-product` (`flagship`/`experience` + `portfolio` rubric) | `web-perf`, `react-best-practices`, `verification` | Manter perfis + `--suppress-plugin-overlaps` + `visual-critic` em entregas flagship |
| **`market-evidence-desk`** | Python (`requirements.txt`), pesquisa/evidências de mercado | *Não configurado* (21.1k chars!) | `engineering` + `business` (ou `executive`) | `research-and-decision` (`high-stakes`), `backend-change` (`standard`) | Baixo | Aplicar `focus --profile engineering --profile business` |
| **`Promos`** / **`Projeto-akcit`** | Python (`pyproject.toml` / `requirements.txt`) | `['engineering']` (63 name-only, ~6.6k chars) | `engineering` | `backend-change` (`standard`) | Baixo | Já bem calibrado; opcional adicionar hooks de descoberta adaptativa |
| **`justgo-plataform`** / **`ranking_lol`** | Aplicações web/backend diversas | `['business', 'engineering']` / `['engineering', 'web']` | Manter conforme foco ativo | `backend-change` / `web-product` (`standard`) | `web-perf` | Opcional: reaplicar com `--suppress-plugin-overlaps` |
| **`site casamento`** | Site estático (`index.html`) | *Não configurado* | `web` (~7.010 chars) | `web-product` (`standard`/`persuade`) | `web-perf` | Aplicar `focus --profile web` se houver novas edições |
| **`skills`** (`D:\Dev\skills`) | Biblioteca canônica de skills, agentes e evals | *Não configurado* | `engineering` (inclui `ai` + `agent-skill-quality-engineer`, ~6.669 chars) | `backend-change` (`standard`) + `learnings.py` | Nenhum | Aplicar `focus --profile engineering` neste repositório |
| **`emanuelmaraujo`** / **`Manelrx`** | Perfis/conteúdo pessoal | `['creative', 'productivity']` (55 name-only) | `creative` + `productivity` | `research-and-decision` (`standard`) | Baixo | Já bem calibrado |

---

## 2. Estratégia Segura de Instalação, Atualização e Rollback

Nenhuma etapa altera plugins globais nem sobrescreve configurações particulares do operador.

### Fase A — Pré-checagem (somente leitura)
```powershell
# 1. Conferir integridade da biblioteca e dos 5 workflows antes de qualquer update
python D:\Dev\skills\scripts\validate_skills.py
python D:\Dev\skills\scripts\workflows.py validate
python D:\Dev\skills\scripts\agents.py check
python D:\Dev\skills\scripts\skills.py doctor --probe --project "D:\Dev\<projeto>"
```

### Fase B — Instalação/Atualização Segura (com `--dry-run` obrigatório antes)
```powershell
# 1. Skills (junctions/manifesto: nunca toca pastas reais ou links de terceiros)
python D:\Dev\skills\scripts\skills.py install --dry-run
python D:\Dev\skills\scripts\skills.py install

# 2. Agentes (5 revisores independentes workflow-authorized; 16 explicit-only)
python D:\Dev\skills\scripts\agents.py install --dry-run
python D:\Dev\skills\scripts\agents.py install
# (Para manter 100% nominal em todos os 21 agentes: acrescente `--policy explicit`)

# 3. Foco local por projeto (Claude Code — preserva entradas manuais pré-existentes)
python D:\Dev\skills\scripts\skills.py focus --profile web --profile engineering --suppress-plugin-overlaps --project "D:\Dev\Torvya" --dry-run
python D:\Dev\skills\scripts\skills.py focus --profile web --profile engineering --suppress-plugin-overlaps --project "D:\Dev\Torvya"
```

### Fase C — Ativação Opt-in de Descoberta Adaptativa & Portões por Plataforma
- **Claude Code:** mesclar o JSON de `python D:\Dev\skills\scripts\workflows.py hook-template --platform claude` em `.claude/settings.local.json` (git-ignored).
- **Antigravity:** salvar `python D:\Dev\skills\scripts\workflows.py hook-template --platform antigravity` em `.agents/hooks.json` do projeto.
- **Codex:** salvar `python D:\Dev\skills\scripts\workflows.py hook-template --platform codex` em `.codex/hooks.json` (com `[features] hooks = true` e aprovação do hash de confiança) — mantendo `omit_skill_descriptions = true` para economizar ~27,7k chars/turno (`37.141 - 9.459 = 27.682` chars observados no prompt completo com 127 skills) enquanto injeta sob demanda as 4 skills mais relevantes com descrição completa.

### Fase D — Rollback Completo e Sem Perda de Dados Particulares
- **Desfazer foco de um projeto:** `python D:\Dev\skills\scripts\skills.py focus --clear --project "D:\Dev\<projeto>"` — remove **apenas** as entradas registradas em `.claude/skills-focus.json` (incluindo `written_plugin_overrides`), restaurando exatamente qualquer override manual anterior.
- **Reverter agentes para modo nominal estrito:** `python D:\Dev\skills\scripts\agents.py install --policy explicit`.
- **Reverter código da biblioteca:** `git checkout main` e `python D:\Dev\skills\scripts\skills.py install` (reaponta os links gerenciados instantaneamente).
- **Remover hooks opt-in:** apagar o bloco `hooks` de `.claude/settings.local.json`, ou remover `.agents/hooks.json` / `.codex/hooks.json`.
