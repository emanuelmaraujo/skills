# Engineering family

For skills whose result is running software, configuration or a pipeline.

<!-- part:start -->
   Confirm documented commands in the project scripts/manifests, Makefile or CI. Record a **Project commands** field with exact commands, working directory and source. Mark a missing command as unavailable and describe any permitted substitute. Consult manifests, lockfiles, CI, installed tools, test helpers and local fixtures as relevant.
   A ban on one tool, such as Playwright, still leaves the project runner, native APIs, an existing browser through DevTools/CDP or a manual run.
<!-- part:ground -->
## Confirm the environment before counting evidence

- Pin the revision, working directory and actual environment. Check that the app points to the intended database or local copy, expected migrations/configuration are in effect and the required fixtures, role, worker or simulator are ready. Confirm readiness through a representative read or request using the real path. A running process or generic health check alone does not establish readiness.
- Record the relevant baseline conditions, such as browser origin, viewport and input mode, or tenant state and clean fixture and limiter state. After restart, fixture changes or reset, recheck prerequisites. Classify setup failures separately and repeat the check before claiming a red, regression or measurement. Mark required evidence BLOCKED when the environment remains unavailable.
- Name each persisted verification log with the work item ID and check, such as `T-139-browser-01.log`. When no ID exists, use the branch or a stable task slug. Add a run suffix to preserve earlier evidence and keep logs free of credentials and personal data.
<!-- part:handoff -->
For backend, include invariants and observed persistent state. For security, preserve scope, provenance and the status of independent review. For frontend, identify route, role, fixture and capture conditions.
<!-- part:observe -->
3. **Observe through the real path**, as the user or the calling system would:

   | Area | Observe | Typical false pass |
   | --- | --- | --- |
   | Business feature, API, worker | Run the business flow end to end through the public entry point with realistic fixtures and roles. Check the persisted state and the neighbours it touches (events, webhooks, jobs, other tenants, retries). | It compiles and its unit tests pass, but the rule breaks in the integration: duplicated effect, missing reversal, wrong tenant. |
   | Visible or interactive change | Render at the project's viewports and at DPR 2–3, with real pointer, touch and keyboard events. The craft verdict belongs to `frontend-visual-qa`. | It works with `element.click()` but not with touch, focus or interruption. |
   | Content shared between projects | Pin the source revision and compare content hashes. | A copy drifts silently from its source. |
   | Configuration, pipeline, infrastructure | Read the effective setting from the running target or the pipeline's own log, then try the case the setting should refuse. | The file is correct but another layer overrides it. |
   | Security | The affected trust boundaries, through inspection or authorized verification, including the denied case. | Only the allowed path was exercised. |
   | Accessibility, when there is an interface | Keyboard, focus, names, contrast and motion, plus assistive technology when available. | The automated checker is green and the flow cannot be finished by keyboard. |
   | Privacy | The affected data flows, including logs, caches, queues and third parties, and what remains after a deletion. | An undisclosed flow, or a copy that survives. |
   | Performance | Comparable measurements with conditions, separating lab and field data. | A lab score is offered as user evidence. |

   Observers are usually the test runner, an HTTP or database client, browser automation and the pipeline log.
<!-- part:depth -->
   | Depth | When | What runs |
   | --- | --- | --- |
   | **Quick** | A small, local change with one obvious failure mode. | One observation per criterion: a command or a request. |
   | **Standard** | A feature or fix someone will use. The default. | The real path with the project's roles, the neighbours it touches, and the failing case before and after. |
   | **Deep** | Before release, money, auth, tenants or data, migrations, a regression that came back, or when a standard pass found a blocker. | Retries, concurrency, edge data, rollback and a second look by someone who did not build it. |
