# Cutting and finishing

Checked 2026-12-23.

## Which reason wins

Walter Murch weighs a cut by emotion (51%), story (23%), rhythm (10%), eye trace (7%), screen plane (5%) and space (4%). The figures are a way to rank, not a formula: give up continuity before you give up feeling.

| Cut | Works because | Fails when |
| --- | --- | --- |
| On action | the eye follows the movement across | the movement restarts in the new shot |
| Match (pose, shape, direction) | one thing continues while the world changes | the match is a few percent off in size or place |
| On a look | we want to see what they see | the answer comes too late |
| On sound | the ear has already moved | every cut does it |
| Jump | time is openly missing | it looks like a mistake made once |
| Hard, to contrast | quiet to loud, wide to close | there is no change of meaning |
| Dissolve | time or thought passes | it hides a join nobody solved |

A shot is over once it has been understood. A wide needs longer than a close; the first view of a place longer than its return. Leave the last shot 1–2 s more than feels right.

## Short version, worked example

An 18 s animated film of a reader walking through three worlds became 9.6 s in 4:5. The page-turn transitions, about 1 s each, could not survive. The scene file lists every footstep, so each new shot begins on the same foot, at the instant it lands. The pose is identical on both sides, the walk never breaks, and the transitions are not missed. The last shot kept its full length because the ending is the idea. Sound starts 0.25 s ahead at the first join.

## Reframing

Choose the point that must stay, not the centre. Between 16:9 and 9:16 only about a third of the width survives: some shots have to be replaced, split in two, or set over a ground of their own. Do not follow the subject with a nervous frame; one eased move per shot at most. Enlarging beyond about 1.15× shows.

## Colour

1. **Neutralise:** white, black and exposure of each shot.
2. **Match:** compare neighbours side by side, skin and greys first.
3. **Local:** guide the eye, darken what competes.
4. **Look:** one treatment for the whole film. A LUT expects a particular input space; convert before it, never after.

Safe ffmpeg pieces: `eq` or `curves` for a trim, `colortemperature` for balance, `lut3d` for a look. For heavy moves work in `gbrpf32le`. HDR phone footage has to be tone-mapped to SDR first or it looks washed out.

## Key and composite

Order: garbage matte, outer matte, core, edge, spill. Join foreground and background by black level, then contrast, colour, light direction, blur, and grain last. Check the edge moving, at 1:1, over the final background. A perfect key with the wrong light direction still looks pasted.

## Captions in Portuguese

Up to 42 characters a line, two lines, about 17 characters a second for adults (Netflix style guide for Brazilian Portuguese). Break by sense: never between article and noun. Keep them clear of the interface of the target app, faces and burned-in text. Deliver the text file as well as the burned version.

## Export

1080p for the web: H.264 High, yuv420p, BT.709 tagged, 48 kHz audio, 8–16 Mbps, faststart. Rain and grain ask for far more bits than they are worth: set a ceiling (`--mbps`), then look at the darkest and busiest frames.

## Tools

`edit.py` covers trims, speed, reframing, dissolves, split edits, ducked music, captions and loudness. It is not for multicam, tracking, or long interviews: use the editor the user has. In the free edition of DaVinci Resolve, Python scripting moved to the paid edition as of version 21.1.
