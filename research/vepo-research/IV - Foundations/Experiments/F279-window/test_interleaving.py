import unittest
from itertools import combinations

from interleaving import Chains


class InterleavingTests(unittest.TestCase):
    def setUp(self):
        self.chains = (("a", "b"), ("x", "y"))
        self.model = Chains(self.chains, 2)

    def test_counts(self):
        info = self.model.analyze(())
        self.assertEqual(info.words, 2)
        self.assertEqual(info.support[(1, 1)], 2)
        self.assertEqual(sum(info.support.values()), 6)
        wide = Chains(self.chains, 10).analyze(())
        self.assertEqual(wide.words, 6)
        self.assertEqual(wide.support[(1, 1)], 4)
        fixed = self.model.analyze((((1, 0), None),))
        self.assertEqual(fixed.words, 1)
        self.assertEqual(fixed.missing, ((1, 1), (2, 1)))

    def test_deadlines(self):
        # A parent four ranks earlier can be just in time, then too late.
        model = Chains((("a", "b"), ("x", "y"), ("u", "v")), 4)
        rows = (((1, 0, 0), None), ((1, 1, 0), None), ((1, 1, 1), None),
                ((2, 1, 1), None), ((2, 2, 1), None))
        self.assertEqual(model.analyze(rows + (((0, 2, 0), ("a", "y")),)).words, 1)
        with self.assertRaises(ValueError):
            model.analyze(rows + (((0, 0, 2), ("a", "v")),))
        with self.assertRaises(ValueError):
            Chains(model.chains, 3).analyze((((2, 1, 0), None),))

    def test_oldest_parent(self):
        model = Chains((("a", "b"), ("x", "y"), ("u", "v")), 3)
        # In axubyv the latest parent u alone would allow y.
        rows = (((1, 0, 0), None), ((1, 1, 0), None),
                ((0, 2, 0), ("a", "y")), ((1, 2, 0), ("u", "y")))
        with self.assertRaises(ValueError):
            model.analyze(rows)

    def test_recovery(self):
        model = Chains(self.chains, 4)
        for pair in combinations(range(4), 2):
            left, right = map(iter, self.chains)
            word = tuple(next(left if i in pair else right) for i in range(4))

            def check(batch):
                labels = [set(self.chains[0][:a] + self.chains[1][:b]) for a, b in batch]
                return tuple(next(((x, y) for x, y in zip(word, word[1:])
                                   if x not in s and y in s), None) for s in labels)

            for n in range(8):
                result = model.recover(model.sample(n, 277), check)
                self.assertEqual(result.word, word)
                self.assertLessEqual(len(result.sizes), 2)
                self.assertEqual(model.analyze(result.evidence).words, 1)

    def test_rejections(self):
        for data in [((), 3), ((("a",), ("a",)), 2), (self.chains, True)]:
            with self.assertRaises(ValueError):
                Chains(*data)
        for row in [((1, 0), ("a", "x")), ((1, 1), ("a", "b")),
                    ((1, 0), ("z", "a")), ((2, False), None)]:
            with self.assertRaises(ValueError):
                self.model.analyze((row,))
        with self.assertRaises(ValueError):
            self.model.recover((), lambda batch: (None,) * len(batch))
        with self.assertRaises(ValueError):
            self.model.recover((), lambda _: ())
        with self.assertRaises(ValueError):
            self.model.sample(8, 0)

    def test_limits(self):
        def fail(_):
            self.fail("called before validation")

        with self.assertRaisesRegex(ValueError, "limits"):
            self.model.recover((), fail, budget=1)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.model.recover(((1, 1), (1, 1)), fail)
        with self.assertRaisesRegex(ValueError, "60000"):
            Chains(tuple(tuple(f"{i}-{j}" for j in range(6)) for i in range(8)), 48).analyze(())

    def test_overlapping_explanations(self):
        model = Chains(tuple(tuple(f"{i}.{j}" for j in range(4)) for i in range(4)), 7)
        evidence = (
            ((4, 3, 2, 0), ("3.1", "1.2")), ((1, 1, 0, 2), ("2.0", "3.1")),
            ((0, 1, 4, 4), ("0.2", "2.3")), ((4, 2, 3, 3), ("1.2", "0.3")),
            ((3, 3, 4, 0), ("3.1", "1.2")), ((0, 4, 3, 4), ("0.1", "1.3")),
            ((2, 1, 4, 4), ("0.2", "2.3")), ((2, 3, 4, 2), ("0.2", "2.3")),
            ((1, 3, 1, 0), ("3.1", "1.2")), ((4, 0, 4, 4), ("1.1", "0.3")),
            ((0, 1, 2, 2), ("0.0", "2.1")), ((3, 2, 1, 3), ("2.1", "3.2")),
        )
        pool = model.analyze(evidence)
        self.assertEqual(pool.words, 233621)
        self.assertEqual(len(pool.missing), 152)
        self.assertEqual(sum(pool.support.values()), 15 * pool.words)

    def test_cycle_and_final_window(self):
        with self.assertRaisesRegex(ValueError, "cyclic"):
            self.model.analyze((((1, 0), ("x", "a")), ((0, 1), ("a", "x"))))
        with self.assertRaises(ValueError):
            self.model.analyze((((2, 0), None),))
