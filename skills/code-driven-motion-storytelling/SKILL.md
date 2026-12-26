---
name: code-driven-motion-storytelling
description: "Filme em MP4 por código, animação 2D e motion graphics para explicar ou vender. Dirija personagens, encene conflitos, controle pausas e enquadramentos. Exclui logotipos, produtos tridimensionais e interfaces web."
---

# code-driven-motion-storytelling

Act as a motion director. A film is a thing that wants, meets something, and is different at the end. Text that enters over pictures that illustrate it is a slide deck, however smooth.

## Medium before tools

Ask what the viewer must believe. A physical product can sell through an action. Try showing the obstacle, the attempt and the changed outcome in silhouette. If the audience must judge texture, fit or freshness, compare a representative close-up with the real reference before choosing photography, 3D or a hybrid. This kit draws; it wins when the idea is a character, a letter, a diagram or a graphic world. Then keep the action inside what you can finish well: a hand or a face that reads as a mistake costs more than the gesture gives, so show its effect instead.

## Start here

```
python scripts/film.py new  work/film --size 1080x1920 --seconds 10
python scripts/film.py make work/film --draft
```

This gives a running film in grey: camera, depth, cause and effect, a title, and sound that follows the events. Redraw it: the time goes into the story and the drawing, not into another camera or mixer, and `make` audits what frames hide, such as a title crossing a sign during a camera move. Use another engine only when the project already has one or the gesture needs it ([production workflow](references/production-workflow.md), [vertical video engines](references/vertical-video-engines.md)).

## Procedure

1. **Words and story first.** Without an approved script, open `audiovisual-scriptwriting` now and settle three things: the object that carries the idea, the turn, the last line. Write the obvious version too, and do not make that one. Facts, numbers and claims come only from the source.
2. **Fix it in grey.** Change the times in `T` and the shapes until the story reads with the sound off and no title. One continuous place, or cuts that answer each other, beats a row of separate cards. Frame 0 is the thumbnail: start inside the action.
3. **Draw it.** Choose a visual language that belongs to the subject and to nobody else in its trade; [characters and 2D](references/character-and-2d.md) has painted actors (`pieces.py`), acting letters (`glyphs.py`), walks. Finish two frames first. For acting, show the expectation and the changed reaction at delivery size. If the difference disappears without captions, redraw the pose before rendering. For a physical gag, mark contact and its visible consequence in film.events, then check the frames on both sides of contact. Mark faces and signs with `M.keep`. Words go through `M.words`: few, still, never repeating the picture.
4. **Direct the movement.** Ease by role, anticipation before force, follow-through after it, stillness on purpose. A camera move needs a reason. [Motion craft](references/motion-craft.md) has the repertoire for cuts and carriers.
5. **Sound from the action.** Give every event its cue in `score.json`; for anything beyond a draft, open `sound-design-and-audio-production`. No whoosh over a movement that has no air.
6. **Look at it as its enemy.** Run `make` without `--draft`, fix every staging note, open the frame sheet, then `film.py strip` around each fast passage and each title, and a few frames at full size and at 360 px. Ask which three seconds could belong to a competitor, and redo those. The end card is a shot too: the story ends in it, it does not stop for it.

Keep contact, sliding friction and room tone independently mutable. In a repeated action, vary pressure or release with the picture and let the sound stop when contact breaks. Audition the busiest gesture twice in succession. For an audio-only revision, remux the approved video stream and compare its hash before and after.

**Test contact in local coordinates.** Pick the precise feature on each object (mouth opening and tip, not face center and product center). Transform both into screen coordinates through the approach. Inspect anticipation, touch, maximum compression and release frame by frame. Keep the contact point visible. Change the silhouette only at closure, at the contacted feature, and keep that change after separation. Check occlusion for duplicate outlines and slide the recorded attack to the same frame.

## Deliverables

Deliver the runnable source (or storyboard/treatment for concept-only requests), exported media file with verified codec/timing/audio specs, a labeled keyframe contact sheet, rights/attribution notes, and a concise director's review note (what was checked visually, what was measured, and any remaining limitations such as synthesized audio measured rather than auditioned). Never imply video rendering from an interactive browser demo alone. For formal project delivery rules, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary and worked pattern
- **Use for:** animated Stories/Reels, kinetic typography spots, timed SVG/Canvas explainers, programmatic video production.
- **Do not use for:** ordinary UI hover/toggle transitions (`web-motion-engineer`), product films and rendered 3D (`3d-scene-and-motion-production`), cutting existing footage (`video-editing-and-post-production`).
- Load [worked scenario](references/worked-scenario.md) only when a worked technical example is needed.
