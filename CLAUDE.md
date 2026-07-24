# user_activity — agent operating notes

Agent-only directives. User guide, functions/I/O, and theory of operation are in `README.md`.
Global *code* standards are in `~/CLAUDE.md`; machine/runtime notes in `~/claude/CLAUDE.md`.

## Run & test (from this dir)
- Use it: `python3 activity.py idle` / `python3 activity.py wait [secs]`.
- Tests: `python3 -m unittest test_activity -v` (7 tests, deterministic — clock/sleep/idle are
  injected, so nothing actually waits).

## Access / requirements
- No special permission needed: `ioreg` is an unprivileged built-in. No TCC grant, no pip, no
  network.

## When editing
- Keep `parse_idle_ns` and the `wait_until_idle` loop **pure / injectable** (idle source, clock,
  sleep passed in) so tests stay instant and deterministic — don't call `time.sleep` or read
  `ioreg` directly inside the loop.
- This package is *only* idle sensing (one focus). Caller-specific logic — e.g. compensating for
  one's own synthetic events — belongs in the caller (see `../computer_control/guard.py`), not
  here.
