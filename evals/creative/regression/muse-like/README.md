# Defective control: "Muse-like"

Synthetic carousel that reproduces, on purpose, the faults reported for a real carousel (Muse v1). It is **not** that
carousel: the original files were not available when this control was written. Everything in it is wrong by design; never use it
as a visual reference.

`tests/test_visual_gate.py` requires the gate to catch every fault that a tool can see, and requires `release` to stay BLOCKED. The
faults a tool cannot see (no visual thesis, weak hook, shallow identity, no demonstration) belong to the reviewer and are listed
in `expected.json` under `reviewer_only`.
