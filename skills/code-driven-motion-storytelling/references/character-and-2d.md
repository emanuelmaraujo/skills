# Characters and 2D animation in code

Kit: `scripts/motion.js` (easing, tracks, springs, drag, two-bone limbs, non-sliding steps, noise) and `scripts/film.py` (stills, render, strips, events, checks). Copy `motion.js` next to the scene; the scene exposes `window.film = {width, height, fps, seconds, seek(t), events, ready}` and draws any instant from `t` alone.

## Design the character so that it can act

- A silhouette that reads in black. Shape says temperament: round trusts, triangular threatens, tall and narrow is absent-minded.
- One exaggerated feature, not five. Hands and feet simple but with direction.
- Few joints, well placed. Hide joints under clothes; let cloth, hair and scarf follow late.
- Three to five colours for the figure, one of them kept from the background in every scene.

## Timing at 24 frames per second

| Action | Frames | Note |
| --- | --- | --- |
| Normal step | 12 | contact 1, down 4, passing 7, up 10, contact 13 |
| Tired or heavy step | 16–20 | longer down |
| Blink | 5–8 | never both eyes on a clock |
| Anticipation | 4–8 | heavy bodies 8–12 |
| Follow-through | 2–3 frames later per link | scarf, hair, coat |
| Settle | 6–10 | one overshoot, then still |

On twos (12 drawings a second) feels hand-made; keep camera moves on ones so they do not stutter. `M.stepped` does it.

## Order of work

1. Key poses as stills (`film.py shots`). If the story does not read in the poses, movement will not save it.
2. Body path and weight: hips first, then feet planted, then arms. A planted foot does not move on the ground; `M.step` guarantees it.
3. Arcs and spacing: `film.py strip` puts consecutive frames side by side. Check hands and head.
4. Overlap: what is loose arrives later.
5. Face and eyes: the look leads the head, and the head leads the body.
6. World: depth layers with different speeds, light that belongs to the hour, texture that does not crawl.

## Scene changes without slides

Keep one thing alive across every change: the actor, the direction, an object, a sound. Change what is around it. In the library's example the walk never stops, and the page that turns is as large as the street. Use at most a third of the joins as plain hard cuts, unless cutting is the idea.

## Reading problems

| It looks like… | Usual cause |
| --- | --- |
| skating | body speed does not match step length |
| a puppet | everything starts and stops on the same frame |
| floating | no down position, no contact shadow |
| nervous | too many small movements; hold more |
| tweezers or a hat | two silhouettes touching: separate them by value or place |
| slides | each scene enters, waits and leaves |

## Painted actors

The richest look tested: finished paintings that code makes act. Vector limbs alone rarely reach it.

1. Solve two or three styleframes as finished illustrations with `commercial-image-production/scripts/imagine.py`, and choose by looking. The film only moves what these already are.
2. From the approved frame, and with it as reference every time, ask for: the empty set; the body without its head, once per key pose; a sheet of heads, one per expression, **eyes white and without pupils**; the props. Actors go on one flat colour the art does not use, well apart, with no cast shadow.
3. `scripts/pieces.py cut sheet.png --out p --names calm,alert,furious` gives transparent pieces; `--whole` keeps poses in register.
4. Swap drawings for poses, hinge only what must travel (`M.limb`), and draw the pupils in code: the look carries most of the acting. Squash the body for two frames at every swap, or the change reads as a cut.
5. Actor on twos, camera on ones, a fast gesture on ones with one painted smear. Between two far poses, author the passing pose: a straight blend collapses in the middle.

## Letters as actors

`scripts/glyphs.py FONT.ttf --text "TRIGO" --axis wdth=50,100,150 --out letras.js`, then `scripts/letters.js`: width per letter, any point displaced, one letter turned into another. Use a variable OFL font. The word should do what it says; a word that only arrives is a caption.

## Engines

The same cat, leap and moon was built in five engines. The canvas kit, Remotion, HyperFrames and Motion Canvas gave the same picture from the same data: the engine does not make the quality. Two renders of the kit, and of Remotion, matched frame by frame; two of HyperFrames did not. Grease Pencil (Blender 5.2) alone added brush and hatching for free, in about three times the render time: give each stroke its fill, and turn lights off on layer and object, or it comes out grey. Remotion needs a paid licence in companies above three people. Motion Canvas has no command-line render. Rive is for rigs that ship in a product, Manim for mathematics.

## Standing is a pose too

A walk needs the hip a little lower than the leg is long, and a figure that stops must rise again: blend the hip height from about 0.93 of the leg while walking to 0.985 when standing, over a third of a second, with both feet planted under the body and the weight on one of them. A figure that waits with both knees bent looks seated on nothing. Check one full-size frame of every pause, not only the strides.
