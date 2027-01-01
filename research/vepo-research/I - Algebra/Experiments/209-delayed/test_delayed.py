import unittest

from delayed import Evidence, Monotone, hit


class Delayed(unittest.TestCase):
    def test_strict(self):
        # p < c < a, p < j, b < j. Receiver owns c and j.
        d = (1, 3, 7, 8, 25)
        owners = (0, 1, 0, 0, 1)
        z = Evidence(d, owners, range(5))
        m = Monotone(d, owners, range(5))
        self.assertLessEqual(sum(x.bit_count() for x in z.schedule.values()),
                             sum(x.bit_count() for x in m.schedule.values()))
        self.assertTrue(z.permits(4, 2, [z.message(1, 0, 13)]))

    def test_delay(self):
        d = (1, 2, 6, 15)
        for cls in (Evidence, Monotone):
            z = cls(d, (0, 0, 1, 2), range(4))
            self.assertFalse(z.permits(3, 0, [z.message(2, 0, 0), z.message(2, 1, 4)]))

    def test_cover(self):
        self.assertEqual(hit([3, 6])[0], 2)
        self.assertRaises(ValueError, hit, [0])

    def test_strict_separation(self):
        # p < c < u, r < q, p and q below j.
        args = ((1, 3, 7, 8, 24, 57), (0, 1, 0, 0, 1, 2), range(6))
        for cls, optimum in ((Evidence, 4), (Monotone, 5)):
            z = cls(*args)
            self.assertEqual(sum(x.bit_count() for x in z.schedule.values()), optimum)
