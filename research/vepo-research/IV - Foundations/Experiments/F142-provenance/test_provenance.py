from fractions import Fraction as F
from itertools import product
import unittest

from provenance import Trial, certify, plan, run


def panel(sources):
    return tuple(Trial(str(i) * 64, "a.py", tuple(s)) for i, s in enumerate(sources))


class ProvenanceTests(unittest.TestCase):
    p = F(1, 2)
    jobs = panel(("ab", "bc", "ca"))

    def test_triangle_and_controls(self):
        private = plan(self.jobs, 2, self.p)
        self.assertTrue(private.randomized)
        self.assertEqual((private.tickets, private.load, private.miss),
                         ((1, 1, 1), 2, F(5, 12)))
        disjoint = plan(panel(("a", "b", "c")), 2, self.p)
        self.assertFalse(disjoint.randomized)
        self.assertEqual(disjoint.miss, F(1, 4))
        common = plan(panel(("a", "a", "a")), 2, self.p)
        self.assertFalse(common.randomized)
        self.assertEqual(common.miss, self.p)

    def test_four_trials_exact_averaging(self):
        # One source per edge of K4. Each trial copies one incident fair bit.
        jobs = panel(("abc", "ade", "bdf", "cef"))
        choices = [tuple("abcdef".index(s) for s in t.sources) for t in jobs]
        design = plan(jobs, 3, self.p)
        self.assertTrue(design.randomized)
        self.assertEqual(design.tickets, (1,) * 4)
        for chosen in product(*choices):
            num = sum(sum(bits[j] for j in chosen)**3
                      for bits in product((0, 1), repeat=6))
            self.assertLessEqual(F(num, 64 * 4**3), design.miss)

    def test_fixed_upward_rounding(self):
        proof = certify(self.jobs, 3, self.p, (1,) * 3, randomized=False)
        self.assertGreaterEqual(proof.miss**2, F(1, 8))
        self.assertLess((proof.miss - F(1, 1 << 48))**2, F(1, 8))

    def test_draw_before_read_and_duplicate_cache(self):
        calls = []
        def draw(n):
            self.assertEqual(n, 3)
            calls.append("draw")
            return 1
        def inspect(delta, paths):
            self.assertEqual(delta, self.jobs[1].delta)
            calls.append("inspect")
            return {paths[0]: False}
        result = run(self.jobs, 2, self.p, draw=draw, inspect=inspect)
        self.assertEqual(calls, ["draw", "draw", "inspect"])
        self.assertEqual(result.selection, (1, 1))
        self.assertIsNone(result.witness)

    def test_stop_only_on_evidence(self):
        ranks = iter((2, 1))
        result = run(self.jobs, 2, self.p, draw=lambda _: next(ranks),
                     inspect=lambda d, ps: {ps[0]: True})
        self.assertEqual(result.witness, self.jobs[2])
        self.assertEqual(result.observations, ((self.jobs[2], True),))
        for reply in ({}, {"other.py": True}, {"a.py": 1}):
            with self.assertRaises(ValueError):
                run(self.jobs, 2, self.p, draw=lambda _: 0,
                    inspect=lambda d, ps: reply)

    def test_invalid_draw_before_dispatch(self):
        ranks = iter((0, True))
        with self.assertRaises(ValueError):
            run(self.jobs, 2, self.p, draw=lambda _: next(ranks),
                inspect=lambda *_: self.fail("unexpected read"))

    def test_bad_design(self):
        for tickets in [(1, 1), (1, 1, 1), (128, 1, 0), (0, 0, 0), (True, 0, 0)]:
            with self.assertRaises(ValueError):
                certify(self.jobs, 2, self.p, tickets, randomized=False)
        for jobs in [self.jobs[:1] * 2, panel(("aa", "b")), panel(("", "a")),
                     (Trial("0" * 64, "../a.py", ("a",)), self.jobs[1]),
                     (Trial("head", "a.py", ("a",)), self.jobs[1])]:
            with self.assertRaises(ValueError):
                plan(jobs, 2, self.p)
        with self.assertRaises(ValueError):
            plan(self.jobs, 2, .5)
