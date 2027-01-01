from fractions import Fraction as F
from itertools import product
import json
import unittest

from reads import Read, Source, _reverse_fits, certify, circle, run


class TestReads(unittest.TestCase):
    def test_three_bits(self):
        p = F(5, 8)
        answer = certify(3, circle(3), (p,) * 3)
        self.assertEqual((answer.static, answer.load, answer.passes), (3, 2, (2, 1)))
        self.assertLess(p**3, F(1, 2)**2)
        self.assertEqual(answer.divisor, F(21, 8))
        self.assertGreaterEqual(answer.miss, F(1, 2))
        self.assertGreaterEqual(answer.miss**21, p**24)
        self.assertLess((answer.miss - F(1, 2**48))**21, p**24)

    def test_passes(self):
        trees = circle(8)
        # Permute only the list of trials, disabling the specialized recognition.
        bound = certify(8, trees[::-1], (F(1, 2),) * 8)
        self.assertEqual(bound.passes, (2, 1))
        self.assertEqual(bound.divisor, 3)
        self.assertLess(bound.miss, F(1, 6))
        # Seeing 1 at index 1 alone leaves open a higher last mark.
        self.assertFalse(_reverse_fits(3, 0, 0, 2))
        self.assertTrue(_reverse_fits(3, 0, 4, 2))

    def test_exhaustive_fit(self):
        n = 4
        for j in range(n):
            for partial in product((None, 0, 1), repeat=n):
                if partial[j] is not None:
                    continue
                z, o = (sum(1 << i for i, v in enumerate(partial) if v == b)
                        for b in (0, 1))
                fits = True
                for x in product((0, 1), repeat=n):
                    if any(b is not None and x[i] != b for i, b in enumerate(partial)):
                        continue
                    unseen = list(range(n))
                    order = []
                    while unseen:
                        order.append(unseen.pop())
                        if x[order[-1]]:
                            break
                    order.extend(unseen)
                    if any(partial[i] is not None for i in order[order.index(j)+1:]):
                        fits = False
                self.assertEqual(_reverse_fits(n, j, z, o), fits)

    def test_routing_and_duplicate_trial(self):
        left, right = (Read(j, False, True) for j in (0, 1))
        panel = (Read(2, left, right), Read(2, right, left), left, right)
        bound = certify(3, panel, (F(1, 2),) * 4)
        self.assertEqual((bound.static, bound.load, bound.divisor), (3, 2, 2))
        self.assertEqual(bound.miss, F(1, 4))
        duplicate = certify(2, (left, left), (F(1, 2),) * 2)
        self.assertEqual(duplicate.miss, F(1, 2))

    def test_observations(self):
        sources = tuple(Source(str(i) * 64, "a.py") for i in range(3))
        calls = []

        def check(delta, names):
            calls.append(delta)
            return {names[0]: delta == sources[0].delta}

        result = run(sources, circle(3), (F(1),) * 3, inspect=check)
        self.assertEqual(calls, [s.delta for s in sources])
        self.assertEqual(result.flags, (False,) * 3)
        self.assertEqual(result.observed, tuple(zip(sources, (True, False, False))))
        tree = Read(0, Read(1, False, True), True)
        self.assertEqual(len(run(sources, (tree,), (F(1),), inspect=check).observed), 1)

    def test_bad_inputs(self):
        good = Read(0, True, False)
        for node in (True, Read(0, True, good), Read(-1, True, False),
                     Read(True, False, True), Read(1, False, 0)):
            with self.assertRaises(ValueError):
                certify(2, (node,), (F(1),))
        for p in (0.5, F(-1), F(2), F(1, 2**48)):
            with self.assertRaises(ValueError):
                certify(2, (good,), (p,))
        s = Source("1" * 64, "a.py")
        for bad in ((s, s), (Source("main", s.path),), (Source(s.delta, "../a.py"),)):
            with self.assertRaises(ValueError):
                run(bad, (good,), (F(1),), inspect=lambda *_: self.fail())
        for answer in ({}, {"b.py": True}, {"a.py": 0}):
            with self.assertRaises(ValueError):
                run((s,), (good,), (F(1),), inspect=lambda *_: answer)

    def test_empty_receipt(self):
        with self.assertRaisesRegex(ValueError, "Slot and saved ID"):
            run((Source("2" * 64, "a.py"),), circle(1), (F(1),),
                inspect=lambda *_: json.loads(""))

    def test_size_limits(self):
        with self.assertRaises(ValueError):
            circle(65)
        for n in (11, 13):
            tree = True
            for i in range(n):
                tree = Read(i, tree, tree)
            with self.assertRaises(ValueError):
                certify(n, (tree,), (F(1),))
