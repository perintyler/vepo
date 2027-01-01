import unittest

from batches import Batches
from grove import combined3
from lifting import recover


class Recovery(unittest.TestCase):
    def test_symmetry(self):
        for paths in ([], [b'a/x', b'b/y'], [b'a/r/x', b'a/s/y', b'b/v/x', b'b/z/y'],
                      [b'r/a/x', b'r/a/y/z', b'r/b/v/z', b'r/b/u', b'r/c/u']):
            actual = recover(paths)
            self.assertEqual(tuple(actual), combined3(paths))
            self.assertEqual(actual, recover(reversed(paths)))
            for point, plan in actual.items():
                Batches(paths, plan, point)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            recover([b'a', b'a/b'])
