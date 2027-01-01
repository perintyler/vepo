import unittest
from itertools import permutations

from line_order import END, START, File, Hunk

A, B, C = (0, 0), (0, 1), (0, 2)


class LineOrderTests(unittest.TestCase):
    def test_restored_gap(self):
        insert = Hunk((A, B), 1, 1, (b'z',))
        restore = Hunk((A, (1, 0), B), 1, 2)
        observe = Hunk((A, B), 1, 1)
        work = {1: insert, 2: restore, 3: observe}
        valid = {}
        for order in permutations(work):
            state = File(0, [b'a', b'b'])
            try:
                deps = {j: state.apply(j, [work[j]]) for j in order}
            except ValueError:
                continue
            self.assertEqual(state.read(), b'ab')
            valid[order] = deps
        self.assertEqual(set(valid), {(3, 1, 2), (1, 2, 3)})
        self.assertIn(2, valid[1, 2, 3][3])
        self.assertIn(3, valid[3, 1, 2][1])

    def test_duplicate_payload_and_rollback(self):
        state = File(0, [b'x', b'x'])
        change = Hunk((START, A, B), 1, 2, (b'x',))
        self.assertEqual(state.apply(1, [change]), {0})
        self.assertEqual(state.read(), b'xx')
        last = Hunk((B, END), 1, 1, (b'y',))
        with self.assertRaises(ValueError):
            state.apply(2, [last, change])
        with self.assertRaises(ValueError):
            state.apply(2, [last, last])
        self.assertEqual(state.read(), b'xx')
        self.assertEqual(state.apply(2, [last]), {0})
        self.assertEqual(state.read(), b'xxy')

    def test_parallel_insertions(self):
        edits = {1: Hunk((A, B), 1, 1, (b'X',)), 2: Hunk((B, C), 1, 1, (b'Y',))}
        for order in permutations(edits):
            state = File(0, [b'a', b'b', b'c'])
            for j in order:
                self.assertEqual(state.apply(j, [edits[j]]), {0})
            self.assertEqual(state.read(), b'aXbYc')

    def test_multi_hunk_snapshot(self):
        state = File(0, [b'a', b'b', b'c'])
        edits = [Hunk((START, A, B, C), 1, 2, (b'X',)),
                 Hunk((A, B, C, END), 2, 3, (b'Y',))]
        self.assertEqual(state.apply(5, edits), {0})
        self.assertEqual(list(state.items()), [((5, 0), b'X'), (B, b'b'), ((5, 1), b'Y')])
        with self.assertRaises(ValueError):
            state.apply(5, [])

    def test_empty(self):
        state = File(0, [])
        state.apply(1, [Hunk((START, END), 1, 1, (b'a', b'b'))])
        self.assertEqual(state.read(), b'ab')
        self.assertEqual(state.apply(2, [Hunk((START, (1, 0), (1, 1), END), 1, 3)]), {0, 1})
        self.assertEqual(state.read(), b'')


if __name__ == '__main__':
    unittest.main()
