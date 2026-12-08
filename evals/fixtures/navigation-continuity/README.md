# Navigation continuity fixtures

Two versions of an index and a case study, used by `tests/test_navigation_continuity.py` to check that the journey table in `web-motion-engineer/references/navigation-continuity.md` is measurable with real input.

- `good/`: the case page focuses its heading and updates the title; its "all work" link is a real link that names the originating item; the index resets its exit state on `pageshow` and returns focus to the link that opened the case.
- `bad/`: the exit fade is never reset, focus is not returned, the case page leaves focus on the body and keeps the index title, and "all work" is `history.back()`, which goes nowhere on a cold load.

Pages are served over local HTTP by the test. They contain no external requests.
