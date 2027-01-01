import random
import unittest
from collections import Counter

from closure import Work, ranked
from line_edits import compile_family


class SearchTest(unittest.TestCase):
    def test_random_oracle(self):
        rng = random.Random(9821)
        totals = Counter()
        for _ in range(240):
            n = rng.randint(3, 8)
            gains = [rng.randint(-3, 3) for _ in range(n)]
            rules = []
            for _ in range(rng.randrange(14)):
                x, y, z = rng.sample(range(1, n + 1), 3)
                rules.append(rng.choice([(-x, y), (-x, y, z), (-x, -y, z)]))
            on = rng.randrange(1 << n) if rng.randrange(3) == 0 else 0
            off = rng.randrange(1 << n) & ~on if rng.randrange(3) == 0 else 0
            expected = []
            for mask in range(1 << n):
                totals["masks"] += 1
                if mask & on != on or mask & off:
                    continue
                active = {i if mask >> (i - 1) & 1 else -i for i in range(1, n + 1)}
                if all(active.intersection(c) for c in rules):
                    expected.append((sum(gains[i - 1] for i in active if i > 0), mask))
            expected.sort(key=lambda x: (-x[0], x[1]))
            for reuse in (False, True):
                actual = ranked(gains, rules, 5, on=on, off=off, reuse_ties=reuse)
                self.assertEqual(actual, expected[:5])
        self.assertLess(totals["masks"], 65_000)

    def test_competing_providers(self):
        cases = [(-1, 2, 3)]
        self.assertEqual(ranked([0, -2, -1], cases, 2, on=1), [(-1, 5), (-2, 3)])
        self.assertEqual(ranked([0] * 3, cases, 2, on=1), [(0, 3), (0, 5)])
        self.assertFalse(ranked([0] * 3, cases, 2, on=1, off=6))
        self.assertFalse(ranked([1, 2], [(-1, 2)], on=1, off=2))

    def test_ties_and_deep_flow(self):
        n = 1500
        chain = [(-i, i + 1) for i in range(1, n)]
        self.assertEqual(ranked([1] + [0] * (n - 2) + [-1], chain), [(0, 0)])
        work = Work()
        self.assertEqual(ranked([0] * n, [], 10, work=work), [(0, i) for i in range(10)])
        self.assertEqual((work.subproblems, work.tied), (1, 10))
        self.assertEqual(ranked([], [], 5), [(0, 0)])

    def test_resource_failure(self):
        with self.assertRaises(OverflowError):
            ranked([1, -1], [(-1, 2)], work=Work(max_visits=1))
        with self.assertRaises(OverflowError):
            ranked([1, -1, -1], [(-1, 2, 3)], work=Work(max_subproblems=1))
        for c in ((0, 1), (-1, 1), (1, 2), (-1, 4), (-1, -2, 2)):
            with self.assertRaises(ValueError):
                ranked([1, 1, 1], [c])
        with self.assertRaises(ValueError):
            ranked([1], [], on=1, off=1)

    def test_moved_definition(self):
        old = {"f": b"fn p() {\nA\nB\np();\nC\nD\n"}
        new = {"f": b"A\nB\nC\nD\nfn p() {\n"}
        family = compile_family(old, new)
        self.assertEqual(family.clauses, ((-3, 1), (-1, 2, 3)))
        self.assertEqual(family.materialize(0), old)
        self.assertEqual(family.materialize(7), new)
        self.assertEqual(family.materialize(1)["f"], b"A\nB\np();\nC\nD\n")
        self.assertEqual(ranked([1, -1, -1], family.clauses), [(0, 0)])

    def test_exemption_and_final_line(self):
        family = compile_family({"u": b"p()"}, {"u": b"p()", "p": b"fn p()"})
        self.assertEqual((family.exemptions, family.clauses), (1, ()))
        self.assertEqual(family.materialize(1)["p"], b"fn p()")
        family = compile_family({}, {"u": b"p()", "p": b"fn p()"})
        self.assertEqual(family.clauses, ((-2, 1),))
        ambiguous = compile_family({}, {"u": b"p()", "p": b"fn p() fn p()"})
        self.assertEqual(ambiguous.clauses, ())


if __name__ == "__main__":
    unittest.main()
