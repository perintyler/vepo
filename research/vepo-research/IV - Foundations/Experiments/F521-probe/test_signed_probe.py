from fractions import Fraction as F
from itertools import combinations_with_replacement, product
import unittest

from provenance import Trial
from signed_probe import audit, budget, sample, score


def panel(n, shared=()):
    return tuple(Trial("a"*64, f"t{i}.py", ("shared" if i in shared else str(i),))
                 for i in range(n))


class SignedProbeTests(unittest.TestCase):
    def test_signs_and_draws(self):
        for y in product((False, True), repeat=8):
            total = 0
            for s in combinations_with_replacement(range(8), 3):
                labels = {i: y[i] for i in s}
                total += (0, 1, 3, 6)[len(labels)] * score(1, s, labels)
            self.assertEqual(total / 512, F((2*sum(y)-8)**2-16, 64))

    def test_receipt(self):
        tickets = iter([0, 0, 1])
        log = []

        def reader(delta, paths):
            log.append((delta, paths))
            return {p: True for p in reversed(paths)}

        r = sample(panel(8), draw=lambda _: next(tickets), inspect=reader)
        self.assertEqual(log, [("a"*64, ("t0.py", "t1.py"))])
        self.assertEqual(r.selection, (0, 0, 1))
        self.assertEqual(r.score, F(1, 3))
        self.assertEqual(score(1, r.selection, dict(r.labels)), r.score)

    def test_axes(self):
        good = [i*8+j for i in range(4) for j in range(4, 8)]
        self.assertEqual(audit(panel(64, good)), budget(2))
        for extra in (0, 36):
            with self.assertRaises(ValueError):
                sample(panel(64, good+[extra]), draw=lambda _: self.fail())
        self.assertEqual(score(2, (0, 1), {0: True, 1: True}), -F(8, 5))
        self.assertEqual(score(2, (0, 9), {0: True, 9: True}), F(8, 5))
        for d in range(1, 81):
            self.assertLessEqual(budget(d).second_moment, 4)

    def test_same_path_across_deltas(self):
        jobs = list(panel(8))
        jobs[1] = Trial("b"*64, "t0.py", ("private",))
        tickets = iter((1, 0, 1))
        r = sample(tuple(jobs), draw=lambda _: next(tickets),
                   inspect=lambda d, paths: {"t0.py": d[0] == "a"})
        self.assertEqual(r.score, -1)
        self.assertEqual(r.labels, ((0, True), (1, False)))

    def test_fail_closed(self):
        for jobs in (panel(7), panel(8, range(5)), panel(8)[:1]*8,
                     panel(7)+(Trial("a"*64, "../bad.py", ("source",)),)):
            with self.assertRaises(ValueError):
                audit(jobs)
        for answer in ({}, {"t0.py": 1}, {"t0.py": True, "extra": False}):
            with self.assertRaises(ValueError):
                sample(panel(8), draw=lambda _: 0, inspect=lambda *_: answer)
        with self.assertRaises(ValueError):
            sample(panel(8), draw=lambda _: True)
        for t, labels in (((0,), {0: False}), ((0, 8), {}), ((0, 0), {False: False})):
            with self.assertRaises(ValueError):
                score(1, t, labels)
