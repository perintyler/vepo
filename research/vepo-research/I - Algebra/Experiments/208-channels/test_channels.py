import unittest

from channels import Channels


class ChannelTests(unittest.TestCase):
    def test_control(self):
        # 0 -> 3 and 1 -> 2 -> 3 with 0,1 on the same team.
        d = (1, 2, 6, 15)
        z = Channels(d, (0, 0, 1, 2), range(4))
        self.assertEqual(z.triggers, {(1, 1), (2, 2)})
        self.assertEqual(z.message((0, 2), 0), z.message((0, 2), 3))
        self.assertFalse(z.permits(3, 0, z.labels(6)))
        stale = z.labels(6)
        stale[0, 2] = z.labels(0)[0, 2]
        self.assertTrue(z.permits(3, 0, stale))

    def test_shared(self):
        z = Channels((1, 3, 5), (0, 1, 1), range(3))
        self.assertEqual(z.changes(range(3)), [(0, 1)])

    def test_invalid(self):
        self.assertRaises(ValueError, Channels, (1, 3), (1, 2), (1, 0))
