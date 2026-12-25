# Sources and licences

Terms seen on 2026-12-23. They change: open the licence page again before a commercial release and keep a copy next to the project.

| Source | Use in commercial work | Watch out |
| --- | --- | --- |
| Own recording (a phone is enough for foley) | Yes | room noise; record 30 s of room tone too |
| Internet Archive: Red and SSE Libraries (USC), Designer's Choice, radio aporee | Yes, mostly CC0; `sounds.py` reads the licence of each item | some items declare none (refused); old tapes carry hiss and voices |
| VSCO 2 CE and VCSL instruments (Versilian) | Yes, CC0; `sounds.py instrument` | few dynamic layers; long bowed notes sound like a pad |
| BigSoundBank | Yes, CC0 | its robots.txt keeps automatic tools off the audio: a person downloads |
| Piper voice faber (pt-BR) | Dataset CC0 | clear but flat: guide track, not a final announcer |
| Sonniss GDC bundles | Yes, royalty-free | tens of GB: ask before downloading |
| Freesound | Depends on the file: CC0 first, CC BY with credit | CC BY-NC files are mixed in the results |
| Pixabay audio | Yes, with limits | not in trademarks; tracks may be in Content ID |
| BBC Sound Effects archive | No, unless licensed | the free tier is personal and educational |
| ElevenLabs sound effects | On the paid plans | its Music product restricts film, TV and radio |
| MMAudio (video to audio) | No: weights are CC BY-NC | the code licence differs from the weights licence |
| ThinkSound | No commercial use | research only |
| Commercial song | Only with sync and master licences | "royalty-free cover" still needs publishing rights |

A model's code licence says nothing about its weights or its outputs: read all three.

## Record of each source

`file, author, URL, licence, date, where it is used, credit line`. Without that line the sound does not go into the mix.

## Tools

`soundkit.py` needs numpy, plus ffmpeg for files and loudness. When a project already has a DAW, deliver stems and the cue sheet to it instead of replacing it. For alignment of words, WhisperX is BSD-2; for analysis, librosa is ISC. Neither is required here.
