# MCP profiles per task (experimental)

Status: experimental, measured on 2026-12-07 with `claude -p "/context"` (local, no model call). Nothing here changes global configuration; every profile is a per-run flag.

## Why profiles and not a router

Claude Code already defers MCP schemas through Tool Search: in a full session about 540k–760k tokens of schemas stay out of context and the starting context is 37k–43k. Most of the waste comes from the system tool list and the MCP instructions, not the schemas. Every mechanism needed is native, so no router is added.

## Profiles

| Task | Claude Code | Starting context | Notes |
| --- | --- | --- | --- |
| Engineering, review, security audit | `--strict-mcp-config` (no `--mcp-config`): no MCP servers | 12.0k with `--agent`, about 20k without | The agents' `tools:` front matter narrows further. Audit runs cost US$ 0.34–0.49 against 0.78–0.99 with everything loaded (n=2, see the cycle 3 evidence) |
| Narrow tool list | `--tools "Read,Grep,Glob,Skill,ToolSearch"` | 19.2k with MCP kept | **Always keep `ToolSearch`** when MCP is on. Without it the same flag loaded every schema at once: 725.6k |
| Creative and visual production | Default session; turn on Adobe, Figma or Canva connectors in the app for that session | 37k–43k | Schemas load only when a tool is searched |
| Operations (deploy, database) | Default session; Vercel or Supabase connectors on for that session | 37k–43k | Vercel alone is 302 tools and about 232k of deferred schema |
| Project-only skills (eval isolation) | `--setting-sources project,local` | — | Excludes personal skills and user settings; used for the security-audit variant |

## Other runners

- **Codex:** 2 MCP servers are configured. Disable one per run with `-c mcp_servers.<name>.enabled=false`, or keep a `--profile`.
- **Antigravity:** no MCP servers are configured, so there is nothing to scope.

## Not done

- No profile file or setting was added to user or project configuration.
- The connectors in the app are toggled by a person per session. No script controls them.
- Cost was compared only on the audit tasks. The creative and operations profiles have context measurements only.
