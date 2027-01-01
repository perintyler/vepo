import unittest

from balance import Board, Site, decode, encode, size


class BalanceTests(unittest.TestCase):
    def test_codec(self):
        for i in range(size(3, 4)):
            self.assertEqual(encode(3, 4, decode(3, 4, i)), i)
        with self.assertRaises(ValueError):
            decode(2, 2, size(2, 2))
        with self.assertRaises(ValueError):
            encode(1, 2, {1: -3})

    def test_product(self):
        a = Site([0], [(0,)], [False])
        b = Site([1], [(0,)])
        board = Board(2, [(1, s.snapshot(2)) for s in (a, b)])
        self.assertIsNone(board.dispatch())
        self.assertEqual(board.answer(), 0)
        board.receive(0, a.reset(2, [0]))
        self.assertEqual(board.needed(), 2)
        self.assertEqual(board.dispatch(), 0)
        board.receive(0, a.query(2, lambda i: True))
        self.assertEqual(board.dispatch(), 1)
        board.receive(1, b.query(2, lambda i: False))
        self.assertEqual(board.answer(), 1)

    def test_unknown_covered(self):
        s = Site([0, 2], [(0, 1)], [False, None])
        board = Board(3, [(2, s.snapshot(3))])
        self.assertEqual(board.answer(), 0)
        board.receive(0, s.reset(3, [0, 1]))
        with self.assertRaises(ValueError):
            board.answer()
        self.assertEqual(board.needed(), 2)

    def test_guards(self):
        with self.assertRaises(ValueError):
            Site([1], [])
        with self.assertRaises(ValueError):
            Site([1], [(0,)]).snapshot(1)
        self.assertIsNone(Board(0, []).answer())
