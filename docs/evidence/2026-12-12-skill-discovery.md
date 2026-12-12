# Skill discovery, selection and listing cost

Date: 2026-12-12. Follows [PR #38](https://github.com/emanuelmaraujo/skills/pull/38), which found that descriptions are cut short in the listing and that Antigravity showed the five longest by name only. Reference machine: Windows 11, Claude Code 2.1.317.

## How each agent discovers skills

| Agent | Official (docs, 2026-12-12) | Local configuration | Observed |
| --- | --- | --- | --- |
| Claude Code | The listing gets 1% of the context window (`skillListingBudgetFraction`). Over that budget, the least-used skills lose their descriptions first and names always stay. `skillOverrides` sets each skill to `on`, `name-only`, `user-invocable-only` or `off`, in user, project or local settings. | 84 library links in `~/.claude/skills`, plus one foreign folder (`synced`). | Descriptions cut at about 60 characters in a live session. The installed build has the `skillOverrides` schema and weighs use by count with a 7-day half-life. |
| Codex | 2% of the context window, or 8,000 characters if unknown. Descriptions are shortened first, then skills are dropped. `skills.max_context_tokens` (up to 10,000) and `[[skills.config]] enabled = false` in `~/.codex/config.toml`. Duplicate names are not merged. | `~/.agents/skills` holds 108 entries: these 84 links plus 24 Cloudflare plugin skills as real folders. Bundled system skills live in `~/.codex/skills/.system`. | All 108 listed by name and path only (PR #38). No name is duplicated, so none of the 108 is a copy of a library skill. `web-perf` (Cloudflare) overlaps `web-performance-engineer` in purpose; it is not this library's, so it was left alone. |
| Gemini CLI | Precedence is workspace over user over extension over built-in. `/skills disable NAME --scope workspace`. Listing budget not documented. | Not installed: BLOCKED. | — |
| Antigravity | 20,000 tokens shared with subagents, workflows and MCP tools. The largest entries become name-only first. No per-workspace disable is documented. | Manifest entry in `~/.gemini/config/skills.json`. | 79 of 84 listed with descriptions; the missing five were the five descriptions over 295 characters (PR #38). |

## What changed

1. **Descriptions lead with the job.** 83 descriptions were rewritten so the first ~60 characters name the domain and its key nouns, followed by when to use the skill and what it is not for. `backend-service-engineering` was left out because another session has uncommitted edits to that file. Before, 57 descriptions opened with "Use when / Use ao / Use to"; now none do. The longest description went from 472 to 269 characters, so none is above the 295-character Antigravity threshold.
2. **Per-project focus with a core.** The new `skills.py focus --profile P` reuses the `library.json` profiles plus a new `core` profile. It writes Claude Code's documented `skillOverrides: name-only` into the project's `.claude/settings.local.json` for every library skill outside those profiles. Those skills are still listed by name and can still be called. It records the entries it wrote in `.claude/skills-focus.json` and changes only those. Every value that was already there is left as it was, including `on` and `name-only`. Rerunning is idempotent. `focus --clear` restores the file exactly, deleting it if `focus` created it. It refuses the home directory, so user-level settings are never written. No new skill, agent, MCP server or dependency was added.
3. **A deterministic measure for truncation.** `skills.py route-check [--head N]` scores the offline router on `evals/activation.json`. It can use the full descriptions or only their first N characters. `lint-activation` now flags descriptions that open with "Use …".
4. **Review depth.** The shared quality gates now have a quick, standard and deep ladder chosen by risk. `frontend-visual-qa` and `visual-delivery-qa` start by picking a depth, and every depth that judges craft judges it on full-resolution crops.

## Results

Deterministic, run on this branch and on `origin/main`:

| Measure | Before | After |
| --- | --- | --- |
| Listing, whole library | 19,346 chars | 19,095 chars |
| Listing with `focus` (profile + core) | — | 5,542 (education) to 7,570 (executive) chars, 15–25 skills described |
| Longest description / over 295 chars | 472 / 5 | 269 / 0 |
| Router, full descriptions: expected skill first / in top 3 (43 cases) | 30 / 36 | 31 / 36 |
| Router, first 60 chars only | 23 / 30 | 27 / 37 |
| Router, first 120 chars only | 27 / 36 | 31 / 37 |
| Confusable pairs ≥ 0.30 | 7 (4 without a boundary) | 3, all pairs that name each other and existed before |

The router is a lexical proxy, not an agent. The cases that moved down stayed in the top 3, except `sel-static-qa` at 120 characters (it is still in the top 3 with full descriptions and with 60 characters).

Real agents (Claude, n=1 per row: observations, not rates):

| Check | Model | Result | Cost |
| --- | --- | --- | --- |
| `focus --profile web`: does the listing honor it? | Haiku | `premium-landing-builder` showed its description; `exam-preparation` was name-only. | $0.01 |
| Skill outside the focus still chosen on demand (`sel-exam-prep` in a web-focused project) | Sonnet | `exam-preparation` loaded. | $0.25 |
| New descriptions, isolated project (`--setting-sources project,local`), 6 activation cases | Sonnet | Correct: `sel-scroll-check` → `frontend-visual-qa`; `sel-static-qa` and `sel-can-i-post` → `visual-delivery-qa`; `sel-posts-not-reaching` → `social-campaign-planning`. `near-rename` loaded nothing, as expected. **Miss:** `sel-reel-script` wrote the script directly without loading `social-content-production`. No earlier agent run of that case exists to compare with. | $1.53 |

Agent spend this cycle: $1.79 for 8 runs.

## Per-project focus on the other agents

Checked on 2026-12-12 with Codex CLI 0.177.1 through `codex debug prompt-input`. This renders the model's prompt without calling the model, so it cost nothing.

| Agent | What was tried | Result | Decision |
| --- | --- | --- | --- |
| Codex | Baseline listing in an empty folder. | 120 skills, all by name and path, no descriptions, 8,926 characters. The descriptions never reach the model here, so the skill **name** is the only trigger. | — |
| Codex | `-c skills.max_context_tokens=10000`. | No change (still 0 descriptions). | Not recommended until it is shown to work. |
| Codex | `-c 'skills.config=[{name="exam-preparation",enabled=false}]'` (user level). | The skill disappeared from the listing (119). | Works, but it removes access instead of keeping the name, so it does not fit "focus without losing the library". Not automated. |
| Codex | `[[skills.config]]` in a project `.codex/config.toml`, with the folder trusted through `-c projects.…trust_level`. | Not honored (still 120). Project-level skill config is not documented either. | Not automated. |
| Antigravity | — | No per-workspace disable or name-only switch is documented. Eviction is by size, so the shorter descriptions are the lever. | Documented only. |
| Gemini CLI | — | `/skills disable --scope workspace` is documented, but it is interactive, it removes access, and the CLI is not installed here. | Documented only. |

So `focus` stays Claude Code only. On the other agents, the whole library stays installed. On Codex, the skill names carry the selection.

## Open items

- `backend-service-engineering`: its description was not rewritten, because another session has uncommitted edits to that file. Apply the same "lead with the job" pattern once that work lands.
- Reels activation: `sel-reel-script` wrote the script without loading `social-content-production` (n=1). Check it again before changing the description; a short script may simply not need the skill.
- Cross-platform runs: activation on Codex and Antigravity agents (SKIP this cycle), Gemini CLI (BLOCKED, not installed).
- Codex: `skills.max_context_tokens` had no visible effect in `debug prompt-input`, and project-level `[[skills.config]]` was not honored. Recheck on a later Codex release.

## Not run

- Codex, Antigravity and Gemini CLI agent runs: SKIP for Codex and Antigravity (structural changes only: shorter descriptions and no new paths), BLOCKED for Gemini CLI (not installed). The `focus` command writes only Claude Code settings; for the others the documented knobs are listed in the [skill lifecycle](../skill-lifecycle.md) and not automated.
- The full activation suite on agents was not rerun. The deterministic router covers all 43 positive cases.
- `focus` was not measured over a long session, where Claude Code's usage weighting also decides which descriptions stay.
