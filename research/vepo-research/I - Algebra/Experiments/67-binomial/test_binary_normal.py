import unittest
from collections import Counter
from itertools import product

from binary_normal import normalize_binary


def counts(stages):
    return Counter(sum(p, ()) for p in product(*[tuple(map(tuple, g)) for g in stages]))


class BinaryTests(unittest.TestCase):
    def test_small(self):
        stages = [('a',), ('b',), ('', 'a'), ('', 'aa'), ('', 'b'), ('a', 'ab'),
                  ('aa', 'ba'), ('ab', 'ba'), ('b', 'b'), ('', ''), ('',)]
        classes = {}
        for plan in product(stages, repeat=3):
            result = normalize_binary(plan)
            output = counts(plan)
            self.assertEqual(counts(result), output)
            self.assertEqual(normalize_binary(result), result)
            key = frozenset(output.items())
            self.assertEqual(classes.setdefault(key, result), result)

    def test_rotate_and_reorder(self):
        a = [('', 'abab'), ('', 'ab'), ('a',)]
        b = [('a',), ('', 'ba'), ('', 'baba')]
        self.assertEqual(normalize_binary(a), normalize_binary(b))
        self.assertNotEqual(normalize_binary([('', 'a'), ('', 'b')]),
                            normalize_binary([('', 'b'), ('', 'a')]))

    def test_ambiguous(self):
        x = [('a', 'aa'), ('', 'a')]
        self.assertEqual(counts(x)[('a', 'a')], 2)
        self.assertEqual(normalize_binary(x), normalize_binary([('a',), ('', 'a'), ('', 'a')]))
        self.assertNotEqual(normalize_binary([('a', 'a')]), normalize_binary([('a',)]))
        self.assertEqual(normalize_binary([((), ())]), (((), ()),))

    def test_large(self):
        n = 4096
        work = Counter()
        plan = [('', 'a')] * n + [('a' * n,)]
        out = normalize_binary(plan, work=work)
        self.assertEqual(len(out), n * 2)
        self.assertEqual(work['rotations'], n)
        self.assertEqual(work['runs'], 1)

    def test_boundary(self):
        with self.assertRaises(ValueError):
            normalize_binary([('a', 'b', 'c')])
        self.assertEqual(normalize_binary([]), ())
        self.assertEqual(normalize_binary([((0, None), ('a', None))]),
                         normalize_binary([(('a',), (0,)), ((None,),)]))


if __name__ == '__main__':
    unittest.main()
