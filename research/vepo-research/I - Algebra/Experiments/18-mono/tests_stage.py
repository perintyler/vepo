from pathlib import Path
def part(file, start, end):
    return Path(file).read_text().split(start,1)[1].split(end,1)[0]

Path('test_ancestor_color.py').write_text('''"""Bounded expanded comparisons, plus one unexpanded large witness."""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import inf
import unittest

from ancestor_color import Kind, Oracle, World, distinguish, score


def replay''' + part("fixtures.py","def replay","def main():").replace("counter=max(parents)+100","counter=1000  # greater than both maxima in these fixtures") +
'''def family''' + part("arity.py","def family","def verify") +
'''def controls():''' + part('fixtures.py','def main():',"if __name__") +
'''
def comparisons():''' + part('oracle.py','def main():',"if __name__") +
'''

class TestColor(unittest.TestCase):
    def test_controls(self):
        controls()

    def test_small_worlds(self):
        comparisons()

    def test_unbounded_counts(self):
        w = World({0:(1,), 1:()}, {0:0, 1:1})
        self.assertEqual(score(w, [0,1], [(Kind(0),1,0), (Kind(1),10**400,0)]),
                         (1,1))
        k, m = 256, 32
        w, interface = family(k, m)
        counts = [1]
        for _ in range(k-1):
            counts.append(1 + (m-1)*counts[-1])
        total = sum(counts)
        self.assertEqual(total.bit_length(), 1264)
        rows = [(Kind(i), n, 0) for i, n in enumerate(reversed(counts))]
        for color in [0, 1]:
            world = World(w.parents, {**w.colors, k:color})
            self.assertEqual(score(world, interface, rows), (m*total, color))

    def test_invalid_inputs(self):
        for parents in [{0:(0,)}, {0:(1,)}]:
            with self.assertRaises(ValueError):
                World(parents, {0:1})
        w = World({0:()}, {0:1})
        with self.assertRaises(ValueError):
            distinguish(None, w, w, [1])


if __name__ == "__main__":
    unittest.main()
''')
