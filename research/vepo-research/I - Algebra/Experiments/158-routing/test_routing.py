import unittest
from guards import Guard, Original, Plan, compile_edits
from routing import minimum


def relocate(roots, *pairs):
    return Plan(roots, tuple(sorted((s, Guard.PRESENT) for s, t in pairs)),
                tuple(sorted((t, Original(s)) for s, t in pairs)))


class Routing(unittest.TestCase):
    def test_presence(self):
        plan = relocate((b'a',), (b'a', b'a'))
        self.assertEqual(len(minimum(plan).atoms), 2)

    def test_two_witnesses(self):
        plan = relocate((b'a', b'b'), (b'a/x', b'b/y'))
        self.assertEqual(len(minimum(plan).atoms), 3)
        self.assertEqual(len(minimum(Plan((b'a', b'b'))).atoms), 3)

    def test_meeting(self):
        pairs = ((b'a/x', b'a/y'), (b'a/y', b'a/x'))
        self.assertIsNone(minimum(relocate((b'a',), *pairs)))
        plan = relocate((b'a', b'b'), *pairs)
        self.assertEqual(compile_edits(minimum(plan).atoms), plan)
