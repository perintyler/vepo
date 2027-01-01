import unittest
from collections import Counter
from itertools import combinations_with_replacement, product

from trace_product import factor_counts, histogram


def multiply(p, q):
    s = Counter()
    for a, i in p.items():
        for b, j in q.items():
            s[a + b] += i * j
    return s


class ProductTests(unittest.TestCase):
    def test_exhaustive_profiles(self):
        words = [w for n in range(3) for w in product('ab', repeat=n)]
        factors = [Counter(m) for m in combinations_with_replacement(words, 2)]
        for p, q in product(factors, repeat=2):
            s = multiply(p, q)
            self.assertEqual(factor_counts(s, histogram(q)), (p, q))

    def test_colliding_boundaries(self):
        p = Counter([(), ('a',)])
        s = Counter({(): 1, ('a',): 2, ('a', 'a'): 1})
        self.assertEqual(factor_counts(s, {0: 1, 1: 1}), (p, p))
        self.assertIsNone(factor_counts(dict.fromkeys(s, 1), {0: 1, 1: 1}))

    def test_nonproducts(self):
        # All four words have the right length, but one corner is absent.
        words = {tuple(w): 1 for w in ('ax', 'ay', 'bx', 'bz')}
        self.assertIsNone(factor_counts(words, {1: 2}))
        self.assertIsNone(factor_counts({(): 2}, {0: 3}))
        self.assertIsNone(factor_counts({(): 1}, {10**12: 1}))
        with self.assertRaises(ValueError):
            factor_counts({(): 0}, {0: 1})
        with self.assertRaises(ValueError):
            factor_counts({(): 1}, {-1: 1})

    def test_sparse_counts(self):
        n = 10**30
        p = {(None, 'x'): n, (0,): 1}
        q = {(): 2, (b'y',): n, ('z', 'z'): 3}
        s = multiply(p, q)
        work = Counter()
        self.assertEqual(factor_counts(s, histogram(q), work=work), (p, q))
        self.assertEqual(work['splits'], sum(len(w) + 1 for w in s))

    def test_profile_required(self):
        s = {('a',) * i: 1 for i in range(4)}
        x, y = {0: 1, 1: 1}, {0: 1, 2: 1}
        p, q = factor_counts(s, x)
        self.assertEqual(factor_counts(s, y), (q, p))
        self.assertNotEqual(p, q)


if __name__ == '__main__':
    unittest.main()
