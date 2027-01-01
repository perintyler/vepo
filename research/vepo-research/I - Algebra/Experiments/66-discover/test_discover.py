import unittest
from collections import Counter
from itertools import product

from discover import discover


def disjoint(words):
    rows = [[]]
    final = Counter()
    for word in words:
        i = 0
        for x in word:
            rows[i].append((x, len(rows), 1))
            i = len(rows)
            rows.append([])
        final[i] += 1
    return rows, {0: 1}, final


def outputs(program):
    return Counter(''.join(sum(path, ())) for path in product(*program.stages))


class DiscoverTests(unittest.TestCase):
    def test_invisible_boundaries(self):
        words = ['aa' + x + 'cde' + y for x, y in product(('ab', 'bb'), ('', 'y'))]
        p = discover(*disjoint(words))
        self.assertEqual(outputs(p), Counter(words))
        self.assertEqual(p.storage(), 9)
        self.assertEqual(sum(len(g) == 2 for g in p.stages), 2)

    def test_overlapping_ends(self):
        p = discover(*disjoint(['a', 'aba']))
        self.assertEqual(p.storage(), 3)
        self.assertEqual(outputs(p), Counter(['a', 'aba']))
        self.assertEqual(discover(*disjoint([''])).stages, ())

    def test_no_product(self):
        for words in ([], ['a', 'a'], ['ab', 'ac', 'ad'], ['ax', 'ay', 'bx', 'bz'],
                      ['', 'a', 'aa', 'aaa']):
            self.assertIsNone(discover(*disjoint(words)))
        self.assertIsNone(discover([[('a', 1, 2)], []], {0: 1}, {1: 1}))

    def test_compact(self):
        rows = [[(0, i + 1, 1), (1, i + 1, 1)] for i in range(96)] + [[]]
        p = discover(rows, {0: 1}, {96: 1})
        self.assertEqual(len(p.stages), 96)
        self.assertEqual(p.storage(), 192)
        with self.assertRaises(OverflowError):
            discover(rows, {0: 1}, {96: 1}, max_scans=5)
        with self.assertRaises(ValueError):
            discover([[('x', 0, 1)]], {0: 1}, {0: 1})


if __name__ == '__main__':
    unittest.main()
