# Media acceptance checklist

Use the project's approved tool. When FFmpeg and ffprobe are already available, the following commands accept a local checked file. Replace the example path with the exact deliverable.

```sh
ffprobe -v error -show_streams -show_format -of json "render.mp4"
ffmpeg -hide_banner -v error -xerror -i "render.mp4" -map 0:v:0 -map "0:a:0?" -f null -
ffmpeg -hide_banner -i "render.mp4" -af ebur128=peak=true -f null -
```

The first command inventories streams and container properties. The second decodes the first video and optional first audio stream without creating a new asset. The third measures integrated loudness (LUFS) and true peak (dBTP) when audio is present. A successful decode with optional audio does not confirm that a required audio track exists. Validate it in the stream list and listen to it. Select each additional required stream explicitly. For variable-frame-rate output, inspect timestamps if the contract requires constant cadence. Frame-rate metadata alone does not verify cadence. [ffprobe reference](https://ffmpeg.org/ffprobe.html) · [FFmpeg reference](https://ffmpeg.org/ffmpeg.html)

| Criterion | Evidence |
| --- | --- |
| Container and streams | Compare dimensions, display orientation/aspect, duration, cadence requirements, codec/pixel format, language, channels and stream count with the contract. Decode or exercise required streams. |
| Composition & cut boundaries | Sample opening, each edit/cut boundary (±1.5s across both sides to catch flash frames, jump glitches, or overlay-over-subtitle collisions), busiest frame, final frame and loop seam as relevant. Label frames by timestamp. Inspect safe area, contrast, cropping, unintended overlap and continuity at target size. |
| Audio | Listen in the target player where possible. Check expected tracks, pop-free segment cuts, speech/music ducking balance, SFX transient sync and clipping. Record integrated LUFS and true peak (`ebur128`) whenever speech/music mix or a channel loudness threshold applies. |
| Captions | Validate expected sidecars or tracks and language. Check nonnegative timing, ordered intervals, entry/exit, end within media and reading load. Flag unintended overlaps or illegibility and preserve intentional overlaps allowed by the contract. Review names, accents and meaningful sound cues. [W3C caption guidance](https://www.w3.org/WAI/media/av/captions/) |
| Alpha or special color | Inspect with a decoder and target app that preserve the feature. Composite samples over contrasting backgrounds. Check the channel's expected appearance and any color changes at destination. |
| Motion authenticity & continuity | Reject static-PNG slideshows with uniform crossfades masquerading as product/motion demos. Inspect full-size intermediate frames across live interactions and transitions (not only a small contact sheet) to confirm causal transitions, smooth motion, and legible holds. |
| Delivery | Verify the exact file by name and version, and independently record what played in the real target. Separate **automated tool checks** (`ffprobe`, `-xerror`, `ebur128`), **model visual inspection** of stills/intermediate frames, and **human playback/listening review**; never claim audio sounded good solely from LUFS metrics. Mark a missing tool, destination or source comparison BLOCKED. |

For brand fidelity, use the approved master and the criteria from `logo-animation`. For an artifact still in production, send corrections and timecodes back to `code-driven-motion-storytelling`.
