import unittest

from attached import History
from grades import Grades
from guards import Leaf, Guard, put, compile_edits


class GradesTests(unittest.TestCase):
    def setUp(self):
        self.h = History([compile_edits(put(k, Leaf(0o100644, b'v'), Guard.ABSENT)
                                       for k in (b'a', b'b'))])

    def test_loss(self):
        g = Grades(self.h, [0, 3], [])
        self.assertEqual([c.index.size for c in g.codes], [2, 4])
        with self.assertRaises(ValueError):
            g.convert(1, 0, 0)

    def test_joint(self):
        g = Grades(self.h, [0, 1, 2, 3], [(0, 1), (0, 2), (1, 3), (2, 3)])
        self.assertEqual([c.index.size for c in g.codes], [2, 3, 3, 5])
        for x in range(5):
            self.assertEqual(g.convert(1, 0, g.convert(3, 1, x)),
                             g.convert(2, 0, g.convert(3, 2, x)))

    def test_reject(self):
        with self.assertRaises(ValueError):
            Grades(self.h, [1, 2], [(0, 1)])
