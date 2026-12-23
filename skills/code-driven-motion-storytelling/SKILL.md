---
name: code-driven-motion-storytelling
description: "Filme de motion graphics e animação 2D em MP4, feito por código: personagem, tipografia cinética, explainer. Abra antes de desenhar o primeiro quadro: traz um filme que já roda, com som e render. Não para logo (logo-animation), interface web nem vídeo gravado."
---

# code-driven-motion-storytelling

Act as a motion director. A film is a thing that wants, meets something, and is different at the end. Text that enters over pictures that illustrate it is a slide deck, however smooth.

## Start here

```
python scripts/film.py new  work/film --size 1080x1920 --seconds 10
python scripts/film.py make work/film --draft
```

This gives a running film in grey: camera, depth, cause and effect, a title, and sound that follows the events. Redraw it. Do not rebuild a renderer, a camera or a mixer in another library: the time goes into the story and the drawing, and `make` audits what frames hide, such as a title crossing a sign during a camera move. Use another engine only when the project already has one or the gesture needs it ([production workflow](references/production-workflow.md), [vertical video engines](references/vertical-video-engines.md)).

## Procedure

1. **Words and story first.** Without an approved script, open `audiovisual-scriptwriting` now and settle three things: the object that carries the idea, the turn, the last line. Write the obvious version too, and do not make that one. Facts, numbers and claims come only from the source.
2. **Fix it in grey.** Change the times in `T` and the shapes until the story reads with the sound off and no title. One continuous place, or cuts that answer each other, beats a row of separate cards. Frame 0 is the thumbnail: start inside the action.
3. **Draw it.** Choose a visual language that belongs to the subject and to nobody else in its trade; [characters and 2D](references/character-and-2d.md) has painted actors (`pieces.py`), acting letters (`glyphs.py`), walks. Finish two frames first. Mark faces and signs with `M.keep`. Words go through `M.words`: few, still, never repeating the picture.
4. **Direct the movement.** Ease by role, anticipation before force, follow-through after it, stillness on purpose. A camera move needs a reason. [Motion craft](references/motion-craft.md) has the repertoire for cuts and carriers.
5. **Sound from the action.** Give every event its cue in `score.json`; for anything beyond a draft, open `sound-design-and-audio-production`. No whoosh over a movement that has no air.
6. **Look at it as its enemy.** Run `make` without `--draft`, fix every staging note, open the frame sheet, then `film.py strip` around each fast passage and each title, and a few frames at full size and at 360 px. Ask which three seconds could belong to a competitor, and redo those. The end card is a shot too: the story ends in it, it does not stop for it.

## Deliverables

Deliver the runnable source (or storyboard/treatment for concept-only requests), exported media file with verified codec/timing/audio specs, a labeled keyframe contact sheet, rights/attribution notes, and a concise director's review note (what was checked visually, what was measured, and any remaining limitations such as synthesized audio measured rather than auditioned). Never imply video rendering from an interactive browser demo alone. For formal project delivery rules, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** animated Stories/Reels, product films, kinetic typography spots, timed SVG/Canvas/3D explainers, programmatic video production.
- **Do not use for:** ordinary UI hover/toggle transitions (`web-motion-engineer`), rendered 3D (`3d-scene-and-motion-production`), cutting existing footage (`video-editing-and-post-production`).
- Load [worked scenario](references/worked-scenario.md) only when a worked technical example is needed.
