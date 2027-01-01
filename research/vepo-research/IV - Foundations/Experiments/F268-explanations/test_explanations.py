import unittest
from itertools import permutations, product

from explanations import recover, verify, _prefixes
from passing import Panel
from reordering import Route


def checker(a, word, calls, distance=3):
    def batch(orders):
        calls.append(len(orders))
        result = []
        for w in orders:
            s = set(a) ^ set(w[:w.index("|")])
            result.append(next(((x, y) for d in (distance, 1)
                                for x, y in zip(word, word[d:])
                                if x not in s and y in s), None))
        return tuple(result)
    return batch


class ExplanationTests(unittest.TestCase):
    def test_all_small_words(self):
        for n in range(1, 4):
            a, b = tuple("abc"[:n]), tuple("xyz"[:n])
            for u, v in product(permutations(a), permutations(b)):
                word = sum(zip(u, v), ())
                calls = []
                found = recover(a, b, "|", checker(a, word, calls))
                self.assertEqual(found.word, word)
                self.assertEqual(found.sizes, tuple(calls))
                self.assertLessEqual(len(calls), 2)
                self.assertEqual(len(found.passed), 2 * n + 1)
                model = Panel(a + b, ("|",), found.passed).strongest()
                self.assertTrue(model.verify(*found.passed[:2], found.route))

    def test_maximum_group_size(self):
        a, b = tuple(f"a{i}" for i in range(23)), tuple(f"b{i}" for i in range(23))
        word = sum(zip(a[::-1], b), ())
        found = recover(a, b, "|", checker(a, word, []))
        self.assertEqual(found.word, word)
        self.assertTrue(verify("|", found.passed, found.route))
        self.assertFalse(verify("|", found.passed[:2], found.route))
        self.assertFalse(verify("|", found.passed, Route(True, ())))

    def test_rigidity_witness(self):
        w = (1, 4, 7, 2, 5, 8, 3, 6, 9, 10)
        base = tuple(range(1, 11))
        edges = {(i, j) for i in w for j in w
                 if j - i in (1, 3) and w.index(j) - w.index(i) in (1, 3)}
        prefixes = _prefixes(base[::2] + base[1::2], edges)
        for candidate in (base, w):
            for i in range(1, len(w)):
                self.assertIn(frozenset(candidate[:i]), prefixes)

    def test_budgets(self):
        a, b = tuple("abc"), tuple("xyz")
        for kwargs in [dict(width=11), dict(budget=False), dict(width=6001)]:
            calls = []
            with self.assertRaises(ValueError):
                recover(a, b, "|", checker(a, "axbycz", calls), **kwargs)
            self.assertFalse(calls)
        calls = []
        with self.assertRaisesRegex(ValueError, "remaining"):
            recover(a, b, "|", checker(a, "axbycz", calls), budget=12)
        self.assertEqual(calls, [12])

    def test_invalid_explanations(self):
        a, b = tuple("abc"), tuple("xyz")
        for reply in [(), [], (None,) * 12, (True,) * 12, (("x", "x"),) * 12,
                      (("x", "absent"),) * 12]:
            with self.assertRaises(ValueError):
                recover(a, b, "|", lambda _: reply)
        with self.assertRaises(ValueError):
            recover(a, b, "|", checker(a, "axbycz", [], 5))

    def test_noncanonical_positive_orders(self):
        passed = (tuple("ba|yx"), tuple("xy|ab"), tuple("b|yax"),
                  tuple("xb|ya"), tuple("x|aby"))
        from explanations import _route
        route = _route(*passed[:2], "|", tuple("axby"))
        self.assertTrue(verify("|", passed, route))
        with self.assertRaises(ValueError):
            verify("|", passed, Route(True, (True,)))
