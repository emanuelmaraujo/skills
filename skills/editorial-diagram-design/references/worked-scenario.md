# Worked Scenario — Editorial Architecture Delta Diagram

## Scenario

An engineering team asks for a visual explainer to attach to an RFC migrating synchronous checkout webhook processing to an idempotent queue-backed worker architecture. Their existing draft is a 19-node Mermaid flowchart with crossing arrows and unreadable tiny labels.

## Execution

1. **Challenge density & establish conclusion:**
   - Core takeaway placed at the top of the Explainer: *"Decoupling payment webhooks through an idempotent outbox cuts checkout p99 latency from 1.8s to 140ms while guaranteeing zero duplicate ledger charges."*
   - Pruned the 19-node draft down to **7 semantic nodes** by merging internal validation middleware into the API gateway and collapsing retry sub-steps into one annotated Worker boundary.
2. **Choose diagram grammar & inherit tokens:**
   - Selected an **Architecture Delta (Before → After)** two-band layout inside a self-contained HTML+SVG page using the host product's documentation tokens (crisp neutral paper ground, hairline borders, 1 semantic emerald accent for the new async path, muted rose dashed stroke for the retired blocking path).
3. **Author clean SVG geometry:**
   - Built a 2-column gutter grid (`viewBox="0 0 1080 540"`) with `<g class="edges">` before `<g class="nodes">`.
   - Routed all connectors orthogonally (`6px` elbow radii), fanned the 2 outgoing edges from the Queue cleanly at `1/3` and `2/3` height, and placed opaque ground-colored mask rects behind `"idempotency_key"`, `"202 Accepted"`, and `"DLQ > 3 retries"` edge labels.
   - Added `role="img"`, `<title>`, `<desc>`, an `overflow-x: auto` mobile container, and an optional zero-dependency interactive toggle highlighting *Happy Path* vs. *Retry/Failure Path* while keeping the full static diagram readable with JS disabled.
4. **Render-and-look QA:**
   - Captured `1440×900` desktop and `390×844` mobile screenshots in headless Chromium.
   - Spotted one edge label brushing the right border of the Payment Provider node; widened the gutter by `24px`, re-rendered, and confirmed zero collisions and clean readability at 100% scale.
