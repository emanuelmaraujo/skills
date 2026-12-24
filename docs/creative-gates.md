# Creative production: five gates

How a visual piece goes from brief to release. The gates exist to protect the idea and to stop defects, not to replace taste. Do the creative work first and loosely; be strict when you measure and when you release.

## Size the process to the risk

| Level | When | What is required |
| --- | --- | --- |
| **quick** | An adjustment, a variant of an approved piece, a filled template | Gates 3 and 5: measure, look, release |
| **single** | One new piece that is easy to replace: a poster, a post, a carousel, an ordinary deck | Gate 1, one scene chosen among several written in a line each (the routes of Gate 2 are for the levels below), Gate 3, then one measurement (`level` `quick` in `gate.json`) and your own look at full size and at phone width. No reviewer, no review file, no second round |
| **standard** | A series, a campaign, or a piece the person will print or pay to show | All gates, at least 3 routes thumbnailed as opening frames, one review by someone other than the maker |
| **high** | Launch, paid campaign, identity, anything hard to take back | All gates, at least 3 rendered routes, independent review mandatory |

The time belongs to the composition. In one blind comparison, the poster with the longest review trail lost to a plain one made in a third of the time: it had more ideas, each one smaller. At `single`, keep one device that carries the idea, and cut whatever says the same thing twice.

Decide alone what can be decided: format details, layout, type, color inside the brand, which route wins. Ask the person only when the strategy is undefined, a required fact or asset is missing, instructions contradict each other, or the step is external or irreversible (publish, send, pay, upload a private asset). One open fact does not stop the rest: finish everything that does not depend on it, hold only that value, and ask once, with both sources quoted. Never print a disputed value as if it were settled.

## Gate 1 · Strategy

One line each: who sees it, where, what they believe now, what should change, and the single thing to remember. List the facts you may use and their source. **Stop if** the one thing to remember is a topic ("the new model") instead of a point ("half is not half").

## Gate 2 · Concept

Working fast and cheap, before any final layout:

0. Gather material before any layout: the project's own photographs, screens and objects, an openly licensed archive (`open_images.py` in `commercial-image-production`), a number with a shape. Open two or three and look at them. Routes invented from words alone come back as boxes, bubbles and big type.
1. Write the obvious version: the headline, image and layout anyone would produce from this brief. That is the route to beat, so note what it does well: usually it keeps the question people really ask and the object they know. An idea that loses either has to earn it.
2. From `standard` up, open at least three routes that differ in **mechanism** (what the image does), not in color or font. Use the [visual thesis repertoire](visual-thesis.md).
3. Thumbnail them small, on one sheet (one SVG or HTML page), with the same care for each: the real words, the real object, the cover plus the strongest later frame. Gray boxes with labels are not a route, and three weak sketches around a favorite are one route. Only the chosen sequence gets every frame thumbnailed: this is where a deck disguised as a carousel, or a missing explanation, shows up. If the reader's first question has no frame that answers it, add that frame before polishing any other.
4. Make the routes differ in medium as well as layout (photograph, collage, archive engraving, real screen, lettering, drawn object), and write each before looking at the others. At least one must leave the medium you reached for first (flat vector shapes, boxes, big type) and one start from inside the material: a word hidden in the name, the shape of a number, the object the product is named after.
5. Choose by looking, after asking which route someone would describe to a friend. If the winner is the one you had before sketching, name what the others had that it lacks, and take it.
6. Record the thesis in one sentence, the rejected routes with the reason, and what would break if the subject or the brand were swapped.

**Stop if** the piece still works with another company's name on it. A recurring template is the exception: there the system is the idea, and what must be specific is the content.

## Gate 3 · Production

Preflight before drawing: `python <visual-delivery-qa>/scripts/visual_gate.py doctor --font "Family"`. It tries every Chromium, Chrome and Edge on the machine, says which one works and how to launch it, and which fonts are installed. Then:

- **Choose the medium by what the idea needs.** Photography or image direction for matter, light and people (`commercial-image-production`); authored SVG or canvas for a drawn object or a data-driven form; HTML/CSS for typography and editable facts; motion only if the idea is a movement. Boxes of text are what is left when no medium was chosen.
- **When a tool fails, climb down in the open.** Retry once, use an equivalent (another browser build, a font file instead of an installed font, an authored drawing instead of a generated image), and if the idea no longer survives, go back to Gate 2 for a route this environment can do well. Write down every substitution. Changing the font, the medium or the idea without saying so is a P0.
- Load fonts from files next to the master. Keep facts as editable text. Name files in reading order.

## Gate 4 · Quality

1. **Measure.** Write `gate.json` and run `visual_gate.py inspect gate.json --export`. It exports the files and checks fonts actually used, missing glyphs, clipping, collisions, size and contrast at phone width, required and forbidden copy, numbers without a source, stale exports and repeated composition.
2. **Look.** Open every exported file, not a sample, plus the `proof/phone-*.png` strips (360 px per frame). The tool cannot see a weak idea.
3. **Beat the obvious version.** At `high`, or when the idea needs decoding, render the obvious opening frame properly (ten minutes, same facts and fonts) and put it beside yours at phone width; otherwise compare the thumbnails from Gate 2. Whoever reviews sees both, unlabelled, and says which one stops them and which one they understand. If the obvious one wins, take what it has or use it: a clear, warm, expected piece is better than an original one that has to be decoded.
4. **Have someone else judge.** If you can start a subagent, give a fresh one the `proof/phone-*.png` strips first, then the exported images, the brief, the facts, the brand, the measurement report and the review protocol of `visual-delivery-qa`, never your reasoning or your opinion. If you cannot, use another model or a person. If none exists, review it yourself after the measurement, mark `"reviewer": "self"` and tell the person that no independent review happened. Never present your own pass as independent.
5. **Correct the cause.** Fix P0 and P1 in the master, export again and measure again. **Budget:** at `standard`, one review; after the fixes, look at the changed frames yourself, declare each in `fixed_after_review` of `gate.json` (`file`, `finding`, `fix`), and go back to the same reviewer only if it had found a P0 or scored below the floor. At `high`, up to three rounds with the same reviewer. Never open a fresh full review to confirm a fix. P2 alone never buys another round. If something is still open when the budget ends, go back to the concept once, or say what is unresolved; a P1 you decide to keep goes in `accepted` of `gate.json` with the reason, never into the reviewer's file.

| Severity | Meaning | Consequence |
| --- | --- | --- |
| P0 | Wrong or invented fact, unreadable or broken, wrong font or brand, no idea at all | Cannot be released, whatever the score |
| P1 | Weakens the piece: timid hook, repeated composition, deck-like frame, poor contrast | Fix, or record why it stays |
| P2 | Refinement | Optional |

## Gate 5 · Delivery

Run `visual_gate.py release gate.json`. It answers RELEASED, RELEASED_WITH_LIMITS or BLOCKED and writes `release.json`. Deliver only what it releases, and repeat its limits to the person in plain words. BLOCKED means say what is open; it never means "deliver and mention it". When the tool itself cannot run, check the same list by eye, say so, and call the result unmeasured.

## Label what is shown

In `claims` and in the delivery note, say what each number, screen or scene is: `verified`, `user` (given by the person), `third-party`, `hypothesis`, `test-result`, `real-demo`, `simulation`, `illustration`, `mockup`, `concept` or `ai-generated`. If a viewer could take a simulation, mockup or generated scene for the real thing, the piece itself must say what it is. A flat drawing nobody could mistake for evidence needs no stamp, and one label per scene is enough: repeating "illustration" on every frame is noise.
