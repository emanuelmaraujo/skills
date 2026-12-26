---
name: video-delivery-qa
description: "Video delivery QA: use when accepting a finished video, caption file or media export against its contract (playback, streams, frames, captions, audio, alpha, channels). Not for authoring it."
---

# video-delivery-qa

Apply the [shared execution and delivery guide](references/quality-gates.md). Work on the supplied media and project criteria. If no delivery spec is available, list the properties you observed and leave acceptance by the destination open.

## Procedure

1. Confirm exact file, version, target player or editor, expected dimensions, aspect ratio, duration, frame rate, codecs, and requirements for audio, captions or alpha.
2. Inspect stream metadata with an available tool; `film.py check` (skill `code-driven-motion-storytelling`) also reports freezes and slide-like rhythm, and `soundkit.py check` (`sound-design-and-audio-production`) sync, holes and mono loss. Decode the requested streams and review playback. Use the [media acceptance checklist](references/media-acceptance.md) for reproducible probe and decode examples.
3. When a moving object crosses a title or a focal detail, scrub through the closest approach. Check the path before, during and after the crossing, including on the final re-export. Inspect labeled frames at the opening, each risky transition, densest caption or composition, final content and loop seam where applicable. Listen for sync, speech intelligibility, clipping and missing audio. Review caption timing, wording, visual placement and collisions. When transparency matters, inspect decoded alpha over light and dark backgrounds.
4. Record timestamp, expected result and evidence for each failure. Repeat checks on the final, exact deliverable if a correction was requested. Keep preview, metadata, decode and destination-player evidence distinct.

When the complaint is audible noise, compare the same seconds of the master and decoded delivery with loudness matched. Record timestamps, suspected layer, integrated loudness and true peak. For effects without music, use the broadband review in `sound-design-and-audio-production` if available. Flag listening on a phone as pending until a person confirms. A loudness pass cannot resolve an audible complaint.

## Acceptance evidence

Tie observations to the exact asset version, delivery channel and tolerances. Exercise a caption beyond the media duration and missing alpha when required, as well as a valid file. Report a successful decode separately from delivery acceptance.

## Deliverables

Use the shared report. Provide a contract-to-evidence checklist with file/version, stream properties, inspected timestamps, caption and playback evidence, and unavailable destination checks. Produce corrections only when requested.

See [evaluation cases](references/evaluation-cases.md) when maintaining this skill.
