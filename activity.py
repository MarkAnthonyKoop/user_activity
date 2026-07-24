#!/usr/bin/env python3
"""user_activity — is the human at the keyboard right now?

Single focus: read macOS HID idle time (seconds since the last real keyboard/
mouse input) and block until the user has been idle for a threshold. Useful as a
courtesy gate before any automation that would steal focus or move the pointer.

Idle source: `ioreg -c IOHIDSystem` exposes "HIDIdleTime" in nanoseconds. NOTE:
*synthetic* input (System Events keystroke/click) also resets this timer, so a
caller that injects events must compensate — see cc.py's guard.

CLI:
  python3 activity.py idle            # print current idle seconds
  python3 activity.py wait [secs]     # block until idle >= secs (default 5)
"""
import subprocess
import sys
import time


def _read_ioreg():
    return subprocess.run(
        ["ioreg", "-c", "IOHIDSystem"], capture_output=True, text=True
    ).stdout


def parse_idle_ns(ioreg_text):
    """Extract HIDIdleTime (nanoseconds) from ioreg output. Pure; raises if absent."""
    for line in ioreg_text.splitlines():
        if "HIDIdleTime" in line:
            return int(line.split("=")[1].strip())
    raise ValueError("HIDIdleTime not found in ioreg output")


def idle_seconds(_reader=_read_ioreg):
    """Seconds since the last HID input event."""
    return parse_idle_ns(_reader()) / 1e9


def wait_until_idle(threshold=5.0, poll=0.5, timeout=None, *,
                    idle_fn=idle_seconds, clock=time.monotonic, sleep_fn=time.sleep):
    """Block until idle_fn() >= threshold. Returns True if reached, False on timeout.

    clock/sleep_fn/idle_fn are injectable so the loop is unit-testable without
    real waiting.
    """
    start = clock()
    while True:
        if idle_fn() >= threshold:
            return True
        if timeout is not None and clock() - start >= timeout:
            return False
        sleep_fn(poll)


def main(argv):
    cmd = argv[0] if argv else "idle"
    if cmd == "idle":
        print(f"{idle_seconds():.2f}")
    elif cmd == "wait":
        secs = float(argv[1]) if len(argv) > 1 else 5.0
        sys.stderr.write(f"waiting for {secs:.0f}s of user inactivity...\n")
        wait_until_idle(secs)
        print("idle")
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
