# Brand memory: what is fixed, what varies, what was just done

Skills are universal. Anything true of only one brand or person lives **in that project**, never in a skill, and never travels to another project. Before ideation, find it; after delivery, update it.

## Where

Use what the project already has (a brand guide, a studio folder, a history file). Read the names before creating anything. If nothing exists, propose a small folder in the project:

```
brand/
  brand.md     fixed · varies · never · voice · people and permissions
  log.jsonl    one line per delivered piece, with its result when known
```

No brand context at all is fine for a one-off: say what you assumed, and do not borrow the identity of another project you happen to know.

## `brand.md`, one page

- **Fixed:** what makes a stranger recognise the next piece without reading the name. Usually two or three things held firmly: a typeface, a way of cropping, a color role, a recurring gesture, a tone. **A logo alone is not a system**: a feed where only the logo stays the same reads as several authors.
- **Varies:** what must change from piece to piece: medium, composition, opening, form of the story, secondary color.
- **Never:** claims, tones, images and topics to avoid, with the reason.
- **Voice:** two or three real passages the person approved, and one they rejected. Samples beat adjectives.
- **People:** who may appear, whose voice or image is authorised, for what. Absent means no.
- **Audiences:** who reads this, what each already knows, which series serves whom.

Consistency is the fixed part being kept; repetition is the varying part not moving. If the two lists disagree with what was published, show the person the conflict instead of choosing silently.

## The log

One JSON object per line: `date`, `slug` (the same for one piece in two channels), `channel`, `format`, `theme`, `hook`, `structure` (what each frame does, in order), `motifs` (main objects and figures), `medium` (photo, collage, flat vector, type, 3D, screen capture, film), `cta`, `series` when the repetition is intended, and later `metrics` (`reach`, `views`, `saves`, `shares`, `comments`, `follows`). Log what was actually delivered, including pieces made elsewhere, or the memory lies.

`python <social-content-production>/scripts/creative_memory.py`

- `habits log.jsonl` before ideation: what the last pieces keep doing.
- `check log.jsonl draft.json` before production: which parts of this draft repeat.
- `learn log.jsonl` when results arrive: what the numbers can and cannot support.

A warning is a question, not a veto: answer it with a reason or change the piece.

## What the person chose or refused

`creative_memory.py recall --purpose desejo --format story [--brand X] [--sheet out.jpg]` brings back up to four judged pieces of similar work, chosen and refused, with a contact sheet to look at. It reads a project log when given one, otherwise the person's private file (`$CREATIVE_MEMORY` or `~/.creative/episodes.jsonl`). An episode of one brand is shown only to that brand.

After a person judges a piece, add one line: `slug`, `date`, `verdict` (`publish`: would really use it; `chosen`: best of a comparison, which is less; `rejected`), `purpose`, `format`, `medium`, `scope` (`person` or `brand`), `brand`, `image`, `words` (literal, never paraphrased) and `reading` (your interpretation, marked as such). A machine's opinion is never an episode.

Use a consistent brand identifier, including punctuation and accents. Only unbranded entries explicitly marked `person` travel between projects. At equal relevance, willingness to publish takes priority over winning a comparison. Keep refusals visible too.

Use the optional `judged` field for the specific object assessed, e.g. `product photo` or `final story`. A yes to a product photo says nothing yet about the finished story. If the person rejected the crop, try a different frame before replacing the product. If they rejected the likeness, go back to the reference. For a film, distinguish a weak scene from a good scene cut before the reaction lands.

## What may be learned

Keep three kinds of notes apart: **facts** (the person said so), **observations** (it happened, with n) and **hypotheses** (worth testing next). An observation becomes a rule only after it repeats on purpose. A preference approved for one piece is not a preference for all. Do not store private data about readers.
