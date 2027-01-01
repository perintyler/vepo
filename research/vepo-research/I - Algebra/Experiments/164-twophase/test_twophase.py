import unittest
from guards import Guard, Leaf, Original, Plan
from twophase import optimize


class TwoPhase(unittest.TestCase):
    def test_one_way(self):
        slots = tuple((b'a/'+bytes([x]), Guard.PRESENT) for x in range(65, 85))
        out = tuple((b'b'+p[1:], Original(p)) for p, _ in slots)
        z = optimize(Plan((b'a', b'b'), slots, out))
        self.assertEqual((z.work, z.depth), (24, 5))

    def test_force(self):
        inputs = ((b'a', Guard.ANY), (b'b/x', Guard.PRESENT), (b'b/y', Guard.PRESENT))
        out = ((b'a', Leaf(7, b'k')), (b'b/x', Original(b'b/y')), (b'b/y', Original(b'b/x')))
        self.assertIsNotNone(optimize(Plan((b'a', b'b'), inputs, out)))
        self.assertIsNone(optimize(Plan((b'b',), inputs[1:], out[1:])))

    def test_direct(self):
        z = optimize(Plan((b'a',), ((b'a', Guard.ANY),), ((b'a', Leaf(7, b'x')),)))
        self.assertEqual(z.work, 1)
