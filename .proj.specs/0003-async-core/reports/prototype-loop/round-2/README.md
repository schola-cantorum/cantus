# Prototype after review round 2 and the challenger, 2026-12-31

Throwaway. `runner4.py` is the loop; `child3.py` and `child4.py` are its 29 cases on Python 3.12, 3.13 and 3.14 (macOS), whose results a script compared: the same on all three (`results.txt`). ADR-0002's guard finds nothing in it.

**Correction.** An earlier version of this record said that a lock held by `with` was never left taken "on three Pythons". Its own output for 3.14 said 21,560 times; only that of 3.13 had been looked at. `leak3.py` measured again (`results-lock.txt`, about 52,000 interrupts each): `with lock` fails on 3.14, `acquire(timeout=...)`
followed by `try` fails on all three, and a slot that names its owner, claimed inside the `try` and freed twice, was never left taken. The rules and `child4.py` use that one.

`agent4.py` and `checks.py`: `allow_tool` in 30 cases on 3.12 and 3.13 (`results-allow-tool.txt`). Not built: one kept thread per model. Not tried: Windows and Linux with this version; the trial there (`../../ctrl-c-probe/`) used `runner2.py`.
