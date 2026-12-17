# Test-first evidence patterns

## Database-first smoke

Antes de escrever uma correção descrita em um relatório de revisão, compare a revisão de referência com as migrations posteriores e os testes da base atual. Se a correção já estiver presente, execute um controle pelo caminho público com o critério original, inclusive os dados e comportamentos que devem ser preservados. Registre o controle verde na base e associe a migration existente. Reserve a evidência vermelho → verde para os comportamentos que ainda apresentam a falha.

Use the repository smoke, migration runner and disposable database. Confirm the baseline revision, migration state, real entry point, caller and fixtures. Run the smoke **before applying the migration** and record the intended assertion failure, such as an existing RPC leaving the wrong balance. When the migration itself introduces a public schema contract, an assertion that specifically names the expected schema or catalog property can be the red for that property. Connection failure, a stale function, missing unrelated schema or absent fixture is a setup error. Apply the change in the authorized disposable instance and rerun the same assertion with equivalent fixtures.

For a multi-RPC smoke, name each check and map it to its RPC dependencies before running the suite. Probe the required schemas and signatures at startup using the project’s read-only catalog or discovery helper. Where API exposure or caller access also needs verification, use the intended role and a safe read-only probe or an isolated synthetic fixture. Report a distinct `FAIL` with the missing RPC or unavailable signature for every affected check. Continue running independent checks and exit nonzero if any check fails. Treat an unrelated missing RPC or permission as a prerequisite failure, distinct from a business-rule red. A named assertion that an expected new RPC exists can serve as the schema-contract red.

## Browser, worker and simulator

Use a browser and instrumentation permitted by the repository. Prove browser origin/session and backend, worker and simulator readiness with synthetic fixtures and test-only destinations. Record the initial state, perform one real browser action with the intended role and correlate the resulting item across UI, queue or persisted state, worker and simulator using the same test ID. Wait for an observable terminal state with a bounded timeout, then assert both the user-visible result and the expected simulated effect and count. Check a retry when it is part of the contract. Logs or a screenshot alone do not prove the other links in the chain. Mark any unexercised link BLOCKED. Keep real printing, payments or messaging disconnected.

## Static regression

Use the existing lint or source-check runner for a rule such as “no application file uses the retired helper”. Declare the scanned paths, justified narrow exclusions and expected violation. Show a real violating file or a controlled violating fixture in the red and a permitted case that passes. Verify that the check traversed the intended files. This evidence proves a source invariant. Test runtime behavior separately when the change affects it.

## Encoding on Windows PowerShell 5.1

Legacy cmdlets and redirection have different defaults. Specify source encoding on reads and UTF-8 on writes. Use the project file editor or an explicit UTF-8 writer when the project requires no BOM, since `-Encoding UTF8` on Windows PowerShell 5.1 writes a BOM. Validate strict UTF-8 and known accented text on read-back. For a project with `supabase:check`, consider checking changed SQL, TOML and function sources for invalid UTF-8 and mojibake, with fixtures for accented text, corrupted text and the repository's BOM policy. Use narrow checks with actionable file/line output. [Microsoft PowerShell encoding reference](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_character_encoding?view=powershell-5.1)

## Fixture defaults and isolated environments

- Read the fixture's defaults before asserting a side effect. Shared fixtures often switch side effects off (printing, messages, fees); a test that expects one must switch it on for its own synthetic tenant, otherwise the red comes from the fixture and not from the rule.
- When a test harness only works under a flag (for example `CI=true`), find why the other mode fails before setting the flag; fix the harness when the cause is in it, and record the before/after run.
- On Windows, a port bind failure after Docker restarts may come from an excluded port range (`netsh interface ipv4 show excludedportrange protocol=tcp`). Pick a port base outside the ranges instead of stopping other stacks.

## Smokes and evidence from other branches

- In smokes against an API that may answer 200 with an error body, assert on the documented success field (for example `data.success` and the returned id), not on the HTTP status alone.
- To confirm another team's contract without touching its branch or worktree, read it with `git show <ref>:<path>`, or copy its test to a temporary folder in your own checkout, run it against your code and delete the copy. Record the exact ref you read.
- Never run a tool's status command unfiltered when it prints keys (for example `supabase status`); read only the field you need, such as the API URL.
