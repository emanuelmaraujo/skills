# Layout stability fixtures

Pages for `skills/frontend-visual-qa/scripts/layout_stability.py`, checked by `tests/test_layout_stability.py`.

| Page | Expected |
| --- | --- |
| `late-image.html` | A load or watch shift moving the text and the link (mis-tap risk) |
| `late-image-fixed.html` | No shift: the image reserves its box |
| `async-update.html` | Repeated watch shifts from rows inserted above the reader |
| `intentional-motion.html` | No shift from the transform loop; the click shift is input-excluded |
| `adversarial-dom.html` | A shift is reported; no page text appears in the output |

Running the script without a usable browser must print `BLOCKED` and exit 3.
