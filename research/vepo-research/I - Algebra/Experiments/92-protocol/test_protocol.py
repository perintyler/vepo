"""Exact one-round and shared-board agreement checks."""

import unittest

from protocol import protocol


class ProtocolTests(unittest.TestCase):
    def test_public_answer(self):
        for shapes, answer in [([[], []], True), ([[(1,)], []], False)]:
            h = protocol(shapes)
            self.assertEqual(h.decide(b''), answer)
            self.assertEqual(h.widths(), (0, 0))

    def test_no_bounds(self):
        p = [(0, 0, 1), (1, 0, 1)]
        h = protocol([p, reversed(p)])
        self.assertIsNone(h.hub)
        self.assertEqual(h.classes, 1)
        self.assertEqual(h.widths(), (9, 9))
        for inputs, result in [([b'aa', b'aa'], True), ([b'aa', b'bb'], False),
                               ([b'ab', b'ba'], False)]:
            for board in (False, True):
                ok, bits, wire = h.emit(inputs, board=board)
                self.assertEqual(bits, 10 if board else 18)
                self.assertEqual(ok, result)
                self.assertEqual(h.decide(wire, board=board), result)

    def test_first(self):
        h = protocol([[('x', 1, 1)], [(1,)], [('y', 1, 1)]])
        self.assertEqual(h.widths(), (9, 8, 9))
        ok, bits, wire = h.emit([b'00', b'0', b'00'], board=True)
        self.assertEqual(bits, 10)
        self.assertTrue(ok and h.decide(wire, board=True))

    def test_repeats(self):
        a = [(i % 3, 0, 1) for i in range(6)]
        h = protocol([a, a[::-1]])
        self.assertEqual(h.classes, 2)
        self.assertTrue(h.emit([b'aaabbb', b'aaabbb'])[0])

    def test_binary_scale(self):
        n = 1 << 120
        a = [(0, 0, n), (1, 0, n)]
        h = protocol([a, a[::-1]])
        self.assertEqual(h.classes, n)
        self.assertEqual(h.widths(), (8*n + 1, 8*n + 1))

    def test_validation(self):
        with self.assertRaises(ValueError):
            protocol([[]])
        h = protocol([[(1,)], [(1,)]])
        with self.assertRaises(ValueError):
            h.emit([b'a', b''])
        with self.assertRaises(ValueError):
            h.decide(b'\xff\xff', board=True)
