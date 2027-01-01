import unittest

from relays import Relays, reduction


class RelayTests(unittest.TestCase):
    def test_star(self):
        z = Relays(*reduction(4, [15], 5))
        self.assertEqual(sum(v.bit_count() for v in z.schedule.values()), 22)
        self.assertEqual(sum(v.bit_count() for v in z.monotone().values()), 37)
        self.assertTrue(any(r.missing for rules in z.rules.values() for r in rules))

    def test_coverage(self):
        self.assertRaises(ValueError, reduction, 3, (1, 2))
        self.assertRaises(ValueError, reduction, 1, (3,))

    def test_fresh(self):
        args = reduction(1, [1])
        d, own, order = args
        z = Relays(*args)
        for x in range(1 << len(d)):
            if any(a & ~x for i, a in enumerate(d) if x >> i & 1):
                continue
            for j, r in enumerate(own):
                if not x >> j & 1:
                    msgs = [z.message(r, a, x & u) for a, u in z.teams.items() if a != r]
                    self.assertEqual(z.permits(j, x & z.teams[r], msgs),
                                     not d[j] & ~(x | (1 << j)))
