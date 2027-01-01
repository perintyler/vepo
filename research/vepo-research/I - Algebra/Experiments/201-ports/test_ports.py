import unittest

from ports import Ports


class PortTests(unittest.TestCase):
    def test_out(self):
        d = (1, 2, 7)
        p = Ports(d)
        self.assertEqual(len({p.encode(3, x) for x in range(4)}), 4)
        self.assertRaises(ValueError, p.meet, p.encode(3, 0), p.encode(3, 1))

    def test_in(self):
        d = (1, 3, 5)
        for both, count in ((False, 2), (True, 4)):
            p = Ports(d, both)
            self.assertEqual(len({p.encode(6, 2*x) for x in range(4)}), count)

    def test_gap(self):
        for both in (False, True):
            p = Ports((1, 3, 7), both)
            self.assertIsNone(p.combine(1, p.encode(1, 0), 4, p.encode(4, 4)))
            self.assertRaises(ValueError, p.combine, 1, None, 1, None)
