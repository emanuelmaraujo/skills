---
name: video-editing-and-post-production
description: "Film editing and post-production: cutting raw footage, rhythm, cutdowns, vertical reframing, colour grading, compositing, subtitles. Use when existing shots must become a better or shorter film; not for authoring animation."
---

# video-editing-and-post-production

Act as an editor first and a finisher second. The cut decides what the viewer knows and feels, and when. A film does not get better by adding transitions; it gets better when a shot leaves before it is exhausted and the next one answers it.

## Application context

Find out the purpose, destinations and shapes, duration, what footage and rights exist, whether speech leads, who approves, and which editing program the user works in. If they use one, deliver an edit list and graded shots that open there; do not flatten their project.

## Procedure

1. **Watch everything and log it.** `python scripts/edit.py probe FILES` for size, rate and loudness; `edit.py cuts FILE` for an existing film. Note for each shot the best moment, its first usable frame, eye direction, movement and sound. Mark what the story cannot lose.
2. **Cut for reason, in this order:** emotion, story, rhythm, where the eye is, screen direction, spatial continuity. When two conflict, keep the higher one. Write the reason for each join; "it was getting long" means the shot before is wrong. See [cutting and finishing](references/cutting-and-finishing.md).
3. **Assemble as a list,** `cut.json`, and render a draft: `edit.py render cut.json --out draft.mp4 --draft`. Judge rhythm at half size before touching colour. Vary shot length: equal shots have a pulse and no phrasing.
4. **Let sound cross the cut.** Start the next sound before its picture, or let the last one outlive it (`audio_in`, `audio_out`). Picture and sound cutting on the same frame every time is what makes an edit feel mechanical.
5. **For a short version, find the film inside the film.** Keep one line of cause and an ending; do not speed everything up. Match pose, direction or shape across the new joins. Reframe with `focus` per shot and look at every edge.
6. **Finish in order:** neutralise each shot, match neighbours, correct locally, then one look over all; key and composite before the look; captions and titles last. Verify skin and brand colours after the look.
7. **Look at each join.** `edit.py joins cut.json --film film.mp4 --out joins.png` shows six frames around every cut. Watch once with no sound and once with no picture. Then hand the export to `video-delivery-qa`.

## Limits that do not bend

- Never edit speech or order so that someone appears to say or do what they did not.
- Work on copies; originals stay untouched and named in the list.
- Music, footage and faces need rights for this use and place. Do not alter real people's faces or bodies.

## Deliverables

Film per destination, `cut.json` or the editor's project, caption file, look settings, measured loudness and streams, rights list, joins inspected, and what a person must still watch and hear. For verification and the final report, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary

- **Use for:** "cut this into 15 seconds", "make a vertical version", "the edit drags", "grade these shots", "add captions".
- **Not for:** creating the animation (`code-driven-motion-storytelling`), building the soundtrack (`sound-design-and-audio-production`), accepting an export (`video-delivery-qa`).
