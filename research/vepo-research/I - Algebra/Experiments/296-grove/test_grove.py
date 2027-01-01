import unittest

from canopy import combined
from grove import combined3, profile3


class Wide(unittest.TestCase):
    def test_examples(self):
        for paths in ([], [b'a/x', b'a/y'], [b'a/b/c/d', b'p/q/r'],
                      [b'a/b/c/d/x', b'a/b/c/d/y/z'], [b'a/b', b'a/c/x', b'a/e/f/g']):
            self.assertEqual(combined3(paths), combined(paths, 3))

    def test_wide(self):
        self.assertEqual(set(profile3(((),)*100)),
                         {(101, 101, 101, 101), (101, 102, 1, 1), (102, 1, 1, 1)})
