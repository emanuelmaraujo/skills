# Interaction review matrix

Record trigger, intent, logical state, visual state, easing, duration, owner, interruption policy and reduced-motion equivalent. Keep source values and tokens discoverable. State whether rapid input reverses, replaces or queues an animation. Pick the simplest behavior that preserves the product contract.

| Scenario | Check |
| --- | --- |
| Open, close, then reopen before exit ends | Latest intent wins, or the documented queue resolves predictably. Verify focus, dismissibility, click targets and final semantic/visual state. |
| Switch route, resize or hide the tab mid-flight | No stale side effects, orphaned listeners or unexpected replay. Verify cleanup after repeated cycles. |
| Reduced motion on initial load or toggled during a session | Replace nonessential travel/scale with an equivalent outcome. Verify navigation, visibility, focus, and controls independently. |
| Dense list, touch or slower device | Use representative data and actual input conditions. Compare long tasks, layout/paint, frame stability and loading overhead on the same route and fixture. |
| Scroll or drag choreography | Confirm native scroll, keyboard alternative, interruptibility and targets under the applicable pointer modes. |
| Canvas on a high-density screen | The backing store must equal CSS size × `devicePixelRatio`, recomputed on resize, with drawing kept in logical units via `setTransform`. Compare `canvas.width` with the rendered width × DPR at DPR 2–3 and zoom a crop. A 1× store stretched by CSS looks soft even when the motion is correct. Two lab prototypes, SONDA and Bienal, shipped with this defect. |

Use CSS/WAAPI for bounded native interactions if supported. Use the project's approved engine for layout, orchestration or gestures when it simplifies the implementation and meets the budget. In audit mode, capture a trace and compare against the same task conditions before proposing engine changes. [Motion reduced-motion API](https://motion.dev/docs/react-use-reduced-motion) · [Animation performance reference](https://github.com/emilkowalski/skills/tree/main/skills/animation-performance)

## Product behavior as motion vocabulary

The Sulco film uses the motion of a disc leaving its sleeve. In an interactive product viewer, the same geometry may explain orientation or confirm a drag; map the movement to the viewer's input and current state. Verify interruption and reduced-motion behavior on the actual interactive surface. The campaign film demonstrates the motif, not those interaction properties. [Sulco frames](https://github.com/emanuelmaraujo/skills/blob/main/docs/examples/creative-limits/retail/quadros.png)
