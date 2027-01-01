import unittest
from types import SimpleNamespace

from policy import execute, plan
from portfolio import Refused


class PolicyTests(unittest.TestCase):
    def test_expected(self):
        legal = [m for m in range(64) if not (m & 7 and m & 56)]
        for budget, total in enumerate([108, 107, 102, 101, 96], 2):
            answer = plan(legal, budget, [1]*7, one_fault=True)
            self.assertEqual(answer.expected_calls * 7, total)
            self.assertLessEqual(len(answer.probes), budget)
            self.assertEqual(plan(legal, budget, [1]*7).expected_calls, 18)

    def test_observation(self):
        def fake(fault):
            return SimpleNamespace(legal=[0, 1, 2], trace=[], proposals=[1, 2],
                                   probe=lambda m: fault & m)
        full = execute(fake(3), 2, [1, 0, 0])
        self.assertEqual((full.faulty, full.observed, full.inferred_clean), (3, 3, 0))
        fast = execute(fake(2), 2, [0, 0, 1], one_fault=True)
        self.assertEqual((fast.faulty, fast.observed, fast.inferred_clean), (2, 2, 1))
        clean = execute(fake(0), 2, [0, 0, 1], one_fault=True)
        self.assertEqual(clean.observed, 3)

    def test_rejections(self):
        for legal, cap, prior in [([0, 1, 2], 1, [1, 0, 0]), ([0, 3], 1, [1, 0, 0]),
                                  ([0, 1], 1, [1, 0, 0]), ([0, 1], 1, [1, -1]),
                                  ([0, 1], 1, [0, 0])]:
            with self.assertRaises(Refused):
                plan(legal, cap, prior, one_fault=True)
        for bad in [3, 4, -1, None]:
            fake = SimpleNamespace(legal=range(4), trace=[], proposals=[1, 2],
                                   probe=lambda m: bad)
            with self.assertRaises(Refused):
                execute(fake, 1, [1]*3, one_fault=True)
        with self.assertRaises(Refused):
            execute(fake, 1, [1]*3, one_fault=1)
