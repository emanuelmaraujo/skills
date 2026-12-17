# Visual family

For skills whose result is seen, watched or interacted with: pages, interfaces, brand, images, slides, documents, motion.

<!-- part:start -->
   Confirm documented commands in the project scripts/manifests, Makefile or CI. Record a **Project commands** field with exact commands, working directory and source. Mark a missing command as unavailable and describe any permitted substitute. Consult manifests, lockfiles, CI, installed tools, test helpers and local fixtures as relevant. For UI, check tokens, CSS breakpoints, supported devices and the approved design.
   A ban on one tool, such as Playwright, still leaves the project runner, native APIs, an existing browser through DevTools/CDP or a manual run.
<!-- part:ground -->
## Confirm the environment before counting evidence

- Pin the revision, working directory and actual environment. Check that the app points to the intended database or local copy, expected migrations/configuration are in effect and the required fixtures, role, worker or simulator are ready. Confirm readiness through a representative read or request using the real path. A running process or generic health check alone does not establish readiness.
- Record the relevant baseline conditions, such as browser origin, viewport and input mode, or tenant state and clean fixture and limiter state. After restart, fixture changes or reset, recheck prerequisites. Classify setup failures separately and repeat the check before claiming a red, regression or measurement. Mark required evidence BLOCKED when the environment remains unavailable.
- Name each persisted verification log with the work item ID and check, such as `T-139-browser-01.log`. When no ID exists, use the branch or a stable task slug. Add a run suffix to preserve earlier evidence and keep logs free of credentials and personal data.
<!-- part:handoff -->
For frontend, identify route, role, fixture and capture conditions. For brand and media, pass the approved master, its hash or version, and the rights already cleared.
<!-- part:observe -->
3. **Observe through the real path**, as the user or the calling system would:

   | Area | Observe | Typical false pass |
   | --- | --- | --- |
   | Rendered UI | Render at the project's viewports and at DPR 2–3. Zoom 1:1 crops of text, icons and canvases. | A 1× canvas or raster is stretched on HiDPI screens; text collides at one width. |
   | Interaction | Send real pointer, touch and keyboard events, for example through Playwright or CDP. | It works with `element.click()` but not with touch, focus or interruption. |
   | Motion, video, audio | Sample frames at every transition. Capture the running interface on a controlled clock. Measure loudness, peaks and silence. | Slideshow cuts, flashes, blank frames, a silent gap. |
   | Responsive layout | Use the project's viewport matrix and both sides of affected breakpoints. Otherwise test phone, tablet and desktop (1366×768, 1600×900, 1920×1080 when Full HD is supported) and record why. Operational shells use extra width for columns and panels; scale type and spacing cleanly. | An operational shell shrinks into a ~1200 px box at Full HD. (Generous margins and ~60–75ch measures on reading surfaces are deliberate, not defects.) |
   | Content shared between projects | Pin the source revision and compare content hashes. | A copy drifts silently from its source. |
   | Business action behind the screen | Run the flow through the real entry point with each role, including the denied one, and check the persisted state after a repeat. | The button is hidden but the server still accepts the request. |
   | Accessibility and performance | Keyboard, focus, names, contrast and motion, plus assistive technology when available. Comparable performance measurements, separating lab and field data. | A lab score is offered as user evidence. |
   | Page or slide document | Open the exported file and read every page at full size: overflow, orphan headings, fonts, numbers. | The source looks right and the export does not. |
   | Design, licensing, privacy | The approved baseline, feedback states, rights and affected data flows. | An unlicensed asset or an undisclosed data flow. |

   Observers are usually browser automation with device emulation, `ffprobe`/`ffmpeg`, an image diff and your own reading of full-resolution crops.
<!-- part:depth -->
   | Depth | When | What runs |
   | --- | --- | --- |
   | **Quick** | A small, local change with one obvious failure mode (copy, one style, one handler). | One observation per criterion: a command, a request or a 1:1 crop of the changed spot. |
   | **Standard** | A feature, a page or a deliverable someone will see or use. The default. | The real path at the project's viewports or roles, populated and empty states, and the craft read at full resolution. |
   | **Deep** | Before launch or publishing, money, auth, tenants or data, motion-heavy or scroll-driven work, a regression that came back, or when a standard pass found a blocker. | The full matrix: breakpoints, DPR 2–3, input modes, reduced motion, edge data, timing and a second look by someone who did not build it. |

   Cheaper never means a thinner aesthetic verdict: a contact sheet, thumbnail or summary can choose where to look, but craft is judged on full-resolution crops at every depth that judges craft.
