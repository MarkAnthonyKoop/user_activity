#!/usr/bin/env python3
"""Tests for activity.py — run with: python3 -m unittest test_activity -v

Deterministic: the idle source, clock, and sleep are all injected, so the wait
loop is tested without any real waiting.
"""
import unittest

import activity

SAMPLE = """
    | | |   "HIDIdleTime" = 204133250
    | | |   "HIDPointerAcceleration" = 45056
"""


class TestParse(unittest.TestCase):
    def test_parses_nanoseconds(self):
        self.assertEqual(activity.parse_idle_ns(SAMPLE), 204133250)

    def test_idle_seconds_converts(self):
        self.assertAlmostEqual(
            activity.idle_seconds(_reader=lambda: SAMPLE), 0.20413325, places=5
        )

    def test_missing_raises(self):
        with self.assertRaises(ValueError):
            activity.parse_idle_ns("no idle field here")

    def test_picks_first_occurrence(self):
        text = '"HIDIdleTime" = 1000000000\n"HIDIdleTime" = 9000000000'
        self.assertEqual(activity.parse_idle_ns(text), 1000000000)


class _Clock:
    """Fake monotonic clock advanced manually / by fake sleep."""
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class TestWaitUntilIdle(unittest.TestCase):
    def test_returns_true_when_threshold_reached(self):
        seq = iter([1.0, 2.0, 6.0])  # idle climbs; crosses 5 on 3rd poll
        clock = _Clock()
        calls = []
        ok = activity.wait_until_idle(
            threshold=5.0, poll=0.5,
            idle_fn=lambda: next(seq),
            clock=clock,
            sleep_fn=lambda p: calls.append(p) or setattr(clock, "t", clock.t + p),
        )
        self.assertTrue(ok)
        self.assertEqual(calls, [0.5, 0.5])  # slept twice before success

    def test_immediate_when_already_idle(self):
        slept = []
        ok = activity.wait_until_idle(
            threshold=5.0, idle_fn=lambda: 10.0,
            clock=_Clock(), sleep_fn=lambda p: slept.append(p),
        )
        self.assertTrue(ok)
        self.assertEqual(slept, [])  # never slept

    def test_timeout_returns_false(self):
        clock = _Clock()
        ok = activity.wait_until_idle(
            threshold=5.0, poll=1.0, timeout=3.0,
            idle_fn=lambda: 0.0,  # user never goes idle
            clock=clock,
            sleep_fn=lambda p: setattr(clock, "t", clock.t + p),
        )
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
