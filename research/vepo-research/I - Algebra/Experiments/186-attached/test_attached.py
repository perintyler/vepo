import unittest
from attached import History, choose
from guards import Guard, Leaf, Plan, compile_edits, delete, put


class AttachedTests(unittest.TestCase):
    def test_revert(self):
        v = Leaf(0o100644, b'v')
        h = History([put(b'x', v, Guard.ABSENT), delete(b'x', v)])
        z = h.codec(0)
        self.assertEqual(z.bypass(z.label(1, 3)), 1)
        self.assertEqual(h.codec(1).index.size, 2)
        self.assertEqual(choose(h, [7], 2)[0], (7, 1))

    def test_group(self):
        h = History([compile_edits(put(k, Leaf(0o100644, b'v'), Guard.ABSENT)
                                   for k in (b'x', b'y', b'z'))])
        self.assertEqual([h.codec(s).index.size for s in (0, 1, 3, 7)], [2, 3, 5, 8])
        self.assertEqual(choose(h, [3, 8, 6], 5)[0], (14, 6))
        with self.assertRaises(OverflowError):
            choose(h, [3, 8, 6], 5, 1)

    def test_reject(self):
        with self.assertRaises(ValueError):
            History([Plan((b'x',), (), ())])
        h = History([put(b'x', Leaf(0o100644, b'v'), Guard.ABSENT)])
        with self.assertRaises(ValueError):
            h.codec(1).label(0, 1)
