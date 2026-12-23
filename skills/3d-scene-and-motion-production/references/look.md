# Light, lens and material

Starting points from production practice and from this library's own pilots (2026-12). Change them with a reason.

## Lens

| Focal length (full frame) | Says | Use |
| --- | --- | --- |
| 24–35 mm | we are inside the place | rooms, workers, scale |
| 50 mm | neutral witness | tables, hands |
| 70–100 mm | dignity, compression | product, portrait of an object |
| 100 mm + close focus | intimacy with material | texture, liquid, detail |

Camera height is a statement: at the object's own height it becomes a character; from above it becomes a diagram. Focus on the edge that carries meaning. At table scale f/2.8–f/5.6 keeps the object whole; f/1.4 makes it look like a miniature. A set built in centimetres as units needs the f-number divided by 100. Focus on the face the lens sees, not on the object's centre.

## Light

- **Key** large and close for soft, small and far for hard. Give it a reason: window, lamp, furnace.
- **Rim** from behind, narrow, separates a dark object from a dark ground.
- **Fill** only where information is lost. If everything is visible, nothing is important.
- Mix temperatures on purpose: 3200 K practical against 6500 K window reads as evening.
- A window gobo (`studio.window_gobo`) tells hour and place more cheaply than modelling a room.
- Outdoors: `st.hdri(sc, sky, .1–1, turn, seen=(r, g, b))` lights with the sky file and shows the lens a flat colour, so a photographic sky does not fight the set. Add one sun or lamp that casts the shadow you want.

**Metal and glass are pictures of their surroundings.** They need a gradient to reflect: a long strip light for the highlight, a large dark card for the shape. In a frontal shot of a flat door, plate or sign, the thing reflected is the camera side of the room: place a dim, broad card there. Clear coat on a dark flat surface fogs it.

## Material

1. Value first: compare the base colour in grey with the neighbours.
   `scripts/cc0.py find|get` brings scanned materials, skies and models with their licence. Ready calls: `st.pbr("rock", folder, size, bump, tint, wet)` reads a Poly Haven or ambientCG folder and projects it on any shape (`wet=.8` darkens and shines it); `st.clay("skin", colour)` gives thumb prints and lumps; `st.model(gltf)` places a scan. Box projection turns normal maps the wrong way, so `pbr` uses the height map as bump.
2. Roughness breaks up at two scales, broad wear and fine grain. `vary` about 0.05–0.10; above that, metal turns to camouflage.
3. Bump small enough to be felt, not seen. Grain follows the length of wood.
4. Edges a little lighter or more worn than faces.
5. Thin liquids and drinks: absorption by depth, a meniscus at the wall, a highlight that breaks. A dial or label under glass disappears behind the sky's reflection: lower the glass IOR to about 1.14, as an anti-reflective coat does.

Exact brand colour in a product render needs a neutral view transform (Khronos PBR Neutral); AgX looks photographic and shifts saturated hues.

## Composition checks

- Thumbnail at 200 px: is the subject the first thing seen?
- Grey version: do subject and ground separate?
- Cover half the frame: does each half have a different job?
- Where the title will go, is the ground calm because of the light, rather than because a gradient was pasted on it?

## Signs that it is CG

Razor edges, equal spacing, everything in focus, everything lit, tiled noise, objects that hover, dust as an excuse. Remove one at a time and render again.
