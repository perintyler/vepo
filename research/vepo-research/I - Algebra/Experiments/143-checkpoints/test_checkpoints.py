import unittest

from checkpoints import tree, line


class Checkpoints(unittest.TestCase):
    def test_revert(self):
        z = line(['x', '', 'x'], [7, 2, 1])
        self.assertEqual(z.kernels, ((0, 1), (2, 2)))
        self.assertEqual(z.selected, (1, 2))
        self.assertEqual(z.cost, 3)

    def test_branch(self):
        z = tree([-1, 0, 0], ['a', 'a', 'b'])
        self.assertEqual(set(z.selected), {1, 2})
        self.assertEqual(set(z.witnesses), {(1, 'a'), (2, 'b')})

    def test_blocked(self):
        z = tree([-1, 0, 0, 1, 2], ['a', 'a', 'a', 'a', 'a'])
        self.assertEqual(len(z.selected), 5)
        self.assertEqual(line([], []).cost, 0)
        self.assertEqual(tree([-1], [[]]).selected, ())

    def test_bad(self):
        with self.assertRaises(ValueError):
            tree([-1, 1], ['x', 'x'])
        with self.assertRaises(ValueError):
            line(['a'], [0])
