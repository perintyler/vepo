import unittest
from itertools import combinations
from math import comb

from calibration import Stage, _decode, _encode, plan, replay, run
from reads import Source


def names(n):
    return tuple(Source("a" * 64, f"test/{i}.py") for i in range(n))


class CalibrationTest(unittest.TestCase):
    def test_codec(self):
        for n in range(2, 11):
            for k in range(1, n):
                w = (comb(n, k) - 1).bit_length()
                for pos in combinations(range(n), k):
                    word = _encode(pos, w)
                    self.assertEqual(len(word), w)
                    self.assertEqual(tuple(_decode(Stage(n, k, 1, w), word)), pos)

    def test_fixed(self):
        for width, budget in ((1, 0), (90, 256)):
            args = names(90), width, budget, 2
            r = run(*args, lambda panel, q: (q,) * len(panel))
            self.assertEqual(r.estimate, args[0][0])
            self.assertEqual(r.commands, "")
            self.assertEqual(len(replay(*args, "")), 90 // width)

    def test_feedback(self):
        args = names(128), 4, 90, 2
        target = args[0][-1]
        calls = []

        def observe(panel, q):
            calls.append((panel, q))
            return tuple(q if x == target else 0 for x in panel)

        r = run(*args, observe)
        self.assertEqual(r.estimate, target)
        self.assertEqual(tuple(calls), replay(*args, r.commands))
        self.assertLess(r.plan.trials, plan(128, 4, 0, 2).trials)
        self.assertEqual(r.plan.trials, sum(q for panel, q in calls))
        self.assertEqual(r.plan.observations, sum(q * len(p) for p, q in calls))
        self.assertEqual(r.plan.bits, len(r.commands))
        self.assertTrue(1 < len(r.plan.stages) and r.plan.bits <= 90)

    def test_bad_inputs(self):
        for args in ((1, 1, 0, 2), (2, 3, 0, 2), (2, 1, -1, 2),
                     (3, 2, 8, False), (513, 1, 0, 2)):
            with self.assertRaises(ValueError):
                plan(*args)
        a, b = names(2)
        for pool in ([a, b], (a, a), (a, Source("latest", "b.py")),
                     (a, Source(a.delta, "../a.py")), (a, Source(a.delta, "*.py"))):
            with self.assertRaises(ValueError):
                replay(pool, 1, 0, 2, "")

    def test_bad_measurement(self):
        for row in ((), (True,), (-1,), (99999,), [1], (0, 1)):
            with self.assertRaises(ValueError):
                run(names(2), 1, 0, 2, lambda panel, q: row)

    def test_bad_commands(self):
        n = plan(90, 9, 32, 2).bits
        for cmd in ("", "0" * (n + 1), "x" * n, "1" * n, 0):
            with self.assertRaises(ValueError):
                replay(names(90), 9, 32, 2, cmd)

    def test_large(self):
        p = plan(512, 8, 512, 128)
        self.assertEqual(p.trials, 64**2 * plan(512, 8, 512, 2).trials)
        self.assertTrue(all(s.repetitions > 65536 for s in p.stages))
