from unittest import TestCase

from crossed import Crossed, replay, vote
from fanout import Deadlines


class CrossedTests(TestCase):
    def test_linear(self):
        z = Crossed(100, 100)
        for k in (0, 1):
            seq = z.order(k)
            self.assertEqual(Deadlines(z.down, z.teams, seq).counts().forced, 800)
            self.assertEqual(replay(z, seq, [(True, True)]*100), 800)
            self.assertEqual(replay(z, seq, [(False, False)]*100), 10800)

    def test_mixed(self):
        z = Crossed(2, 3)
        for k in (0, 1):
            self.assertEqual(replay(z, z.order(k), [(1, 0), (0, 1)]), 20)

    def test_different(self):
        self.assertNotEqual(vote("xay", 1, 1, "A"), vote("xya", 1, 1, "A"))
        self.assertNotEqual(vote("bc", 1, 1, "B"), vote("cb", 1, 1, "B"))
