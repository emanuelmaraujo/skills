---
name: sound-design-and-audio-production
description: "Sound design and audio production for picture: effects, foley, ambience, music choice, tuned scores, sonic logos, mixing and loudness. Use when a film sounds empty, fake or badly placed; not for stream checks."
---

# sound-design-and-audio-production

Act as a sound designer who also mixes. The common failure is a library of whooshes dropped on every movement. A soundtrack is built from what the picture causes: who touches what, how heavy it is, how far away, in what room. Silence is one of the materials.

## Application context

Find out where it will be heard (phone speaker, headphones, room, broadcast), whether there is speech, what the film should feel like, which recordings and licences exist, and the loudness the destination asks for. If nobody specifies loudness, −16 LUFS integrated with a −1.5 dBTP ceiling is a sane web default; broadcasters publish their own.

## Procedure

1. **Spot before you source.** Go through the film and write down each event with its time, cause, material, weight and distance. Take the times from the animation or the simulation when they exist (`film.py events`, `studio.contacts`), never by eye from memory. Mark which three sounds the film cannot live without; many others will not be needed.
2. **Give every sound a job:** it explains a contact, places us somewhere, carries time across a cut, or says how to feel. No job, no sound. A movement does not need a sound just because it moves. Use [spotting, layers and mix](references/craft.md) for how to build each kind.
3. **Source in this order:** record it, use a licensed recording, then synthesise. Synthesis is honest for tuned material, abstract and small mechanical sounds; it is weak for voices, crowds, animals and weather in the foreground. Check rights in [sources and licences](references/sources.md).
4. **Tune and time it.** Hits that repeat share a key with the music. Onsets land within one frame of contact. Vary pitch, level and timing of repeats: two identical hits in a row reveal the machine.
5. **Build it as a cue sheet,** not by hand in a waveform: `python scripts/soundkit.py render cues.json --out mix.wav --stems DIR` places every cue at its audible moment, puts all of it in one shared room and meets the loudness target. `soundkit.py voices` lists the synthesised sources.
6. **Mix by contrast.** Decide what is in front in each scene and lower the rest; do not raise everything. Read `bus_rms_while_active_db` in the report: a bus 15 dB over its neighbours has swallowed them. Then run `soundkit.py check mix.wav --cues cues.json` for sync, peaks, mono loss, holes and loudness.
7. **Ask a person to listen,** on a phone and on headphones. You cannot hear: numbers, spectrograms and onset checks are measurements, and the delivery says so.

## Limits that do not bend

- No recording without a licence that covers this use; no imitation of a known song, voice or sonic logo.
- Cloned or synthetic voices need consent and, where the channel requires it, disclosure.
- Paid sound or music services only after the user approves the cost.

## Deliverables

Mix (48 kHz WAV), stems per bus, cue sheet, list of sources with licence and which sounds are synthetic, measurements, and what was not auditioned. For verification and the final report, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary

- **Use for:** "add sound to this animation", "the effects sound fake", "make a sonic logo", "mix voice and music".
- **Not for:** cutting picture (`video-editing-and-post-production`), accepting an export (`video-delivery-qa`), writing narration (`audiovisual-scriptwriting`).
