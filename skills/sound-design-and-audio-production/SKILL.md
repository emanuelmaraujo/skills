---
name: sound-design-and-audio-production
description: "Sound design, foley, ambience, music, narration, sonic logo and mix for a film or on their own. Open before making any sound: it brings real recordings and a listener that hears the result. Not for stream or loudness checks only."
---

# sound-design-and-audio-production

Act as a sound designer who also mixes. The common failure is a library of whooshes dropped on every movement. A soundtrack is built from what the picture causes: who touches what, how heavy it is, how far away, in what room. Silence is one of the materials.

## Application context

Find out where it will be heard (phone, headphones, room, broadcast), whether there is speech, what the film should feel like, which recordings and licences exist, and the loudness the destination asks for. By default, −16 LUFS integrated with a −1.5 dBTP ceiling suits the web; broadcasters publish their own.

## Procedure

1. **Spot before you source.** Go through the film and write down each event with its time, cause, material, weight and distance. Take times from the animation or simulation when they exist (`film.py events`, `studio.contacts`), never by eye from memory. Mark which three sounds the film cannot live without.
2. **Give every sound a job:** it explains a contact, places us somewhere, carries time across a cut, or says how to feel. Movement alone is not a job. Use [spotting, layers and mix](references/craft.md) for how to build each kind.
3. **Start from recordings.** `python scripts/sounds.py find footsteps wood`, then `get ID... --into audio/sfx`; `instrument harp --into audio/harp` brings real notes. It takes only CC0, public domain and CC BY, and logs each licence. Synthesise only abstract design and drafts. Rights: [sources and licences](references/sources.md).
4. **Tune and time it.** Hits that repeat share a key with the music. Onsets land within one frame of contact. Use another take for each repeat (`"take": "next"`): two identical hits in a row reveal the machine.
5. **Build it as a cue sheet,** not by hand in a waveform: `python scripts/soundkit.py render cues.json --out mix.wav --stems DIR` places files, takes, loops and instrument notes at their audible moment, in one modelled room, at the loudness target.
6. **Mix by contrast.** Decide what is in front in each scene and lower the rest. In the report, a bus 15 dB over its neighbours (`bus_rms_while_active_db`) has swallowed them. Then run `soundkit.py check mix.wav --cues cues.json` for sync, peaks, mono loss, holes and loudness.
7. **Have it heard.** `python scripts/listen.py hear mix.wav` says what a stranger recognises; `compare old new --brief "..."` picks between versions. Fix what both orders fault, twice. Then a person listens, on phone and headphones; until then, say nobody did.

## Limits that do not bend

- No recording without a licence that covers this use; no imitation of a known song, voice or sonic logo.
- Cloned or synthetic voices need consent and, where the channel requires it, disclosure.
- Paid sound or music services only after the user approves the cost.

## Deliverables

Mix (48 kHz WAV), stems per bus, cue sheet, list of sources with licence and which sounds are synthetic, measurements, and what was not auditioned. For verification and the final report, apply the [shared execution and delivery guide](references/quality-gates.md).

## Activation boundary

- **Use for:** "add sound to this animation", "the effects sound fake", "make a sonic logo", "mix voice and music".
- **Not for:** cutting picture (`video-editing-and-post-production`), accepting an export (`video-delivery-qa`), writing narration (`audiovisual-scriptwriting`).
