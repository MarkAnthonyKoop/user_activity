# user_activity

Single focus: **is the human at the keyboard right now?** Reads macOS HID idle time (seconds
since the last real keyboard/mouse input) and can block until the user has been inactive for
N seconds. A courtesy gate for any automation that would steal focus or move the pointer —
used by `../computer_control` before it acts.

**Status:** working, tested 2026-06-19. v0.1. Not under version control (no git yet).
7 unit tests pass.

## Interface
```
python3 activity.py idle          # -> seconds since last real input
python3 activity.py wait [secs]   # block until idle >= secs (default 5)
```
```python
from activity import idle_seconds, wait_until_idle
idle_seconds()          # float: seconds since last HID input
wait_until_idle(5)      # block until idle >= 5s; returns True (or False on timeout)
```

## Main functions & I/O
- `idle_seconds() -> float` — seconds since the last HID event.
- `parse_idle_ns(ioreg_text) -> int` — pure parser for `HIDIdleTime` (ns); easy to test.
- `wait_until_idle(threshold=5.0, poll=0.5, timeout=None, *, idle_fn, clock, sleep_fn) -> bool`
  — blocks until idle ≥ threshold; `clock`/`sleep_fn`/`idle_fn` are injectable so the loop is
  unit-tested with no real waiting.

## Theory of operation
macOS exposes idle time via `ioreg -c IOHIDSystem` → `HIDIdleTime` (nanoseconds). `idle_seconds`
reads and converts it. **Gotcha:** *synthetic* input (System Events click/keystroke) also
resets this timer — so a caller that injects its own events must compensate by tracking its last
injection (e.g. `computer_control`'s guard distinguishes "the last input was mine" from "the
user is back").

## Use cases
- Gate focus-stealing automation: `if idle_seconds() >= 5: …` or `wait_until_idle(5)`.
- Any "only act while the user is away" behavior (notifications, scheduled GUI tasks).

## Architecture
Two files: `activity.py` (idle sensing + wait loop) and `test_activity.py` (deterministic
tests with injected clock/sleep). No dependencies beyond the macOS `ioreg` built-in.

## Next steps / TODO
- Optional: expose "active vs idle" as a callback/watcher if a consumer needs event-style
  notification rather than polling.
